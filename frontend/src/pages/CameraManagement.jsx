import { useState } from "react";
import { api } from "../services/api";
import { Pencil, Trash2, Plus } from "lucide-react";
export default function CameraManagement({ cameras, current, refresh }) {
  const [kind, set] = useState("video"),
    [message, show] = useState("");
  async function send(path, method, data) {
    try {
      await api("/cameras" + path, method, data);
      show("Sources updated");
      refresh();
      return true;
    } catch (err) {
      show(err.message);
    }
  }
  async function submit(e) {
    e.preventDefault();
    const form = e.currentTarget;
    const values = Object.fromEntries(new FormData(form));
    if (
      await send("", "POST", {
        ...values,
        source_type: kind,
        authorized: values.authorized === "on",
      })
    ) {
      form.reset();
      set("video");
    }
  }
  const available = cameras.videos.filter(
    (file) => !cameras.items.some((c) => c.source === file),
  );
  return (
    <>
      <h1>Cameras</h1>
      {message && <p role="status">{message}</p>}
      <div className="split">
        <section className="panel">
          <h2>Configured sources</h2>
          {!cameras.items.length && (
            <div className="empty">No sources registered</div>
          )}
          {cameras.items.map((c) => (
            <div key={c.id} className="row line flex-wrap">
              <div>
                <strong>{c.name}</strong>
                <p>
                  {c.source_type} · {c.source} · {c.status}
                </p>
              </div>
              <div className="flex gap-4">
                <button
                  disabled={current?.id === c.id}
                  aria-label={"Rename " + c.name}
                  onClick={() => {
                    const name = prompt("Camera label", c.name);
                    if (name) send("/" + c.id, "PUT", { name });
                  }}
                >
                  <Pencil size={17} />
                </button>
                <button
                  disabled={current?.id === c.id}
                  className="text-rose-400"
                  aria-label={"Remove " + c.name}
                  onClick={() =>
                    confirm("Remove this source? Its events will remain.") &&
                    send("/" + c.id, "DELETE")
                  }
                >
                  <Trash2 size={17} />
                </button>
              </div>
            </div>
          ))}
        </section>
        <form className="panel stack" onSubmit={submit}>
          <h2>Add a source</h2>
          <label>
            Camera label
            <input required maxLength={60} name="name" />
          </label>
          <label>
            Source type
            <select value={kind} onChange={(e) => set(e.target.value)}>
              <option value="video">Authorized video</option>
              <option value="webcam">Local webcam</option>
            </select>
          </label>
          {kind === "webcam" ? (
            <label>
              Device index
              <input
                name="source"
                type="number"
                min="0"
                max="9"
                defaultValue="0"
                required
              />
            </label>
          ) : (
            <>
              <label>
                Video file
                <select required name="source">
                  <option value="">Select file</option>
                  {available.map((v) => (
                    <option key={v}>{v}</option>
                  ))}
                </select>
              </label>
              <p>
                Place an authorized MP4, WebM, AVI, MOV or M4V file in
                sample_data/videos. Registered files are excluded.
              </p>
              <label className="check">
                <input name="authorized" type="checkbox" required />I have
                permission to use this video.
              </label>
            </>
          )}
          <button className="primary">
            <Plus size={17} />
            Add source
          </button>
        </form>
      </div>
    </>
  );
}
