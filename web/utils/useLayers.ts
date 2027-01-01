import { useEffect, useMemo, useState } from "react";
import type { Subpopulation } from "@/lib/types";

// Which subpopulations are shown on the map. The choice is kept in the URL
// as ?layers=key,key so that a view can be shared. No `layers` means every
// subpopulation, and keys that match no subpopulation are ignored.
export function useLayers(subpopulations: Subpopulation[]) {
  const [visibleKeys, setVisibleKeys] = useState<Set<string>>(
    () => new Set(subpopulations.map((c) => c.key)),
  );

  // Read after mount, because the page is rendered ahead of time without
  // knowing the URL's query.
  useEffect(() => {
    const layers = new URLSearchParams(window.location.search).get("layers");
    if (layers !== null) setVisibleKeys(new Set(layers.split(",")));
  }, []);

  const visibleSubpopulations = useMemo<Subpopulation[]>(
    () => subpopulations.filter((c) => visibleKeys.has(c.key)),
    [subpopulations, visibleKeys],
  );

  const show = (next: Subpopulation[]) => {
    const keys = next.map((c) => c.key);
    setVisibleKeys(new Set(keys));
    const query =
      keys.length === subpopulations.length ? "" : `?layers=${keys.join(",")}`;
    const { pathname, hash } = window.location;
    window.history.replaceState(
      window.history.state,
      "",
      pathname + query + hash,
    );
  };

  const toggle = (subpopulation: Subpopulation) =>
    show(
      subpopulations.filter(
        (c) => visibleKeys.has(c.key) !== (c.key === subpopulation.key),
      ),
    );

  const clear = () => show([]);

  return { visibleSubpopulations, toggle, clear };
}
