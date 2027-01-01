"""How much does each subpopulation depend on its cutoff and its weights?

Both are judgements, so results should hold up when they are nudged. For each
library subpopulation this reports, compared with the published definition:

- size: how many people there are now
- same people: of everyone in either version, the share in both
- moved: the share of the subpopulation that ends up in a different PUMA

once with the cutoff 0.05 lower and higher, and once with the weight of every
answer multiplied by a random number between 0.5 and 1.5, repeated 200 times (the
median is shown). The sizes of these nudges are our choice.

Sources
-------
Testing whether results survive other reasonable cutoffs and weights: Alkire et
al. (2015), ch. 8, https://ophi.org.uk/sites/default/files/2024-03/OPHIWP089_Ch8.pdf
Drawing the weights at random and repeating: Saisana, Saltelli & Tarantola
(2005), https://doi.org/10.1111/j.1467-985X.2005.00350.x

    python3 data-pipeline/scripts/check_robustness.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

_DATA_PIPELINE_DIR = Path(__file__).resolve().parent.parent
if str(_DATA_PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(_DATA_PIPELINE_DIR))

from data_prep import fetch_pums  # noqa: E402
from paths import LIBRARY  # noqa: E402
from scoring import (  # noqa: E402
    DEFAULT_MEMBERSHIP_THRESHOLD,
    eval_condition,
    score_subpopulation,
)

CUTOFF_STEP = 0.05
WEIGHT_FACTORS = (0.5, 1.5)
DRAWS = 200


def main() -> None:
    pums = fetch_pums()
    random = np.random.default_rng(0)
    print(f"\n{'':28s}{'members':>10s}  {'change':16s}{'size':>7s}{'same people':>13s}{'moved':>7s}")
    for subpopulation in json.loads(LIBRARY.read_text()):
        optional = subpopulation.get("optional", [])
        if not optional:
            print(
                f"{subpopulation['name']:28s}{'':12s}no optional traits, so nothing to vary"
            )
            continue
        threshold = subpopulation.get("threshold", DEFAULT_MEMBERSHIP_THRESHOLD)
        gate, fit = score_subpopulation(pums, subpopulation)
        eligible = pums[gate]
        fit = fit[gate].to_numpy()
        people = eligible["PWGTP"].to_numpy(float)
        puma = np.unique(eligible["PUMA"], return_inverse=True)[1]
        traits = [
            (
                np.array([a["weight"] for a in trait["answers"]]),
                np.array([eval_condition(eligible, {"field": trait["field"], **a}) for a in trait["answers"]]),
            )
            for trait in optional
        ]
        published = fit >= threshold

        def compare(member):
            size = people[member].sum() / people[published].sum()
            both = people[member & published].sum() / people[member | published].sum()
            where = [np.bincount(puma, people * m) for m in (member, published)]
            moved = np.abs(where[0] / where[0].sum() - where[1] / where[1].sum())
            return size, both, moved.sum() / 2

        rows = {
            f"cutoff {step:+.2f}": compare(fit >= threshold + step)
            for step in (-CUTOFF_STEP, CUTOFF_STEP)
        }
        draws = []
        for _ in range(DRAWS):
            points, available = np.zeros(len(eligible)), 0.0
            for weights, matches in traits:
                w = weights * random.uniform(*WEIGHT_FACTORS, len(weights))
                points += (w[:, None] * matches).max(axis=0)
                available += w.max()
            draws.append(compare(points / available >= threshold))
        rows["weights"] = np.median(draws, axis=0)

        label = f"{subpopulation['name']:28s}{people[published].sum():10,.0f}"
        for change, (size, both, moved) in rows.items():
            print(f"{label:38s}  {change:16s}{size:7.0%}{both:13.0%}{moved:7.0%}")
            label = ""


if __name__ == "__main__":
    main()
