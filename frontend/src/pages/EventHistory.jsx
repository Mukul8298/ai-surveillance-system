import { useState } from "react";
import { Download, Trash2 } from "lucide-react";
import { timestamp, query, percent } from "../utils/format";
import { useData } from "../hooks/useData";
import { api } from "../services/api";
import LoadingSpinner from "../components/LoadingSpinner";
// Both screens use the same paginated filters. Only events can be deleted.
export default function EventHistory({
  alerts = false,
  cameras,
  refresh,
  revision,
}) {
  const [filters, update] = useState({ page: 1 }),
    [message, fail] = useState("");
  const path = alerts ? "/alerts" : "/events";
  const [data, error] = useData(path + "?" + query(filters), 4000, revision);
  function filter(key) {
    return {
      value: filters[key] || "",
      onChange: (e) => update({ ...filters, [key]: e.target.value, page: 1 }),
    };
  }
  async function act(id) {
    if (!alerts && !confirm("Delete this event and its alert permanently?"))
      return;
    try {
      await api(
        path + "/" + id,
        alerts ? "PATCH" : "DELETE",
        alerts ? { status: "reviewed" } : {},
      );
      fail("");
      refresh();
      if (data.items.length === 1 && filters.page > 1)
        update({ ...filters, page: filters.page - 1 });
    } catch (err) {
      fail(err.message);
    }
  }
  return (
    <>
      <div className="row">
        <h1>{alerts ? "Alerts" : "Event history"}</h1>
        {!alerts && (
          <a
            className="secondary"
            href={"/api/events/export?" + query(filters)}
            download
          >
            <Download size={17} />
            Export CSV
          </a>
        )}
      </div>
      {alerts && (
        <p>
          Detections are estimates. Review each alert before drawing
          conclusions.
        </p>
      )}
      <section className="panel stack">
        <div className="filters">
          <label>
            Search
            <input placeholder="Label or category" {...filter("q")} />
          </label>
          <label>
            Type
            <select {...filter("type")}>
              <option value="">All types</option>
              {["person", "object", "motion"].map((t) => (
                <option key={t}>{t}</option>
              ))}
            </select>
          </label>
          <label>
            Camera
            <select {...filter("camera_id")}>
              <option value="">All cameras</option>
              {cameras.items.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
          </label>
          {alerts && (
            <label>
              Status
              <select {...filter("status")}>
                <option value="">All statuses</option>
                <option>pending</option>
                <option>reviewed</option>
              </select>
            </label>
          )}
          {["from", "to"].map((k) => (
            <label key={k} className="capitalize">
              {k}
              <input type="date" {...filter(k)} />
            </label>
          ))}
          <button className="action" onClick={() => update({ page: 1 })}>
            Reset
          </button>
        </div>
        {message && <p role="alert">{message}</p>}
        {!data || error ? (
          <LoadingSpinner error={error} />
        ) : (
          <>
            <div className="overflow-auto">
              <table>
                <thead>
                  <tr>
                    {[
                      "ID",
                      "Detected at",
                      "Camera",
                      "Type",
                      ...(alerts
                        ? ["Alert", "Status", "Review"]
                        : ["Class", "Score", "People", "Delete"]),
                    ].map((t) => (
                      <th key={t}>{t}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.items.map((r) => (
                    <tr key={r.id}>
                      <td>#{r.id}</td>
                      <td>{timestamp(r.created_at)}</td>
                      <td>{r.camera_name}</td>
                      <td>{r.event_type}</td>
                      {alerts ? (
                        <>
                          <td>{r.message}</td>
                          <td>
                            <span
                              className={
                                "tag " +
                                (r.status === "pending" ? "amber" : "green")
                              }
                            >
                              {r.status}
                            </span>
                          </td>
                          <td>
                            {r.status === "pending" ? (
                              <button
                                className="action"
                                onClick={() => act(r.id)}
                              >
                                Mark reviewed
                              </button>
                            ) : (
                              "✓"
                            )}
                          </td>
                        </>
                      ) : (
                        <>
                          <td>{r.object_class}</td>
                          <td>{percent(r.confidence)}</td>
                          <td>{r.person_count}</td>
                          <td>
                            <button
                              className="text-rose-400"
                              aria-label={"Delete event " + r.id}
                              onClick={() => act(r.id)}
                            >
                              <Trash2 size={17} />
                            </button>
                          </td>
                        </>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {!data.items.length && (
              <div className="empty">No matching records</div>
            )}
            <div className="row flex-wrap">
              <p>
                {data.total} records · Page {data.page}
              </p>
              <div className="flex gap-2">
                {[-1, 1].map((delta) => (
                  <button
                    className="secondary"
                    key={delta}
                    disabled={
                      delta < 0
                        ? data.page <= 1
                        : data.page * data.size >= data.total
                    }
                    onClick={() =>
                      update({ ...filters, page: data.page + delta })
                    }
                  >
                    {delta < 0 ? "Previous" : "Next"}
                  </button>
                ))}
              </div>
            </div>
          </>
        )}
      </section>
    </>
  );
}
