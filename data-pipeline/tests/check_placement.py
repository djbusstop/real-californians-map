"""Checks where people are placed against published Census counts.

1. Fit: for each group in tract_tables.yaml, the share of tracts where our
   count is within the published margin of error. Tuccillo & Gaboardi (2023)
   report at least 90% in small areas with the same method, so we ask for that.

2. Independent counts: the 2020 Census counted everyone, and none of its counts
   are given to the model. Each comparison is a combination the model has to
   work out: it knows how many people rent and how many are Black in a tract,
   but not how many Black householders rent. PUMA totals are set to the Census's
   own, so only the placement within a PUMA is compared. The Census adds random
   noise to small counts (brief C2020BR-08), so 0% is out of reach.

Exits 1 if the fit is below 90%, or if spreading people by population beats the
model on any comparison. Needs about a minute.

    python3 data-pipeline/tests/check_placement.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

_DATA_PIPELINE_DIR = Path(__file__).resolve().parent.parent
if str(_DATA_PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(_DATA_PIPELINE_DIR))

from allocation import allocate  # noqa: E402
from service import ServerState  # noqa: E402
from tract_tables import (  # noqa: E402
    MOE_TO_STANDARD_ERROR,
    fetch_table,
    group_members,
    load_groups,
    published_counts,
)

CENSUS_2020 = "2020/dec/dhc"
FIT_REQUIRED = 0.90


def comparisons(df):
    """(label, 2020 table, its cells, the same householders in the survey)"""
    owns, rents = df.TEN.isin([1, 2]), df.TEN.isin([3, 4])
    children = df.HUPAOC.isin([1, 2, 3])
    yield "Owners under 35", "H13", [3, 4], owns & (df.AGEP < 35)
    yield "Renters 65 and over", "H13", [19, 20, 21], rents & (df.AGEP >= 65)
    yield "Black renters", "H10", [12], rents & (df.RAC1P == 2)
    yield "Renters, 5+ people", "H12", [15, 16, 17], rents & (df.NP >= 5)
    yield "Married with children", "P20", [3], (df.HHT == 1) & children
    yield "Unmarried couples with children", "P20", [6], (df.PARTNER > 0) & children
    yield (
        "Women 65+ living alone", "P20", [16],
        (df.SEX == 2) & (df.AGEP >= 65) & (df.NP == 1),
    )
    yield "Same-sex couples", "PCT15", [4, 9], df.SAME_SEX == 1


def check_fit(state) -> bool:
    groups = load_groups()
    tracts = [t for puma in state.shares for t in puma.tracts]
    counts, variances = published_counts(groups, tracts)
    margins = MOE_TO_STANDARD_ERROR * np.sqrt(variances)
    members = group_members(groups, state.pums_df)
    within = {}
    for column, g in enumerate(groups):
        weight = state.pums_df["WGTP" if g.households else "PWGTP"].to_numpy()
        placed = allocate(state.shares, members[:, column] * weight)
        gap = np.abs(counts[g.name] - [placed[t] for t in tracts])
        within[g.name] = (gap <= margins[g.name]).mean()
    overall = np.mean(list(within.values()))
    print(f"\nWithin the published margin of error: {overall:.1%} of counts")
    for name in sorted(within, key=within.get)[:5]:
        print(f"  lowest: {name} {within[name]:.0%}")
    return bool(overall >= FIT_REQUIRED)


def check_against_2020_census(state) -> bool:
    df = state.pums_df
    weight = df.PWGTP.to_numpy()

    def wrong_tract(placed, truth):
        wrong = 0.0
        for puma in state.shares:
            real = truth.loc[puma.tracts].to_numpy()
            ours = np.array([placed[t] for t in puma.tracts])
            ours *= real.sum() / ours.sum()
            # A misplaced person is missing from one tract and extra in another.
            wrong += np.abs(ours - real).sum() / 2
        return wrong / truth.sum()

    everyone = allocate(state.shares, weight)
    better = True
    print(f"\n{'In the wrong tract':34s}{'by population':>14s}{'model':>8s}")
    for label, table, cells, who in comparisons(df):
        published = fetch_table(table, CENSUS_2020)
        truth = published[[f"{table}_{c:03d}N" for c in cells]].sum(axis=1)
        householders = (who & (df.RELSHIPP == 20)).to_numpy()
        by_population = wrong_tract(everyone, truth)
        model = wrong_tract(allocate(state.shares, householders * weight), truth)
        better &= model < by_population
        print(f"{label:34s}{by_population:14.1%}{model:8.1%}")
    return bool(better)


def main() -> int:
    state = ServerState.load()
    fits = check_fit(state)
    beats_population = check_against_2020_census(state)
    return 0 if fits and beats_population else 1


if __name__ == "__main__":
    sys.exit(main())
