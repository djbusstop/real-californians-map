# Real Californians: data pipeline

The Python side of the project. Three responsibilities:

1. **Build the PUMS parquet** (`data_prep.py`). Downloads CA PUMS 5-Year person + household CSVs, joins them on `SERIALNO`, derives the `SAME_SEX` household flag, and persists a single parquet to `cache/pums_ca.parquet`.
2. **Score cohorts on demand** (`server.py` + `service.py` + `scoring.py` + `allocation.py`). FastAPI service that takes a cohort definition over HTTP and returns tract-level scores plus summary figures. Responses are content-hash cached on disk.
3. **Generate clipped tract geometry** (`scripts/generate_clipped_tracts.py`). One-off script that fetches the TIGER tract shapefile and the cartographic boundary state file, intersects tracts with California's land polygon, and writes the result to `web/public/data/tracts_ca.geojson` for the frontend to render.

For the methodology (cohort definitions, scoring, placing people in tracts, limitations), see [METHODOLOGY.md](../METHODOLOGY.md) at the project root.

## Setup

```sh
cd data-pipeline
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Python 3.10+ is required.

Downloading the tract tables needs a free [Census API key](https://api.census.gov/data/key_signup.html) in the environment as `CENSUS_API_KEY`. Once they are cached it is no longer used.

## First-run build

```sh
python data_prep.py
python scripts/generate_clipped_tracts.py
```

`data_prep.py` downloads the CA PUMS 5-Year sample directly from the Census FTP (~400 MB person + ~120 MB housing) and writes the joined parquet. Total first run: 10-20 minutes depending on connection. Subsequent invocations validate the cached parquet column set; if a new field has been added to `pums_fields.yaml` and is referenced by a library cohort, the parquet is regenerated.

The 5-Year sample is ~5% of California (vs. ~1% for the 1-Year), so cohort counts are much more stable.

`scripts/generate_clipped_tracts.py` writes directly to `web/public/data/tracts_ca.geojson`. Run it whenever you want fresh tract boundaries (e.g. a new TIGER vintage).

## Running the scoring service

```sh
uvicorn server:app --host 0.0.0.0 --port 8000
```

Startup loads the survey, then places every household in a tract, which takes about half a minute. The first start also downloads the tract tables. After that each cohort is scored in about a second.

The endpoint contract lives in [`docs/cohort_api_spec.md`](../docs/cohort_api_spec.md).

## Cache layout

All derived artifacts live in `data-pipeline/cache/`:

- `pums_ca.parquet` — merged person + household records, plus the derived `SAME_SEX` flag, with dollar fields in 2023 dollars. Reusable for any subsequent analysis.
- `pums_persons_ca.zip`, `pums_housing_ca.zip` — raw Census FTP downloads, kept so re-parsing doesn't re-download.
- `state_shp/`, `tract_shp/` — extracted TIGER and cartographic-boundary shapefiles.
- `2023_acs_acs5_*.parquet` — one file per published tract table listed in `tract_tables.yaml`.
- `2020_dec_dhc_*.parquet` — 2020 Census tables, used only by `tests/check_placement.py`.
- `tract_puma_crosswalk_ca.csv` — Census tract-to-PUMA crosswalk, filtered to CA.

The cohort response cache lives in `cohort_cache/response_<hash>.json` (one file per unique cohort definition). Its names depend only on the definition, so delete the folder after changing the data, the code or `tract_tables.yaml`; otherwise old results are reused.

The parquet validates against the full current `PERSON_VARS + HOUSING_VARS` column list on every load; if any column the library or pipeline expects is missing, the parquet is regenerated. To force a full rebuild, delete `cache/pums_ca.parquet` (or the entire `cache/` folder).

## Editing cohorts

`../web/lib/library.json` is the source of truth. Each cohort has:

- `id`, `name`, `vibe` — display metadata
- `required` — conditions a person must meet to be eligible, each with `field`, `op` and `value`
- `optional` — traits that earn points. Each has a `field` and a list of `answers`, each with `op`, `value` and `weight`. Only a person's best matching answer counts, and a field can appear only once
- `threshold` — the share of the available points a member must earn (default 0.5)
- `proxy_gap` — what the census cannot show about this cohort

Use `required` only for what defines the group (e.g. a same-sex spouse for married gays). After changing a cohort:

1. Run `scripts/describe_cohorts.py` to check each code means what you intended.
2. Run `scripts/check_robustness.py` to see how much the result depends on the threshold and weights.
3. Run `scripts/generate_cohort_files.py` to rebuild the files the site shows.

No cohort says where its members live. That is worked out for every household at once from the tables in `tract_tables.yaml`; see [METHODOLOGY.md](../METHODOLOGY.md), "Placing people in tracts". To add a table, list its cells and the survey answers that mean the same thing, then run `tests/test_tract_tables.py` and `tests/check_placement.py`.

The site reads the files in `web/public/data/cohorts/` and asks the scoring service only for a cohort without one. No re-run of `data_prep.py` is needed after editing the library; only `pums_fields.yaml` changes (adding a new field referenced by a cohort) trigger a parquet rebuild on next service start.

`../docs/fields.md` is the reference for every PUMS variable currently loaded into the DataFrame.

## Operators for conditions and answers

- `eq` — field equals value
- `in` — field is in `[values]`
- `range` — field in `[lo, hi]`
- `gte` / `lte` — field >= / <= value
- `industry_naics` — field is an INDP code mapping to NAICS sector(s)
- `occupation_soc_major` — field is an OCCP code mapping to SOC major group(s)

## Module layout

```
data_prep.py            PUMS fetch + parquet build + tract↔PUMA crosswalk
                        + field catalog loader
scoring.py              Who is eligible, how well they fit, who is a member,
                        and PUMA totals
tract_tables.py         Published tract counts, and the same groups in PUMS
tract_tables.yaml       Which tables, and what each one counts
allocation.py           Places surveyed households in tracts
service.py              Orchestrator: ServerState (long-lived process state),
                        canonical_cohort_hash, score_one_cohort
server.py               FastAPI HTTP layer
pums_fields.yaml        PUMS field catalog with inline-comment descriptors
scripts/
  generate_clipped_tracts.py    Tract GeoJSON for the frontend
  describe_cohorts.py   Each cohort condition beside its official Census label
  check_robustness.py   How much each cohort depends on its threshold and weights
  generate_cohort_files.py      The cohort files the site shows
tests/
  smoke_latency.py      End-to-end /score latency check
  test_inputs.py        Code groups and dollar conversion
  test_scoring.py       Who counts as a member, and which definitions are refused
  test_service.py       Cohort hashing and the concentration index
  test_tract_tables.py  Survey totals against published totals
  test_allocation.py    The placement solver against known answers
  check_placement.py    Tract counts against margins of error and the 2020 Census
```

## Where this fits in the project

```
[ Census PUMS + ACS ]  →  [ data_prep.py builds parquet ]
[ TIGER + CB tracts ]  →  [ scripts/generate_clipped_tracts.py → web/public/data/tracts_ca.geojson ]
                                            ↓
                          [ server.py / service.py / scoring.py / allocation.py ]
                                            ↓ one file per cohort, or POST /score
                                  [ Next.js app renders dots ]
```

`data_prep.py` is the only place that touches raw PUMS. The FastAPI service is the only place that puts people in tracts. The Next.js app only reads cohort results, from file or from `/score`, and the clipped tract GeoJSON.
