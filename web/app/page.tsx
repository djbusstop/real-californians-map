import { readFile } from "node:fs/promises";
import path from "node:path";

import library from "@/lib/library.json";
import { SUBPOPULATION_API_BASE } from "@/lib/constants";
import type { Subpopulation } from "@/lib/types";
import MapView from "@/components/MapView";

const SUBPOPULATIONS_DIR = path.join(
  process.cwd(),
  "public",
  "data",
  "subpopulations",
);

async function loadFromDisk(
  c: (typeof library)[number],
): Promise<Subpopulation | null> {
  try {
    const text = await readFile(
      path.join(SUBPOPULATIONS_DIR, `${c.id}.json`),
      "utf-8",
    );
    return { ...JSON.parse(text), key: c.id, color: c.color };
  } catch {
    return null;
  }
}

async function loadFromApi(
  c: (typeof library)[number],
): Promise<Subpopulation | null> {
  try {
    const res = await fetch(`${SUBPOPULATION_API_BASE}/score`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(c),
      cache: "no-store",
    });
    if (!res.ok) return null;
    return { ...(await res.json()), key: c.id, color: c.color };
  } catch {
    return null;
  }
}

async function loadSubpopulation(
  c: (typeof library)[number],
): Promise<Subpopulation | null> {
  return (await loadFromDisk(c)) ?? (await loadFromApi(c));
}

export default async function Home() {
  const loaded = await Promise.all(library.map(loadSubpopulation));
  const subpopulations = loaded.filter((c): c is Subpopulation => c !== null);

  return (
    <main
      style={{
        width: "100vw",
        height: "100vh",
        overflow: "hidden",
        position: "relative",
      }}
    >
      <MapView subpopulations={subpopulations} />
    </main>
  );
}
