import { useEffect, useMemo, useState } from "react";
import type { Cohort } from "@/lib/types";

// Which cohorts are shown on the map. The choice is kept in the URL as
// ?layers=key,key so that a view can be shared. No `layers` means every
// cohort, and keys that match no cohort are ignored.
export function useLayers(cohorts: Cohort[]) {
  const [visibleKeys, setVisibleKeys] = useState<Set<string>>(
    () => new Set(cohorts.map((c) => c.key)),
  );

  // Read after mount, because the page is rendered ahead of time without
  // knowing the URL's query.
  useEffect(() => {
    const layers = new URLSearchParams(window.location.search).get("layers");
    if (layers !== null) setVisibleKeys(new Set(layers.split(",")));
  }, []);

  const visibleCohorts = useMemo<Cohort[]>(
    () => cohorts.filter((c) => visibleKeys.has(c.key)),
    [cohorts, visibleKeys],
  );

  const show = (next: Cohort[]) => {
    const keys = next.map((c) => c.key);
    setVisibleKeys(new Set(keys));
    const query =
      keys.length === cohorts.length ? "" : `?layers=${keys.join(",")}`;
    const { pathname, hash } = window.location;
    window.history.replaceState(
      window.history.state,
      "",
      pathname + query + hash,
    );
  };

  const toggle = (cohort: Cohort) =>
    show(
      cohorts.filter((c) => visibleKeys.has(c.key) !== (c.key === cohort.key)),
    );

  const clear = () => show([]);

  return { visibleCohorts, toggle, clear };
}
