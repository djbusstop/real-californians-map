"""Per-record subpopulation scoring and PUMA aggregation.

Owns the editorial layer of the pipeline: how individual PUMS person
records get evaluated against a subpopulation's traits, gated by the
required ones, scored on the optional ones, thresholded into a
binary membership indicator, and added up by PUMA.

Methodology references live in METHODOLOGY.md ("Scoring") and in each
function's docstring.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


# Default membership threshold τ. A PUMS record counts as a subpopulation
# member iff every required condition passes AND it earns at least this share
# of the points available from the optional traits. Override per subpopulation
# by adding `threshold:` to the subpopulation entry in web/lib/library.json.
# See METHODOLOGY.md "Scoring" for rationale.
DEFAULT_MEMBERSHIP_THRESHOLD: float = 0.5


# Track unknown fields seen during scoring so we warn once per field per run
# rather than spamming for every subpopulation that uses the same typo.
_UNKNOWN_FIELDS_WARNED: set[str] = set()

# First and last PUMS code in each SOC major group (OCCP) and NAICS sector
# (INDP). PUMS uses its own 4-digit codes, so the group cannot be computed from
# the number. Valid for 2019-2023; recheck when the PUMS vintage changes.
# Official codes: https://www2.census.gov/programs-surveys/acs/tech_docs/pums/data_dict/PUMS_Data_Dictionary_2019-2023.txt
# How these were checked: METHODOLOGY.md, "Coded answers".
CODE_RANGES: dict[str, dict[int, tuple[int, int]]] = {
    "occupation_soc_major": {
        11: (10, 440),      # management
        13: (500, 960),     # business and finance
        15: (1005, 1240),   # computer and math
        17: (1305, 1560),   # architecture and engineering
        19: (1600, 1980),   # science
        21: (2001, 2060),   # community and social service
        23: (2100, 2180),   # legal
        25: (2205, 2555),   # education and library
        27: (2600, 2920),   # arts, design, media, sports
        29: (3000, 3550),   # health care practitioners
        31: (3601, 3655),   # health care support
        33: (3700, 3960),   # protective service
        35: (4000, 4160),   # food preparation and serving
        37: (4200, 4255),   # cleaning and maintenance
        39: (4330, 4655),   # personal care
        41: (4700, 4965),   # sales
        43: (5000, 5940),   # office support
        45: (6005, 6130),   # farming, fishing, forestry
        47: (6200, 6950),   # construction and extraction
        49: (7000, 7640),   # installation and repair
        51: (7700, 8990),   # production
        53: (9005, 9760),   # transportation and moving
        55: (9800, 9830),   # military
    },
    "industry_naics": {
        11: (170, 290),     # agriculture
        51: (6470, 6781),   # information
        54: (7270, 7490),   # professional services
        61: (7860, 7890),   # education
        62: (7970, 8470),   # health care and social assistance
        71: (8561, 8590),   # arts and recreation
        72: (8660, 8690),   # accommodation and food
    },
}


def eval_condition(df: pd.DataFrame, cond: dict) -> pd.Series:
    """Returns a 0..1 Series indicating how well each row satisfies the condition.

    If the named field is not in the DataFrame, returns all zeros (so the
    subpopulation still scores) but prints a warning once per unique missing field.
    Common cause: a typo in web/lib/library.json (e.g., AGEPP for AGEP).
    """
    if cond.get("computed") == "modal":
        # Special-cased upstream.
        return pd.Series(0.0, index=df.index)
    field = cond["field"]
    if field not in df.columns:
        if field not in _UNKNOWN_FIELDS_WARNED:
            print(
                f"[warn] field '{field}' not in PUMS DataFrame columns. "
                "All conditions referencing this field will score 0. "
                "Check spelling in web/lib/library.json against PERSON_VARS / HOUSING_VARS."
            )
            _UNKNOWN_FIELDS_WARNED.add(field)
        return pd.Series(0.0, index=df.index)
    series = df[field]
    op = cond["op"]
    value = cond["value"]

    if op == "eq":
        return (series == value).astype(float)
    if op == "in":
        return series.isin(value).astype(float)
    if op == "range":
        lo, hi = value
        return ((series >= lo) & (series <= hi)).astype(float)
    if op == "gte":
        return (series >= value).astype(float)
    if op == "lte":
        return (series <= value).astype(float)
    if op in CODE_RANGES:
        match = pd.Series(False, index=df.index)
        for group in value:
            if group not in CODE_RANGES[op]:
                raise ValueError(f"{op} has no group {group!r}")
            match |= series.between(*CODE_RANGES[op][group])
        return match.astype(float)
    if op == "spanish":
        # LANP code 1200 = Spanish in PUMS.
        return (series == 1200).astype(float)
    if op == "percentile_gte":
        threshold = df[field].quantile(value / 100.0)
        return (series >= threshold).astype(float)
    raise ValueError(f"Unknown operator: {op}")


def score_subpopulation(df: pd.DataFrame, sub: dict) -> tuple[pd.Series, pd.Series]:
    """Find who is eligible for a subpopulation, and how well each of them fits it.

    Required conditions decide who is eligible and earn nothing. Each optional
    trait is a question about one field. Its answers carry weights, and a record
    earns the highest weight among the answers it matches. The fit score is the
    points earned as a share of the most the traits can give.

    Returns
    -------
    gate : pd.Series[bool]
        True if every required condition holds.
    fit_score : pd.Series[float]
        Between 0 and 1; 0 for records that are not eligible. A subpopulation with no
        optional traits has nothing left to score, so everyone eligible gets 1.

    Sources
    -------
    Eligibility, then a weighted share of yes/no conditions, then a cutoff:
    the UK's official measure of low income and material deprivation (DWP 2024),
    https://www.gov.uk/government/statistics/households-below-average-income-for-financial-years-ending-1995-to-2023/households-below-average-income-series-quality-and-methodology-information-report-fye-2023
    The same form in geography, for choosing suitable land: Eastman (1999),
    https://www.geos.ed.ac.uk/~gisteac/gis_book_abridged/files/ch35.pdf
    Weights chosen by judgement: Alkire & Foster (2011),
    https://doi.org/10.1016/j.jpubeco.2010.11.006, and Decancq & Lugo (2009),
    https://www.ophi.org.uk/sites/default/files/OPHI-wp18.pdf
    Traits as questions whose answers carry points, with a cutoff, used to
    target people: Schreiner (2011),
    https://www.findevgateway.org/sites/default/files/publications/files/mfg-en-paper-a-simple-poverty-scorecard-for-timor-leste-sep-2011.pdf
    """
    gate = pd.Series(True, index=df.index)
    for cond in sub["required"]:
        gate &= eval_condition(df, cond).astype(bool)

    points = pd.Series(0.0, index=df.index)
    available = 0.0
    for trait in sub.get("optional", []):
        earned = [
            answer["weight"] * eval_condition(df, {"field": trait["field"], **answer})
            for answer in trait["answers"]
        ]
        points += np.maximum.reduce(earned)
        available += max(answer["weight"] for answer in trait["answers"])

    fit_score = points / available if available else points + 1.0
    return gate, fit_score.where(gate, 0.0)


def compute_membership(
    gate: pd.Series, fit_score: pd.Series, threshold: float
) -> pd.Series:
    """1 for subpopulation members, 0 for everyone else.

    A member is eligible and has a fit score at or above the threshold. The
    threshold is the author's judgement of how close a fit is close enough, like
    the poverty cutoff in Alkire & Foster (2011),
    https://doi.org/10.1016/j.jpubeco.2010.11.006. Freeman (2005) calls the
    cutoff used to define gentrifying neighborhoods "admittedly arbitrary" and
    repeats the analysis with another, https://doi.org/10.1177/1078087404273341.
    scripts/check_robustness.py does the same for each subpopulation.
    """
    return (gate & (fit_score >= threshold)).astype(float)


def aggregate_to_puma(df: pd.DataFrame, indicators: dict[str, pd.Series]) -> dict:
    """Weight per-record indicator series by person weight (PWGTP), sum per
    PUMA, and return:
        { puma_code: { subpopulation_id: weighted_count } }

    With membership as the input indicator, the output is the weighted
    population count of subpopulation members per PUMA, a well-defined population
    total. Adding up the weights of everyone with a characteristic is how the
    Census Bureau says to estimate from PUMS (Accuracy of the PUMS 2019-2023,
    "Estimation"):
    https://www2.census.gov/programs-surveys/acs/tech_docs/pums/accuracy/2019_2023AccuracyPUMS.pdf
    """
    out: dict[str, dict[str, float]] = {}
    for sub_id, indicator in indicators.items():
        weighted = indicator * df["PWGTP"]
        per_puma = weighted.groupby(df["PUMA"]).sum()
        for puma, val in per_puma.items():
            out.setdefault(str(puma), {})[sub_id] = round(float(val), 1)
    return out
