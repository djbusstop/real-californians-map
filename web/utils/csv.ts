import type { Subpopulation } from "@/lib/types";

// One row per tract and one column per subpopulation: the estimated number
// of people. Covers every tract with a count, wherever the map is.
export function tractCsv(subpopulations: Subpopulation[]): string {
  const tracts = new Set(subpopulations.flatMap((c) => Object.keys(c.tract_scores)));
  const header = ["tract", ...subpopulations.map((c) => c.key)];
  const rows = [...tracts]
    .sort()
    .map((t) => [t, ...subpopulations.map((c) => c.tract_scores[t]?.[c.id] ?? 0)]);
  return [header, ...rows].map((row) => row.join(",")).join("\n");
}
