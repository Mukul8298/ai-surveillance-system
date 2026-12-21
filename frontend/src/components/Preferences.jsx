import { useState } from "react";
import { api } from "../services/api";
import { percent } from "../utils/format";
// Shared controls keep live monitoring and settings in sync with the same API.
export default function Preferences({ settings, full = false }) {
  const [values, set] = useState(settings),
    [saved, update] = useState(settings),
    [message, notify] = useState("");
  function change(key, value) {
    set({ ...values, [key]: value });
    notify("");
  }
  async function save(e) {
    e.preventDefault();
    if (
      values.retention_days < saved.retention_days &&
      !confirm(
        "Permanently delete events outside the shorter retention period?",
      )
    )
      return;
    const patch = Object.fromEntries(
      Object.entries(values).filter(([k, v]) => saved[k] !== v),
    );
    if (!Object.keys(patch).length) return notify("No changes");
    try {
      const next = await api("/settings", "PUT", patch);
      set(next);
      update(next);
      notify("Settings saved");
    } catch (err) {
      notify(err.message);
    }
  }
  return (
    <form onSubmit={save} className="panel stack">
      <h2>Processing settings</h2>
      <label>
        Detection confidence · {percent(values.confidence)}
        <input
          type="range"
          min=".1"
          max=".95"
          step=".05"
          value={values.confidence}
          onChange={(e) => change("confidence", Number(e.target.value))}
        />
      </label>
      <label>
        Inference resolution
        <select
          value={values.resolution}
          onChange={(e) => change("resolution", Number(e.target.value))}
        >
          {[320, 416, 512, 640].map((n) => (
            <option key={n} value={n}>
              {n} px
            </option>
          ))}
        </select>
      </label>
      {full && (
        <>
          {Object.entries({
            sample_every: ["Process every Nth frame", 1, 30],
            interval: ["Seconds between events per class", 1, 3600],
            motion_area: ["Minimum motion area (px²)", 50, 20000],
            retention_days: ["Keep events for days", 1, 365],
          }).map(([key, [title, min, max]]) => (
            <label key={key}>
              {title}
              <input
                type="number"
                required
                min={min}
                max={max}
                value={values[key]}
                onChange={(e) =>
                  change(
                    key,
                    e.target.value === "" ? "" : Number(e.target.value),
                  )
                }
              />
            </label>
          ))}
          <h2>Notifications and privacy</h2>
          {Object.entries({
            notifications: "Create in-app alerts for new events",
            store_events: "Save event metadata locally",
          }).map(([key, title]) => (
            <label className="check" key={key}>
              <input
                type="checkbox"
                checked={values[key]}
                onChange={(e) => change(key, e.target.checked)}
              />
              {title}
            </label>
          ))}
          <p>
            Video stays in memory. Switching off metadata storage also stops new
            alerts. Existing events expire according to retention.
          </p>
        </>
      )}
      <button className="secondary">Apply settings</button>
      {message && <p role="status">{message}</p>}
    </form>
  );
}
