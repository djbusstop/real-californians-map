// Shared types for the page and the map.
// Keep this file boring: shape definitions only, no logic.

export interface Subpopulation {
  // The subpopulation's id in library.json, used in links and exports. It
  // stays the same when the definition changes.
  key: string;
  // A hash of the definition, and the key inside each tract_scores entry.
  id: string;
  name: string;
  color: string;
  // Optional editorial vibe, from library.json.
  vibe?: string | null;
  tract_scores: Record<string, Record<string, number>>;
  stats: Record<string, unknown>;
}
