# Web app

A Next.js app that draws the groups on a MapLibre map of California. To run it, see [the main README](../README.md).

## How it works

- `app/page.tsx` reads `lib/library.json`, then loads each group's tract counts from `public/data/subpopulations/<id>.json`. If a group has no file, it asks the scoring service (`POST /score`). If that fails too, the group is left off the map.
- `components/MapView.tsx` loads the tract boundaries from `public/data/tracts_ca.geojson`, which is about 85 MB, and draws the dots. One dot is about 10 people, at a random point in the tract. The dots are placed again each time the page loads or a group is switched on or off.
- The legend switches groups on and off, and a slider changes the dot size.
- The address holds the view, so copying it shares what is on screen: `?layers=evil_dads,queer_leftist#map=9/35.45/-120.7/30/45`. `layers` lists group ids from `lib/library.json`; without it, every group is shown. `map` is zoom, latitude, longitude, rotation and tilt.
- **capture** saves a JPEG of the current view, 3,300 pixels on its long side (11 inches at 300 dots per inch), with a legend of the groups that are switched on and the map credits.
- **export** saves a CSV with one column per group that is switched on, and one row per census tract where any of them has a count, across all of California. The values are estimated people. Estimates for a single tract are rough: see the limitations in [METHODOLOGY.md](../METHODOLOGY.md).

## Settings

| Setting | Where |
|---|---|
| Group definitions, names and colors | `lib/library.json` |
| People per dot (`DOTS_PER_UNIT`) | `components/MapView.tsx` |
| Dot size at each zoom level (`BASE_RADIUS_STOPS`) | `components/MapView.tsx` |
| Size and quality of a captured picture (`LONG_SIDE`, `JPEG_QUALITY`) | `utils/capture.ts` |
| Address of the scoring service | `SUBPOPULATION_API_BASE` environment variable, `http://localhost:8000` by default |

After changing a definition, rebuild the group files. See [data-pipeline/README.md](../data-pipeline/README.md#change-a-subpopulation).

## Files

```
app/page.tsx             Loads the groups and renders the map
app/layout.tsx           Page title and root layout
app/globals.css          Styles
components/MapView.tsx   Map, dots, legend, dot-size slider and buttons
lib/library.json         Group definitions
lib/constants.ts         Scoring service address
lib/types.ts             Shared types
utils/dotgen.ts          Random points inside tracts
utils/useLayers.ts       Which groups are shown, kept in the address
utils/capture.ts         Print-quality picture of the map
utils/csv.ts             Tract counts as CSV
utils/download.ts        Saves a file
public/data/             Tract boundaries and one file per group
```
