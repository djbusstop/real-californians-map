"""Inputs that used to go wrong without an error."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import pandas as pd

_DATA_PIPELINE_DIR = Path(__file__).resolve().parent.parent
if str(_DATA_PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(_DATA_PIPELINE_DIR))

from scoring import _eval_condition  # noqa: E402


class TestInputs(unittest.TestCase):
    def test_code_groups_match_the_official_groups(self):
        # PUMS codes with their published SOCP / NAICSP group.
        jobs = pd.DataFrame({"OCCP": [1021, 3500, 4110, None]})  # 15, 29, 35
        food = {"field": "OCCP", "op": "occupation_soc_major", "value": [35]}
        self.assertEqual(_eval_condition(jobs, food).tolist(), [0, 0, 1, 0])

        work = pd.DataFrame({"INDP": [8590, 8660, 8680, 8770]})  # 71, 72, 72, 81
        arts = {"field": "INDP", "op": "industry_naics", "value": [71]}
        self.assertEqual(_eval_condition(work, arts).tolist(), [1, 0, 0, 0])

        # A group missing from the table must not quietly match nobody.
        with self.assertRaises(ValueError):
            _eval_condition(work, {**arts, "value": [48]})


if __name__ == "__main__":
    unittest.main()
