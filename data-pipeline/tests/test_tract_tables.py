"""The survey answers and the published tables must describe the same people.

A wrong code, a wrong cell or unadjusted dollars would still draw a map. This
compares every group in tract_tables.yaml with the Census Bureau's own statewide
total. It reads the real data in cache/census/, so run data_prep.py first; tables
not cached yet are downloaded.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

_DATA_PIPELINE_DIR = Path(__file__).resolve().parent.parent
if str(_DATA_PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(_DATA_PIPELINE_DIR))

import tract_tables  # noqa: E402
from data_prep import fetch_pums, fetch_tract_puma_crosswalk  # noqa: E402
from paths import CENSUS_CACHE  # noqa: E402

# The public survey file is a subsample of the one behind the tables, so totals
# differ slightly. The largest gap when this was written was 1.6%.
TOLERANCE = 0.03


class TestTractTables(unittest.TestCase):
    @unittest.skipUnless((CENSUS_CACHE / "pums_ca.parquet").exists(), "needs the PUMS file")
    def test_survey_totals_match_the_published_totals(self):
        groups = tract_tables.load_groups()
        tracts = fetch_tract_puma_crosswalk()["tract_geoid"].tolist()
        published, _ = tract_tables.published_counts(groups, tracts)
        pums = fetch_pums()
        members = tract_tables.group_members(groups, pums)
        for column, g in enumerate(groups):
            with self.subTest(g.name):
                weight = pums["WGTP" if g.households else "PWGTP"]
                ratio = (members[:, column] * weight).sum() / published[g.name].sum()
                self.assertAlmostEqual(ratio, 1, delta=TOLERANCE)

    def test_a_failed_download_raises_without_showing_the_key(self):
        page = Mock()
        page.json.side_effect = ValueError("https://api.census.gov/?key=SECRET")
        with patch.object(tract_tables.requests, "get", return_value=page):
            with self.assertRaises(tract_tables.TableError) as caught:
                tract_tables.fetch_table("B99999")
        self.assertNotIn("SECRET", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
