// SQLite sends UTC without an offset. Render in the laptop's local time.
export const timestamp = (value) =>
  new Date(value.replace(" ", "T") + "Z").toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "medium",
  });
export const query = (filters) =>
  new URLSearchParams(
    Object.entries(filters).filter(([, v]) => v !== ""),
  ).toString();
export const percent = (value) =>
  value == null ? "—" : Math.round(value * 100) + "%";
