"""Published Census tract tables, and the survey answers that match them.

Which tables, and what each one counts, is listed in tract_tables.yaml. This
module downloads the published counts and finds the same groups of people in
the survey records.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pandas as pd
import requests
import yaml

from data_prep import CACHE
from scoring import eval_condition

CENSUS_API = "https://api.census.gov/data/"
ACS_TABLES = "2023/acs/acs5"

# ACS margins of error are published at the 90% confidence level.
MOE_TO_STANDARD_ERROR = 1.645

HOUSEHOLDER = {"field": "RELSHIPP", "op": "eq", "value": 20}


class Group(NamedTuple):
    """One published count, and who is in it."""

    name: str
    table: str
    cells: list[int]
    who: list[dict]
    households: bool


class TableError(RuntimeError):
    """A Census table could not be downloaded, or has gaps."""


def load_groups() -> list[Group]:
    config = yaml.safe_load(Path(__file__).with_name("tract_tables.yaml").read_text())
    groups = []
    for table, spec in config.items():
        households = spec.get("count") == "households"
        for name, group in spec["groups"].items():
            who = [dict(zip(("field", "op", "value"), c)) for c in group["who"]]
            if households:
                who.append(HOUSEHOLDER)
            groups.append(Group(name, table, group["cells"], who, households))
    return groups


def fetch_table(table: str, dataset: str = ACS_TABLES) -> pd.DataFrame:
    """The numbers in one Census table for every California tract, cached on disk."""
    cached = CACHE / f"{dataset.replace('/', '_')}_{table}.parquet"
    if cached.exists():
        return pd.read_parquet(cached)

    print(f"[fetch] {dataset} table {table}")
    params = {
        "get": f"group({table})",
        "for": "tract:*",
        "in": "state:06",
        "key": os.environ.get("CENSUS_API_KEY"),
    }
    try:
        response = requests.get(CENSUS_API + dataset, params=params, timeout=180)
        response.raise_for_status()
        header, *rows = response.json()
    except (requests.RequestException, ValueError) as e:
        # The original message can contain the URL, and so the API key.
        raise TableError(
            f"{table}: download failed ({type(e).__name__}). The Census API needs "
            "a free key in CENSUS_API_KEY: https://api.census.gov/data/key_signup.html"
        ) from None

    raw = pd.DataFrame(rows, columns=header)
    raw = raw.loc[:, ~raw.columns.duplicated()]
    raw.index = raw["state"] + raw["county"] + raw["tract"]
    # E is an estimate, M its margin of error, N a 2020 Census count.
    numbers = raw.filter(regex=rf"^{re.escape(table)}_\d+[EMN]$").astype(float)
    # Some tables are withheld at tract level and come back as all zeros.
    if not numbers.to_numpy().any():
        raise TableError(f"{table}: every tract is zero")
    numbers.to_parquet(cached)
    return numbers


def published_counts(
    groups: list[Group], tracts: list[str]
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Published counts and their sampling variances: a row per tract, a column
    per group. Variances of summed cells are added, the approximation given in the
    ACS handbook (U.S. Census Bureau 2020, ch. 8)."""
    counts, variances = {}, {}
    for g in groups:
        table = fetch_table(g.table).reindex(tracts)
        estimates = table[[f"{g.table}_{c:03d}E" for c in g.cells]]
        margins = table[[f"{g.table}_{c:03d}M" for c in g.cells]]
        # Negative numbers are the API's codes for "not published".
        if not ((estimates >= 0).all(axis=None) and (margins >= 0).all(axis=None)):
            raise TableError(f"{g.table}: '{g.name}' is not published for every tract")
        counts[g.name] = estimates.sum(axis=1)
        variances[g.name] = ((margins / MOE_TO_STANDARD_ERROR) ** 2).sum(axis=1)
    return pd.DataFrame(counts), pd.DataFrame(variances)


def group_members(groups: list[Group], pums: pd.DataFrame) -> np.ndarray:
    """1 where a survey record belongs to a group: a row per record, a column
    per group."""
    members = np.ones((len(pums), len(groups)))
    for column, g in enumerate(groups):
        for condition in g.who:
            members[:, column] *= eval_condition(pums, condition)
    return members
