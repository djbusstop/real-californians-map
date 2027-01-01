# Complex People Population Model

A model of where people with a particular combination of traits live in California, built from Census data. Give it several facts about the same person, and it estimates how many people like that live in each census tract.

The interactive map shows the results. Each group on it is defined by answers to the American Community Survey, and the people who fit are drawn as dots inside census tracts.

Live site: https://real-californians-map.vercel.app

The definitions are opinions, and they are all in [`web/lib/library.json`](./web/lib/library.json). How they are applied to the data is described, with sources, in [METHODOLOGY.md](./METHODOLOGY.md).

## See the map

You need Node 18 or later. From `web/`:

```sh
npm install
npm run dev
```

Then open http://localhost:3000. The map data is included in this repository.

## Change a group

This needs the Complex People Population Model. Set it up as described in [data-pipeline/README.md](./data-pipeline/README.md), then edit `web/lib/library.json` and rebuild the map files from `data-pipeline/`:

```sh
python scripts/generate_subpopulation_files.py
```

Reload the page to see the result.

## What is here

| Folder or file | Contents |
|---|---|
| [`web/`](./web/README.md) | The Next.js site, the group library and the map data |
| [`data-pipeline/`](./data-pipeline/README.md) | The Complex People Population Model: Python code that scores groups and places people in tracts |
| [`METHODOLOGY.md`](./METHODOLOGY.md) | Data, method, checks, limitations and references |
| [`docs/fields.md`](./docs/fields.md) | The survey fields a group can use |
| [`docs/inputs.md`](./docs/inputs.md) | The same fields grouped into the questions a person would ask |
| [`docs/subpopulation_api_spec.md`](./docs/subpopulation_api_spec.md) | The scoring service's request and response |
| [`docs/future_work.md`](./docs/future_work.md), [`docs/product_ideas.md`](./docs/product_ideas.md) | Ideas for later |

## Data sources

- American Community Survey (ACS) Public Use Microdata Sample, 2019–2023, California: 1.85 million person records, about 5% of the population
- ACS 5-year detailed tables, 2019–2023, by census tract
- 2020 Census Demographic and Housing Characteristics File, used to check the result
- Census Bureau tract boundaries, state boundary and tract-to-PUMA crosswalk
- [OpenFreeMap](https://openfreemap.org) for the basemap

## License

MIT. See [LICENSE](./LICENSE).
