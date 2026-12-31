"""Inputs that used to go wrong without an error: code groups, marginals, dollars."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import pandas as pd

_DATA_PIPELINE_DIR = Path(__file__).resolve().parent.parent
if str(_DATA_PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(_DATA_PIPELINE_DIR))

import sae  # noqa: E402
from data_prep import _to_2023_dollars  # noqa: E402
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

    def test_unfetchable_marginal_raises(self):
        page = Mock(text="<html>Missing Key</html>")
        page.json.side_effect = ValueError("not JSON")
        with patch.object(sae.requests, "get", return_value=page):
            with self.assertRaises(sae.MarginalFetchError):
                sae.fetch_acs_tract_marginal("B99999_001E")

    def test_dollars_use_the_factor_for_their_year_and_kind(self):
        # The same answers given in 2019 and in 2023, with the official factors.
        df = pd.DataFrame({
            "ADJINC": [1207712, 1019518], "ADJHSG": [1195583, 1000000],
            "HINCP": [100000, 100000], "VALP": [100000, None], "AGEP": [40, 40],
        })
        _to_2023_dollars(df)
        self.assertEqual(df["HINCP"].round(1).tolist(), [120771.2, 101951.8])
        self.assertEqual(df["VALP"].round(1).fillna(-1).tolist(), [119558.3, -1])
        self.assertEqual(df["AGEP"].tolist(), [40, 40])


if __name__ == "__main__":
    unittest.main()
