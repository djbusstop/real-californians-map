"""Inputs that used to go wrong without an error: code groups and dollars."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import pandas as pd

_DATA_PIPELINE_DIR = Path(__file__).resolve().parent.parent
if str(_DATA_PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(_DATA_PIPELINE_DIR))

from data_prep import _read_pums_csv, _to_2023_dollars  # noqa: E402
from paths import CENSUS_CACHE  # noqa: E402
from scoring import CODE_GROUPS, eval_condition  # noqa: E402

PERSON_ZIP = CENSUS_CACHE / "pums_persons_ca.zip"


class TestInputs(unittest.TestCase):
    def test_a_code_group_matches_only_its_own_codes(self):
        # PUMS codes with their published SOCP / NAICSP group.
        jobs = pd.DataFrame({"OCCP": [1021, 3500, 4110, None]})  # 15, 29, 35
        food = {"field": "OCCP", "op": "occupation_soc_major", "value": [35]}
        self.assertEqual(eval_condition(jobs, food).tolist(), [0, 0, 1, 0])

        work = pd.DataFrame({"INDP": [8590, 8660, 8680, 8770]})  # 71, 72, 72, 81
        arts = {"field": "INDP", "op": "industry_naics", "value": [71]}
        self.assertEqual(eval_condition(work, arts).tolist(), [1, 0, 0, 0])

        # A group missing from the table must not quietly match nobody.
        with self.assertRaises(ValueError):
            eval_condition(work, {**arts, "value": [49]})

    @unittest.skipUnless(PERSON_ZIP.exists(), "needs the PUMS download")
    def test_code_groups_agree_with_the_official_codes_in_the_survey(self):
        # Each record has both the PUMS code and the SOC or NAICS code, whose first
        # two characters are the group. "3M" and "4M" are manufacturing and retail
        # jobs with no more detail; "99" is long-term unemployment.
        first_of_span = {"32": "31", "33": "31", "3M": "31", "45": "44", "4M": "44", "49": "48"}
        columns = {"OCCP", "SOCP", "INDP", "NAICSP"}
        jobs = _read_pums_csv(PERSON_ZIP, columns).dropna(subset=["OCCP"])
        for op, pums, official, merged in [
            ("occupation_soc_major", "OCCP", "SOCP", {}),
            ("industry_naics", "INDP", "NAICSP", first_of_span),
        ]:
            codes = jobs[[pums, official]].drop_duplicates()
            codes[pums] = codes[pums].astype(int)
            published = codes.groupby(codes[official].str[:2].replace(merged))[pums].agg(set)
            ours = {"99": {9920}}
            for group in CODE_GROUPS[op]:
                matches = eval_condition(codes, {"field": pums, "op": op, "value": [group]})
                ours[str(group)] = set(codes[pums][matches == 1])
            self.assertEqual(ours, published.to_dict())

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
