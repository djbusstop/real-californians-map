"""Who counts as a member of a subpopulation."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import pandas as pd

_DATA_PIPELINE_DIR = Path(__file__).resolve().parent.parent
if str(_DATA_PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(_DATA_PIPELINE_DIR))

from pydantic import ValidationError  # noqa: E402

from scoring import compute_membership, score_subpopulation  # noqa: E402
from server import SubpopulationRequest, _format_loc  # noqa: E402

ADULT = {"field": "AGEP", "op": "gte", "value": 18}
RENTS = {"field": "TEN", "answers": [{"op": "eq", "value": 3, "weight": 3}]}
NO_CAR = {"field": "VEH", "answers": [{"op": "eq", "value": 0, "weight": 1}]}

PEOPLE = pd.DataFrame(
    {"AGEP": [30, 30, 30, 30, 10], "TEN": [3, 3, 1, 1, 3], "VEH": [0, 2, 0, 2, 0]},
    index=["both", "rents only", "no car only", "neither", "child with both"],
)


def fit(*optional):
    return score_subpopulation(PEOPLE, {"required": [ADULT], "optional": optional})


def members(threshold, *optional):
    member = compute_membership(*fit(*optional), threshold)
    return list(PEOPLE.index[member == 1])


class TestMembership(unittest.TestCase):
    def test_required_conditions_earn_no_points(self):
        self.assertEqual(fit(RENTS, NO_CAR)[1].tolist(), [1, 0.75, 0.25, 0, 0])

    def test_members_are_eligible_and_reach_the_threshold(self):
        self.assertEqual(members(0.75, RENTS, NO_CAR), ["both", "rents only"])
        self.assertEqual(members(0.76, RENTS, NO_CAR), ["both"])

    def test_everyone_eligible_belongs_when_nothing_is_optional(self):
        self.assertEqual(len(members(1.0)), 4)

    def test_any_needs_one_of_its_conditions_and_the_other_entries_too(self):
        rents_or_no_car = {"any": [
            {"field": "TEN", "op": "eq", "value": 3},
            {"field": "VEH", "op": "eq", "value": 0},
        ]}
        gate, _ = score_subpopulation(PEOPLE, {"required": [ADULT, rents_or_no_car]})
        self.assertEqual(list(PEOPLE.index[gate]), ["both", "rents only", "no car only"])

    def test_answers_that_exclude_each_other_leave_full_marks_possible(self):
        tenure = [{"op": "eq", "value": 3, "weight": 3}, {"op": "eq", "value": 1, "weight": 1.5}]
        _, score = fit({"field": "TEN", "answers": tenure})
        self.assertEqual(score.tolist(), [1, 1, 0.5, 0.5, 0])

    def test_only_the_best_matching_answer_counts(self):
        cars = [{"op": "lte", "value": 2, "weight": 1}, {"op": "eq", "value": 0, "weight": 4}]
        _, score = fit({"field": "VEH", "answers": cars})
        self.assertEqual(score.tolist(), [1, 0.25, 1, 0.25, 0])


class TestDefinitionShape(unittest.TestCase):
    def errors(self, **definition):
        with self.assertRaises(ValidationError) as caught:
            SubpopulationRequest(name="", vibe="", **definition)
        return [e["type"] for e in caught.exception.errors()]

    def test_a_field_can_only_be_one_optional_trait(self):
        self.assertEqual(self.errors(required=[ADULT], optional=[RENTS, RENTS]), ["repeated_field"])

    def test_any_takes_plain_conditions_and_nothing_else(self):
        self.assertEqual(self.errors(required=[{"any": []}]), ["too_short"])
        self.assertIn("extra_forbidden", self.errors(required=[{"any": [ADULT], **ADULT}]))
        self.assertIn("missing", self.errors(required=[{"any": [{"any": [ADULT]}]}]))

    def test_an_error_points_at_the_entry_as_it_was_sent(self):
        wrong = {"field": "AGPE", "op": "gte", "value": 18}
        for entry, path in [
            (wrong, "required[0].field"),
            ({"any": [ADULT, wrong]}, "required[0].any[1].field"),
        ]:
            with self.assertRaises(ValidationError) as caught:
                SubpopulationRequest(name="", vibe="", required=[entry])
            self.assertEqual(_format_loc(caught.exception.errors()[0]["loc"]), path)

    def test_the_old_single_list_is_refused(self):
        self.assertEqual(self.errors(vector=[{**ADULT, "required": True}]), ["missing"])


if __name__ == "__main__":
    unittest.main()
