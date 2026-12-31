# Where Real Californians Live

An interactive map of California subcultures, built from Census data. Each subculture (a "cohort") is defined by answers to the American Community Survey. The map shows where the people who fit live, as dots inside census tracts.

Live site: https://real-californians-map.vercel.app

The definitions are opinions, and they are all in [`web/lib/library.json`](./web/lib/library.json). How they are applied to the data is described, with sources, in [METHODOLOGY.md](./METHODOLOGY.md).

## See the map

You need Node 18 or later. From `web/`:

```sh
npm install
npm run dev
```

Then open http://localhost:3000. The map data is included in this repository.

## Change a cohort

This needs the Python pipeline. Set it up as described in [data-pipeline/README.md](./data-pipeline/README.md), then edit `web/lib/library.json` and rebuild the map files from `data-pipeline/`:

```sh
python scripts/generate_cohort_files.py
```

Reload the page to see the result.

## What is here

| Folder or file | Contents |
|---|---|
| [`web/`](./web/README.md) | The Next.js site, the cohort library and the map data |
| [`data-pipeline/`](./data-pipeline/README.md) | Python code that scores cohorts and places people in tracts |
| [`METHODOLOGY.md`](./METHODOLOGY.md) | Data, method, checks, limitations and references |
| [`docs/fields.md`](./docs/fields.md) | The survey fields a cohort can use |
| [`docs/cohort_api_spec.md`](./docs/cohort_api_spec.md) | The scoring service's request and response |
| [`docs/future_work.md`](./docs/future_work.md), [`docs/product_ideas.md`](./docs/product_ideas.md) | Ideas for later |

## Data sources

- American Community Survey (ACS) Public Use Microdata Sample, 2019–2023, California: 1.85 million person records, about 5% of the population
- ACS 5-year detailed tables, 2019–2023, by census tract
- 2020 Census Demographic and Housing Characteristics File, used to check the result
- Census Bureau tract boundaries, state boundary and tract-to-PUMA crosswalk
- [OpenFreeMap](https://openfreemap.org) for the basemap

## License

MIT. See [LICENSE](./LICENSE).
