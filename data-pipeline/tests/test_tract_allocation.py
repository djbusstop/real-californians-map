"""Unit tests for within-PUMA tract allocation in sae.py.

Runs the real allocation worker on small synthetic data. No network or
cached Census files needed.

Run with:
    cd data-pipeline && python3 -m unittest tests.test_tract_allocation -v
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

_DATA_PIPELINE_DIR = Path(__file__).resolve().parent.parent
if str(_DATA_PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(_DATA_PIPELINE_DIR))

from sae import _process_one_cohort_for_tracts  # noqa: E402

N_PUMAS = 12  # the area-level model needs at least 8
TRACTS_BY_PUMA = {
    f"p{p}": [f"p{p}t{t}" for t in range(4)] for p in range(N_PUMAS)
}
TRACT_TO_PUMA = {t: p for p, tracts in TRACTS_BY_PUMA.items() for t in tracts}
TRACT_POP = {t: 4000.0 + 37 * i for i, t in enumerate(TRACT_TO_PUMA)}
# Within each PUMA the marginal runs 0, 1x, 2x, 3x across the four tracts.
MARGINAL = {
    f"p{p}t{t}": float(t * (20 + 15 * p)) for p in range(N_PUMAS) for t in range(4)
}
PUMA_POP = {p: sum(TRACT_POP[t] for t in ts) for p, ts in TRACTS_BY_PUMA.items()}
PUMA_SCORES = {
    p: 0.5 * sum(MARGINAL[t] for t in ts) for p, ts in TRACTS_BY_PUMA.items()
}


def _allocate(moes: dict[str, float]) -> tuple[dict[str, float], dict]:
    _, scores, model = _process_one_cohort_for_tracts(
        "test",
        [MARGINAL],
        ["marginal"],
        TRACTS_BY_PUMA,
        TRACT_TO_PUMA,
        PUMA_POP,
        TRACT_POP,
        PUMA_SCORES,
        None,
        None,
        None,
        0,
        1,
        [moes],
    )
    return scores, model


class TestTractAllocation(unittest.TestCase):
    def test_margins_of_error_do_not_change_scores(self):
        """ACS MOEs grow with the estimate, so letting them weight the
        allocation penalizes the tracts where a cohort is concentrated.
        See METHODOLOGY.md, "Why margins of error do not weight the
        allocation"."""
        flat, _ = _allocate({t: 10.0 for t in MARGINAL})
        growing, _ = _allocate({t: 10.0 + v for t, v in MARGINAL.items()})
        self.assertEqual(flat, growing)

    def test_scores_follow_predicted_share_and_sum_to_puma_total(self):
        scores, model = _allocate({t: 10.0 + v for t, v in MARGINAL.items()})
        self.assertIn("coefs", model)  # the model ran, not the fallback
        b_pop, b_marg = (
            c / s for c, s in zip(model["coefs"], model["feature_stds"])
        )
        for puma, tracts in TRACTS_BY_PUMA.items():
            shares = {t: b_pop * TRACT_POP[t] + b_marg * MARGINAL[t] for t in tracts}
            total = sum(scores.get(t, 0.0) for t in tracts)
            self.assertAlmostEqual(total, PUMA_SCORES[puma], delta=0.05)
            for t in tracts:
                expected = PUMA_SCORES[puma] * shares[t] / sum(shares.values())
                self.assertAlmostEqual(scores.get(t, 0.0), expected, delta=0.05)


if __name__ == "__main__":
    unittest.main()
