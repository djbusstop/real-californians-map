# Web app

A Next.js app that draws the cohorts on a MapLibre map of California. To run it, see [Where Real Californians Live](../README.md).

## How it works

- `app/page.tsx` reads `lib/library.json`, then loads each cohort's tract counts from `public/data/cohorts/<id>.json`. If a cohort has no file, it asks the scoring service (`POST /score`). If that fails too, the cohort is left off the map.
- `components/MapView.tsx` loads the tract boundaries from `public/data/tracts_ca.geojson`, which is about 85 MB, and draws the dots. One dot is about 10 people, at a random point in the tract. The dots are placed again each time the page loads or a cohort is switched on or off.
- The legend switches cohorts on and off, and a slider changes the dot size. The legend is hidden on screens up to 768 pixels wide.

## Settings

| Setting | Where |
|---|---|
| Cohort definitions, names and colors | `lib/library.json` |
| People per dot (`DOTS_PER_UNIT`) | `components/MapView.tsx` |
| Dot size at each zoom level (`BASE_RADIUS_STOPS`) | `components/MapView.tsx` |
| Address of the scoring service | `COHORT_API_BASE` environment variable, `http://localhost:8000` by default |

After changing a definition, rebuild the cohort files. See [data-pipeline/README.md](../data-pipeline/README.md#change-a-cohort).

## Files

```
app/page.tsx             Loads the cohorts and renders the map
app/layout.tsx           Page title and root layout
app/globals.css          Styles
components/MapView.tsx   Map, dots, legend and dot-size slider
lib/library.json         Cohort definitions
lib/constants.ts         Scoring service address
lib/types.ts             Shared types
utils/dotgen.ts          Random points inside tracts
public/data/             Tract boundaries and one file per cohort
```
