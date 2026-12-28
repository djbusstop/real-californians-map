"""Known-answer benchmark for within-PUMA tract allocation.

Takes ACS counts that are published by tract, adds them up to PUMA totals,
allocates those totals back to tracts with the real allocation worker using
*other* ACS variables, and compares the result with the published counts.
Prints the share of each count placed in the wrong tract, next to a baseline
that allocates by population alone.

A report, not a pass/fail test. The published counts are themselves survey
estimates, and they are simpler targets than a cohort. Results are recorded
in METHODOLOGY.md, "Why margins of error do not weight the allocation".

Uses the ACS files in cache/; variables not cached yet are fetched from the
Census API.

Run from anywhere:
    python3 data-pipeline/tests/benchmark_allocation.py
"""

from __future__ import annotations

import contextlib
import io
import sys
from collections import defaultdict
from pathlib import Path

_DATA_PIPELINE_DIR = Path(__file__).resolve().parent.parent
if str(_DATA_PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(_DATA_PIPELINE_DIR))

from data_prep import fetch_tract_puma_crosswalk  # noqa: E402
from sae import (  # noqa: E402
    _process_one_cohort_for_tracts,
    fetch_acs_tract_marginal,
)
from service import TRACT_POP_VAR  # noqa: E402

# (label, hidden variable, variables used to allocate it)
TARGETS = [
    ("Spanish speakers", "C16001_003E", ["B03002_012E", "B22002_002E"]),
    ("Married couples with children", "B11003_002E", ["B25024_002E", "B19001_016E"]),
    ("SNAP households", "B22002_002E", ["B19057_002E", "B03002_012E"]),
    ("Public assistance households", "B19057_002E", ["B22002_002E"]),
    ("Electric-heated households", "B25040_003E", ["B25032_010E", "B25040_007E"]),
    ("Income $200k+", "B19001_017E", ["B19001_016E", "B25024_002E"]),
    ("Transit commuters", "B08301_010E", ["B25024_005E", "B25024_006E", "B25024_009E"]),
]


def main() -> int:
    crosswalk = fetch_tract_puma_crosswalk()
    tract_to_puma = dict(zip(crosswalk["tract_geoid"], crosswalk["puma"]))
    tract_pop = fetch_acs_tract_marginal(TRACT_POP_VAR).estimates

    tracts_by_puma: dict[str, list[str]] = defaultdict(list)
    for t, p in tract_to_puma.items():
        tracts_by_puma[p].append(t)

    def puma_totals(values: dict[str, float]) -> dict[str, float]:
        return {
            p: sum(values.get(t, 0.0) for t in ts) for p, ts in tracts_by_puma.items()
        }

    puma_pop = puma_totals(tract_pop)

    print(f"{'Share placed in the wrong tract':32s} {'population':>10s} {'model':>7s}")
    for label, hidden, predictors in TARGETS:
        with contextlib.redirect_stdout(io.StringIO()):
            truth = fetch_acs_tract_marginal(hidden).estimates
            marginals = [fetch_acs_tract_marginal(v) for v in predictors]
            totals = puma_totals(truth)
            _, scores, _ = _process_one_cohort_for_tracts(
                hidden,
                [m.estimates for m in marginals],
                predictors,
                tracts_by_puma,
                tract_to_puma,
                puma_pop,
                tract_pop,
                totals,
                None,
                None,
                None,
                0,
                1,
                [m.moes for m in marginals],
            )

        by_population = {
            t: totals[p] * tract_pop.get(t, 0.0) / puma_pop[p]
            for t, p in tract_to_puma.items()
        }

        def misplaced(allocated: dict[str, float]) -> float:
            # Each misplaced person is counted twice: once missing, once extra.
            wrong = sum(
                abs(allocated.get(t, 0.0) - truth.get(t, 0.0)) for t in tract_to_puma
            )
            return wrong / 2 / sum(totals.values())

        print(f"{label:32s} {misplaced(by_population):10.1%} {misplaced(scores):7.1%}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
