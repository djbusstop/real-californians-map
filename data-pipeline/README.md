# Complex People Population Model

Python code that decides who belongs to each subpopulation and estimates which census tracts they live in. The method and its sources are in [METHODOLOGY.md](../METHODOLOGY.md).

## Set up

You need Python 3.9 or later and a free [Census API key](https://api.census.gov/data/key_signup.html). From `data-pipeline/`:

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export CENSUS_API_KEY=your-key
python data_prep.py
```

`data_prep.py` downloads the survey (about 365 MB) and saves the fields listed in `config/pums_fields.yaml` as `cache/census/pums_ca.parquet`. The key is used once, to download the tract tables the first time subpopulations are scored.

## Change a subpopulation

Subpopulations are defined in `../web/lib/library.json`:

| Key | Meaning |
|---|---|
| `id`, `name`, `vibe`, `color` | Identity and display |
| `required` | Conditions a person must meet to be eligible. Conditions in an `any` list need only one to be met |
| `optional` | Traits that earn points. Only a person's best matching answer to each trait counts |
| `threshold` | Share of the available points a member must earn, 0.5 if left out |
| `proxy_gap` | What the census cannot show about the subpopulation |

The fields are listed in [`docs/fields.md`](../docs/fields.md) and the operators in [`docs/subpopulation_api_spec.md`](../docs/subpopulation_api_spec.md#24-conditions-and-traits). After editing:

1. `python scripts/describe_subpopulations.py` prints each condition beside its official Census label, to check that every code means what you intended.
2. `python scripts/check_robustness.py` shows how much the result depends on the threshold and the weights.
3. `python scripts/generate_subpopulation_files.py` rebuilds the files the site shows.

**To use a field that is not loaded,** add it to `config/pums_fields.yaml`. The survey file is rebuilt the next time it is needed.

**To add a tract table,** list its cells in `config/tract_tables.yaml` with the survey answers that mean the same people, then run `tests/test_tract_tables.py` and `tests/check_placement.py`.

## Run the scoring service

```sh
uvicorn server:app --port 8000
```

It takes about half a minute to start, because it places every surveyed household in tracts first. A subpopulation then takes about a second. The request and response are in [`docs/subpopulation_api_spec.md`](../docs/subpopulation_api_spec.md).

## Saved files

| Path | Contents |
|---|---|
| `cache/census/pums_persons_ca.zip`, `cache/census/pums_housing_ca.zip` | The survey as downloaded |
| `cache/census/pums_ca.parquet` | Person and household records joined, in 2023 dollars |
| `cache/census/2023_acs_acs5_*.parquet` | The tract tables in `config/tract_tables.yaml` |
| `cache/census/2020_dec_dhc_*.parquet` | 2020 Census tables, read only by `tests/check_placement.py` |
| `cache/census/tract_puma_crosswalk_ca.csv` | Which PUMA each tract is in |
| `cache/census/tract_shp/`, `cache/census/state_shp/` | Boundary files |
| `cache/subpopulations/response_<hash>.json` | One result per subpopulation definition |

**Delete `cache/subpopulations/` after changing the data, the code or a file in `config/`.** Its file names depend only on the subpopulation definition, so old results would be reused.

## Files

```
paths.py                Where the files are
data_prep.py            Downloads and joins the survey; tract-to-PUMA crosswalk
scoring.py              Who is eligible, who fits, and PUMA totals
tract_tables.py         Published tract counts, and the same people in the survey
allocation.py           Places surveyed households in tracts
service.py              Scores one subpopulation from start to finish
server.py               The HTTP service
config/
  pums_fields.yaml                    The survey fields that are loaded
  tract_tables.yaml                   Which tables are used, and what each one counts
  code_groups.yaml                    The survey codes in each occupation group and industry sector
cache/                                Not in git
  census/                             Downloads from the Census Bureau, and tables made from them
  subpopulations/                     One result per subpopulation definition
scripts/
  describe_subpopulations.py          Each condition beside its official label
  check_robustness.py                 How much each subpopulation depends on its threshold and weights
  generate_subpopulation_files.py     The subpopulation files the site shows
  generate_clipped_tracts.py          The tract boundaries the site shows
tests/
  test_*.py                           Unit tests: python -m unittest discover -s tests
  check_placement.py                  Placement against published margins of error and the 2020 Census
  smoke_latency.py                    Time to load the data and score one subpopulation
```
