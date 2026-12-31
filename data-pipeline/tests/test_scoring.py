"""Who counts as a member of a cohort."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import pandas as pd

_DATA_PIPELINE_DIR = Path(__file__).resolve().parent.parent
if str(_DATA_PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(_DATA_PIPELINE_DIR))

from scoring import compute_membership, score_subculture  # noqa: E402
from service import canonical_cohort_hash  # noqa: E402

ADULT = {"field": "AGEP", "op": "gte", "value": 18, "weight": 9, "required": True}
RENTS = {"field": "TEN", "op": "eq", "value": 3, "weight": 3}
NO_CAR = {"field": "VEH", "op": "eq", "value": 0, "weight": 1}

PEOPLE = pd.DataFrame(
    {"AGEP": [30, 30, 30, 30, 10], "TEN": [3, 3, 1, 1, 3], "VEH": [0, 2, 0, 2, 0]},
    index=["both", "rents only", "no car only", "neither", "child with both"],
)


def members(vector, threshold):
    gate, fit = score_subculture(PEOPLE, {"vector": vector})
    member = compute_membership(gate, fit, threshold)
    return list(PEOPLE.index[member == 1])


class TestMembership(unittest.TestCase):
    def test_required_conditions_earn_no_points(self):
        _, fit = score_subculture(PEOPLE, {"vector": [ADULT, RENTS, NO_CAR]})
        self.assertEqual(fit.tolist(), [1, 0.75, 0.25, 0, 0])

    def test_members_are_eligible_and_reach_the_threshold(self):
        vector = [ADULT, RENTS, NO_CAR]
        self.assertEqual(members(vector, 0.75), ["both", "rents only"])
        self.assertEqual(members(vector, 0.76), ["both"])

    def test_everyone_eligible_belongs_when_nothing_is_optional(self):
        self.assertEqual(len(members([ADULT], 1.0)), 4)

    def test_weight_of_a_required_condition_changes_nothing(self):
        unweighted = {k: v for k, v in ADULT.items() if k != "weight"}
        a, b = ({"vector": [x, RENTS]} for x in (ADULT, unweighted))
        self.assertTrue(
            score_subculture(PEOPLE, a)[1].equals(score_subculture(PEOPLE, b)[1])
        )
        self.assertEqual(canonical_cohort_hash(a), canonical_cohort_hash(b))


if __name__ == "__main__":
    unittest.main()
