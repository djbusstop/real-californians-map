"""Single-cohort scoring service.

Holds the survey records and the household-to-tract shares in memory, and
exposes ``score_one_cohort()``, which finds a cohort's members and adds them up
by tract.

This module is imported by ``server.py`` (FastAPI) and is also
importable directly for testing or scripted single-cohort runs.

Design choices documented in ``docs/cohort_api_spec.md``.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass
from typing import Any

import pandas as pd

from allocation import PumaShares, allocate, fit_shares
from data_prep import fetch_pums, fetch_tract_puma_crosswalk
from scoring import (
    DEFAULT_MEMBERSHIP_THRESHOLD,
    aggregate_to_puma,
    compute_membership,
    score_subculture,
)


# ---------------------------------------------------------------------------
# Server state
# ---------------------------------------------------------------------------


@dataclass
class ServerState:
    """What every cohort needs and none changes. Loaded once at startup."""

    pums_df: pd.DataFrame
    shares: list[PumaShares]

    @classmethod
    def load(cls) -> "ServerState":
        """About half a minute, most of it spent placing households. Slower on
        the first run, which downloads the survey and the tract tables."""
        t0 = time.time()
        pums = fetch_pums()
        crosswalk = fetch_tract_puma_crosswalk()
        tracts_by_puma = crosswalk.groupby("puma")["tract_geoid"].apply(list).to_dict()
        print(f"[service] placing {len(pums):,} people in {len(crosswalk):,} tracts...")
        shares = fit_shares(pums, tracts_by_puma)
        print(f"[service] ready ({time.time() - t0:.1f}s total)")
        return cls(pums_df=pums, shares=shares)


# ---------------------------------------------------------------------------
# Content hashing
# ---------------------------------------------------------------------------


# Operators whose `value` is a list and whose semantics are
# order-insensitive (membership in a set). We sort the value list before
# hashing so two definitions that differ only in list order hash the same.
# `range` is excluded deliberately: its value is a positional [min, max]
# pair where order is meaningful.
_SET_VALUED_OPS = {"in", "occupation_soc_major", "industry_naics"}


def _normalize_value(op: str, value: Any) -> Any:
    """Normalize a vector entry's `value` for hashing.

    Order-insensitive ops get their value list sorted and deduplicated;
    everything else passes through unchanged.
    """
    if op in _SET_VALUED_OPS and isinstance(value, list):
        # Sort by the JSON-serialized form so heterogeneous types
        # (ints alongside strings, for example) get a stable order.
        return sorted(set(value), key=lambda x: json.dumps(x, sort_keys=True))
    return value


def canonical_cohort_hash(cohort_def: dict) -> str:
    """Content-hash the computational inputs of a cohort definition.

    Hashes threshold + normalized vector. Excludes
    name, vibe, and proxy_gap (presentation only). Returns the first 12
    hex chars of SHA-256.

    Normalization handles cosmetic differences that should NOT produce
    different hashes:
      - vector entries: sorted by (field, op, value)
      - vector entry `value` for set-valued ops (in, occupation_soc_major,
        industry_naics): sorted, deduplicated
      - `required: false` treated as absent
      - `weight` left out for required entries, which earn no points
      - `weight` rounded to two decimals

    See cohort_api_spec.md §2.5.
    """
    threshold = round(
        float(cohort_def.get("threshold", DEFAULT_MEMBERSHIP_THRESHOLD)), 4
    )

    vector: list[dict[str, Any]] = []
    for entry in cohort_def.get("vector", []):
        norm: dict[str, Any] = {
            "field": entry["field"],
            "op": entry["op"],
            "value": _normalize_value(entry["op"], entry["value"]),
        }
        # required:false is equivalent to absent; normalize accordingly so
        # cosmetic differences in request shape do not change the hash.
        if entry.get("required"):
            norm["required"] = True
        else:
            norm["weight"] = round(float(entry.get("weight", 1.0)), 2)
        vector.append(norm)
    vector.sort(
        key=lambda e: (
            e["field"],
            e["op"],
            json.dumps(e["value"], sort_keys=True),
        )
    )

    canonical = json.dumps(
        {"threshold": threshold, "vector": vector},
        sort_keys=True,
    )
    return hashlib.sha256(canonical.encode()).hexdigest()[:12]


# ---------------------------------------------------------------------------
# Derived stats
# ---------------------------------------------------------------------------


def compute_gini(values: list[float]) -> float:
    """Gini coefficient of a list of non-negative values.

    Uses the standard sorted-values formulation:
        G = (2 * Σ_i (i * x_i)) / (n * Σ_i x_i) - (n + 1) / n

    Returns 0 for an empty list, all-zeros, or all-equal lists. Bounded
    to [0, 1] defensively against floating-point edge cases.
    """
    if not values:
        return 0.0
    vals = sorted(v for v in values if v is not None and v >= 0)
    n = len(vals)
    s = sum(vals)
    if s <= 0 or n == 0:
        return 0.0
    weighted_sum = sum((i + 1) * v for i, v in enumerate(vals))
    g = (2 * weighted_sum) / (n * s) - (n + 1) / n
    return max(0.0, min(1.0, g))


# ---------------------------------------------------------------------------
# Single-cohort scoring
# ---------------------------------------------------------------------------


def score_one_cohort(state: ServerState, cohort_def: dict) -> dict:
    """Run the full pipeline for one cohort and return a response dict.

    Response shape (matches ``docs/cohort_api_spec.md`` §3.1):

        {
          "id":           "<12-hex content hash>",
          "name":         "<cohort display name>",
          "tract_scores": {"<tract_geoid>": {"<id>": <score>}, ...},
          "stats":        {<raw statistical quantities — see spec §3.3>}
        }

    The hash-as-id ensures structurally identical cohort definitions
    collapse to a single cache entry regardless of cosmetic differences
    (name, vibe, vector entry order). Display name is reflected back as
    a convenience for callers that want to surface it without retaining
    the original request.
    """
    # The id is the content hash. We override whatever id the caller
    # may have set, so two definitions with cosmetically different ids
    # but identical computational inputs end up with the same hash and
    # the same cache file downstream.
    sub_id = canonical_cohort_hash(cohort_def)
    cohort_def_with_id = {**cohort_def, "id": sub_id}
    threshold = float(cohort_def_with_id.get("threshold", DEFAULT_MEMBERSHIP_THRESHOLD))

    # 1. Score PUMS records: gate, fit score, member indicator.
    gate, fit_score = score_subculture(state.pums_df, cohort_def_with_id)
    member = compute_membership(gate, fit_score, threshold)

    pwgtp = state.pums_df["PWGTP"]
    weighted_gate_pass = float((gate.astype(float) * pwgtp).sum())
    weighted_member_count = float((member * pwgtp).sum())
    weighted_soft_total = float((fit_score * pwgtp).sum())
    if weighted_member_count > 0:
        mean_fit_per_member = float(
            ((fit_score * member) * pwgtp).sum() / weighted_member_count
        )
    else:
        mean_fit_per_member = 0.0

    # 2. PUMA-level aggregation.
    puma_scores_all = aggregate_to_puma(state.pums_df, {sub_id: member})
    cohort_puma_scores = {
        p: vals.get(sub_id, 0.0) for p, vals in puma_scores_all.items()
    }

    # 3. Place the members in tracts.
    members_by_tract = allocate(state.shares, (member * pwgtp).to_numpy())

    # 4. Compose stats payload. Every field is a raw, well-defined
    #    statistical quantity (see spec §3.3 for citations).
    stats = {
        "weighted_member_count": int(round(weighted_member_count)),
        "weighted_gate_pass": int(round(weighted_gate_pass)),
        "weighted_soft_total": int(round(weighted_soft_total)),
        "mean_fit_per_member": round(mean_fit_per_member, 4),
        "concentration_index": round(compute_gini(list(cohort_puma_scores.values())), 4),
        "n_pumas_nonzero": sum(1 for v in cohort_puma_scores.values() if v > 0),
        "n_pumas_total": len(cohort_puma_scores),
    }

    # Compose the tract scores object in the same nested shape the existing
    # batch pipeline emits ({tract: {cohort_id: score}}), so the frontend
    # merge logic that handles multi-cohort scores does not need a special
    # case for user-generated cohorts. Tracts with zero or missing scores
    # are omitted to keep the file small.
    tract_scores = {
        t: {sub_id: round(v, 1)}
        for t, v in members_by_tract.items()
        if round(v, 1) > 0
    }

    return {
        "id": sub_id,
        "name": cohort_def.get("name", sub_id),
        "tract_scores": tract_scores,
        "stats": stats,
    }
