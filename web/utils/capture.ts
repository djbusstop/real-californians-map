import type { Map as MlMap } from "maplibre-gl";
import type { Subpopulation } from "@/lib/types";

// Pixels on the picture's long side: 11 inches at 300 dots per inch.
const LONG_SIDE = 3300;
const JPEG_QUALITY = 0.8;

// A picture of the map has to carry the same credits as the map itself.
// https://osmfoundation.org/wiki/Licence/Attribution_Guidelines
const CREDITS = [
  "OpenFreeMap © OpenMapTiles Data from OpenStreetMap",
  "openstreetmap.org/copyright",
];

const FONT = "ui-monospace, monospace";
const CARD = "rgba(255,255,255,0.85)";

// Make a print-quality JPEG of the current view, with a legend of the given
// subpopulations and the map credits.
export async function captureMap(
  map: MlMap,
  subpopulations: Subpopulation[],
): Promise<Blob> {
  const { clientWidth: width, clientHeight: height } = map.getCanvas();
  const canvas = await drawMap(map, LONG_SIDE / Math.max(width, height));

  // From here on, measure in screen pixels, as the map does.
  const ctx = canvas.getContext("2d")!;
  ctx.scale(canvas.width / width, canvas.height / height);
  ctx.textBaseline = "middle";
  if (subpopulations.length > 0) drawLegend(ctx, subpopulations);
  drawCredits(ctx, width, height);

  return new Promise((resolve, reject) =>
    canvas.toBlob(
      (blob) =>
        blob ? resolve(blob) : reject(new Error("Could not make the picture")),
      "image/jpeg",
      JPEG_QUALITY,
    ),
  );
}

// Redraw the map at `pixelRatio`, copy it, and put it back as it was. The copy
// is made on "idle", which fires at the end of a draw once every tile in view
// has loaded. The map's pixels cannot be read at any other time.
function drawMap(map: MlMap, pixelRatio: number): Promise<HTMLCanvasElement> {
  return new Promise((resolve) => {
    map.once("idle", () => {
      const source = map.getCanvas();
      const copy = document.createElement("canvas");
      copy.width = source.width;
      copy.height = source.height;
      copy.getContext("2d")!.drawImage(source, 0, 0);
      // Undefined goes back to following the screen's own pixel ratio.
      map.setPixelRatio(undefined!);
      map.redraw();
      resolve(copy);
    });
    map.setPixelRatio(pixelRatio);
  });
}

function drawLegend(
  ctx: CanvasRenderingContext2D,
  subpopulations: Subpopulation[],
) {
  ctx.font = `12px ${FONT}`;
  const textWidth = Math.max(
    ...subpopulations.map((c) => ctx.measureText(c.name).width),
  );
  ctx.fillStyle = CARD;
  ctx.fillRect(12, 12, textWidth + 34, subpopulations.length * 20 + 8);
  subpopulations.forEach((c, i) => {
    const y = 26 + i * 20;
    ctx.fillStyle = c.color;
    ctx.beginPath();
    ctx.arc(25, y, 5, 0, 2 * Math.PI);
    ctx.fill();
    ctx.fillStyle = "#1a1f2e";
    ctx.fillText(c.name, 38, y);
  });
}

function drawCredits(
  ctx: CanvasRenderingContext2D,
  width: number,
  height: number,
) {
  ctx.font = `9px ${FONT}`;
  const left = width - ctx.measureText(CREDITS[0]).width - 8;
  ctx.fillStyle = CARD;
  ctx.fillRect(left, height - 28, width - left, 28);
  ctx.fillStyle = "#6a7283";
  CREDITS.forEach((line, i) =>
    ctx.fillText(line, left + 4, height - 20 + i * 12),
  );
}
