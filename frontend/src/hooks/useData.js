import { useEffect, useState } from "react";
import { api } from "../services/api";
// Ignore late responses when navigation or a filter changes the URL.
export function useData(path, delay = 0, revision = 0) {
  const [data, set] = useState(),
    [error, fail] = useState("");
  useEffect(() => {
    let live = true,
      timer;
    async function refresh() {
      try {
        const value = await api(path);
        if (live) {
          set(value);
          fail("");
        }
      } catch (e) {
        if (live) fail(e.message);
      } finally {
        if (live && delay) timer = setTimeout(refresh, delay);
      }
    }
    refresh();
    return () => {
      live = false;
      clearTimeout(timer);
    };
  }, [path, delay, revision]);
  return [data, error];
}
