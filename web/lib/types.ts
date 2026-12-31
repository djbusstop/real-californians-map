// Shared types for the page and the map.
// Keep this file boring: shape definitions only, no logic.

export interface Cohort {
  id: string;
  name: string;
  color: string;
  // Optional editorial vibe, from library.json.
  vibe?: string | null;
  tract_scores: Record<string, Record<string, number>>;
  stats: Record<string, unknown>;
}
