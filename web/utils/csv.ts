import type { Cohort } from "@/lib/types";

// One row per tract and one column per cohort: the estimated number of
// people. Covers every tract with a count, wherever the map is.
export function tractCsv(cohorts: Cohort[]): string {
  const tracts = new Set(cohorts.flatMap((c) => Object.keys(c.tract_scores)));
  const header = ["tract", ...cohorts.map((c) => c.key)];
  const rows = [...tracts]
    .sort()
    .map((t) => [t, ...cohorts.map((c) => c.tract_scores[t]?.[c.id] ?? 0)]);
  return [header, ...rows].map((row) => row.join(",")).join("\n");
}
