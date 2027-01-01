"""Places surveyed households in census tracts.

The survey says which PUMA a household lives in, but not which tract. For every
tract, this finds how much each of the PUMA's households should count so that
together they match the tract's published tables, to within the tables' own
sampling error, while staying as close as possible to the survey weights. This
is the penalized maximum entropy method of Nagle et al. (2014).

None of this depends on a subpopulation. It is fitted once, and a
subpopulation is then placed by adding up the households its members live in.
See METHODOLOGY.md, "Placing people in tracts".
"""

from __future__ import annotations

from typing import NamedTuple

import joblib
import numpy as np
import pandas as pd

from tract_tables import group_members, load_groups, published_counts

# The solver stops when every published count is met, after allowing for its
# error, to within this many people.
TOLERANCE = 0.05
MAX_STEPS = 60

# NumPy on Apple chips reports floating-point errors in matrix products whose
# results are correct. A real one would stop fit_tract from converging.
_ignore_false_alarms = np.errstate(divide="ignore", over="ignore", invalid="ignore")


class PumaShares(NamedTuple):
    """How the households of one PUMA are divided among its tracts."""

    records: np.ndarray  # positions of the PUMA's people in the survey table
    household: np.ndarray  # each of those people's household, as a column of shares
    tracts: list[str]
    shares: np.ndarray  # tract by household; every column adds up to 1


@_ignore_false_alarms
def fit_tract(
    members: np.ndarray,
    prior: np.ndarray,
    counts: np.ndarray,
    variances: np.ndarray,
    sampling_rate: float,
) -> np.ndarray:
    """Weights for a PUMA's households in one tract (Nagle et al. 2014, eq. 3).

    `members` holds how many people each household adds to each published count,
    and `prior` the weights to stay close to. The weights w minimize

        sampling_rate * sum(w * log(w / prior) - w) + sum(error**2 / (2 * variances))

    where error is the gap between the weighted households and `counts`, and
    sampling_rate is surveyed households over all households. The minimum has
    the form w = prior * exp(members @ m) with one multiplier m per count, so we
    solve for m, a smooth convex problem, by Newton's method with step halving.
    """
    penalty = variances * sampling_rate
    m = np.zeros(len(counts))

    def evaluate(m):
        weights = prior * np.exp(np.minimum(members @ m, 50))
        return weights, weights.sum() + (penalty * m * m).sum() / 2 - counts @ m

    weights, value = evaluate(m)
    for _ in range(MAX_STEPS):
        gap = members.T @ weights + penalty * m - counts
        if np.abs(gap).max() < TOLERANCE:
            return weights
        curvature = (members * weights[:, None]).T @ members + np.diag(penalty)
        direction = np.linalg.solve(curvature, gap)
        previous, step = value, 1.0
        while step > 1e-6:
            weights, value = evaluate(m - step * direction)
            if value <= previous + 1e-7 * abs(previous):
                break
            step /= 2
        m = m - step * direction
    raise RuntimeError("tract weights did not converge")


def fit_puma(
    members: np.ndarray,
    survey_weights: np.ndarray,
    population: np.ndarray,
    counts: np.ndarray,
    variances: np.ndarray,
) -> np.ndarray:
    """The share of each household that belongs in each tract.

    Every tract starts from the PUMA's survey weights, scaled to its share of
    the population. Dividing by the total over tracts at the end keeps each
    household's survey weight, and so the PUMA's survey totals, unchanged.
    """
    sampling_rate = len(survey_weights) / survey_weights.sum()
    weights = np.zeros((len(counts), len(survey_weights)))
    for t in np.flatnonzero(population > 0):
        prior = survey_weights * population[t] / population.sum()
        weights[t] = fit_tract(members, prior, counts[t], variances[t], sampling_rate)
    return (weights / weights.sum(axis=0)).astype(np.float32)


def fit_shares(
    pums: pd.DataFrame, tracts_by_puma: dict[str, list[str]]
) -> list[PumaShares]:
    """Divide every surveyed household among the tracts of its PUMA."""
    groups = load_groups()
    all_tracts = [t for tracts in tracts_by_puma.values() for t in tracts]
    counts, variances = published_counts(groups, all_tracts)

    belongs = group_members(groups, pums)
    counts_people = np.array([not g.households for g in groups])
    person_weight = pums["PWGTP"].to_numpy(float)
    # People in group quarters have no household weight and count for themselves.
    household_weight = np.where(pums["WGTP"] > 0, pums["WGTP"], person_weight)

    places, jobs = [], []
    for puma, records in pums.groupby("PUMA").indices.items():
        tracts = tracts_by_puma[puma]
        household, ids = pd.factorize(pums["SERIALNO"].to_numpy()[records])
        weight = np.zeros(len(ids))
        weight[household] = household_weight[records]
        # People carry their own survey weights, which differ a little from
        # their household's. Counting them that way makes the survey add up to
        # the published totals.
        people_per_household = person_weight[records] / weight[household]
        members = np.zeros((len(ids), len(groups)))
        np.add.at(
            members,
            household,
            belongs[records]
            * np.where(counts_people, people_per_household[:, None], 1.0),
        )
        places.append((records, household, tracts))
        jobs.append((
            members,
            weight,
            counts.loc[tracts, "population"].to_numpy(),
            counts.loc[tracts].to_numpy(),
            variances.loc[tracts].to_numpy(),
        ))

    # One process per PUMA, leaving a core free.
    fitted = joblib.Parallel(n_jobs=-2)(joblib.delayed(fit_puma)(*j) for j in jobs)
    return [PumaShares(*place, shares) for place, shares in zip(places, fitted)]


@_ignore_false_alarms
def allocate(pumas: list[PumaShares], people: np.ndarray) -> dict[str, float]:
    """Add up people by tract. `people` is how many each survey record stands for,
    zero for those who are not being placed."""
    placed: dict[str, float] = {}
    for p in pumas:
        by_household = np.bincount(p.household, people[p.records], p.shares.shape[1])
        placed.update(zip(p.tracts, (p.shares @ by_household).tolist()))
    return placed
