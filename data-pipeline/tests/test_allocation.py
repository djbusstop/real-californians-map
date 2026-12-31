"""Household placement, checked against answers worked out another way."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

_DATA_PIPELINE_DIR = Path(__file__).resolve().parent.parent
if str(_DATA_PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(_DATA_PIPELINE_DIR))

from allocation import PumaShares, allocate, fit_puma, fit_tract  # noqa: E402

# Four kinds of household: owners and renters, each with and without children.
MEMBERS = np.array([[1, 0, 1, 0], [1, 0, 0, 1], [0, 1, 1, 0], [0, 1, 0, 1]], float)
PRIOR = np.array([40.0, 10.0, 20.0, 30.0])
COUNTS = np.array([30.0, 70.0, 50.0, 50.0])  # own, rent, children, no children


def rake(prior, counts):
    """Deming & Stephan (1940), which needs none of our solver."""
    table = prior.reshape(2, 2).copy()
    for _ in range(200):
        table *= (counts[:2] / table.sum(axis=1))[:, None]
        table *= counts[2:] / table.sum(axis=0)
    return table.ravel()


class TestFitTract(unittest.TestCase):
    def test_exact_counts_give_the_same_answer_as_raking(self):
        """Without sampling error the method reduces to raking."""
        fitted = fit_tract(MEMBERS, PRIOR, COUNTS, np.full(4, 1e-6), 1.0)
        np.testing.assert_allclose(fitted, rake(PRIOR, COUNTS), atol=0.1)

    def test_uncertain_counts_minimize_the_published_formula(self):
        """Nagle et al. (2014), eq. 3, given to a general-purpose optimizer."""
        variances = np.array([4.0, 4.0, 400.0, 400.0])
        sampling_rate = 0.05

        def formula(w):
            error = MEMBERS.T @ w - COUNTS
            closeness = (w * np.log(w / PRIOR) - w).sum()
            return sampling_rate * closeness + (error**2 / (2 * variances)).sum()

        best = minimize(formula, PRIOR, bounds=[(1e-6, None)] * 4, tol=1e-14).x
        fitted = fit_tract(MEMBERS, PRIOR, COUNTS, variances, sampling_rate)
        np.testing.assert_allclose(fitted, best, atol=0.1)


class TestFitPuma(unittest.TestCase):
    def test_a_tract_we_know_nothing_about_keeps_the_survey_mix(self):
        """Tract a has 300 people and exact counts, so it is raked. Tract b has
        100 and counts too uncertain to use, so it keeps the survey's weights
        scaled to a quarter of the PUMA."""
        variances = np.array([[1e-6] * 4, [1e12] * 4])
        counts = np.array([3 * COUNTS, COUNTS])
        shares = fit_puma(
            MEMBERS, 4 * PRIOR, np.array([300.0, 100.0]), counts, variances
        )
        a, b = 3 * rake(PRIOR, COUNTS), PRIOR
        np.testing.assert_allclose(shares, [a / (a + b), b / (a + b)], atol=0.001)


class TestAllocate(unittest.TestCase):
    def test_everyone_is_placed_once_and_households_stay_together(self):
        counts = np.array([COUNTS, [70.0, 30.0, 10.0, 90.0]])
        population = np.array([100.0, 100.0])
        shares = fit_puma(MEMBERS, 2 * PRIOR, population, counts, np.ones((2, 4)))
        # Two people per household, in scrambled order.
        household = np.array([3, 0, 1, 2, 0, 3, 2, 1])
        puma = PumaShares(np.arange(8), household, ["a", "b"], shares)
        one_member, the_other = np.zeros(8), np.zeros(8)
        one_member[[1, 2, 3, 0]] = the_other[[4, 7, 6, 5]] = [5, 6, 7, 8]
        placed = allocate([puma], one_member)
        self.assertAlmostEqual(sum(placed.values()), 5 + 6 + 7 + 8, places=4)
        self.assertEqual(placed, allocate([puma], the_other))


if __name__ == "__main__":
    unittest.main()
