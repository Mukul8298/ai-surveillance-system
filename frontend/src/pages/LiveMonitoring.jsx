import { useState } from "react";
import { Play, Square } from "lucide-react";
import { Link } from "react-router-dom";
import { api } from "../services/api";
import VideoFeed from "../components/VideoFeed";
import Preferences from "../components/Preferences";
export default function LiveMonitoring({
  status,
  current,
  cameras,
  refresh,
  settings,
}) {
  const [choice, choose] = useState(""),
    [error, fail] = useState(""),
    [busy, set] = useState(false);
  const camera =
    current ||
    cameras.items.find((item) => item.id === Number(choice)) ||
    cameras.items[0];
  async function toggle() {
    const stopping = status.running;
    const webcam = camera?.source_type === "webcam";
    if (
      !stopping &&
      webcam &&
      !confirm(
        "Allow Watchline to open this local webcam now? Continue only with consent from everyone visible.",
      )
    )
      return;
    set(true);
    fail("");
    try {
      await api("/monitoring/" + (stopping ? "stop" : "start"), "POST", {
        camera_id: camera?.id,
        consent: webcam,
      });
      refresh();
    } catch (e) {
      fail(e.message);
    } finally {
      set(false);
    }
  }
  return (
    <>
      <h1>Live monitoring</h1>
      <div className="split">
        <div className="stack">
          <section className="panel stack">
            {camera ? (
              <div className="row flex-wrap">
                <select
                  aria-label="Video source"
                  className="flex-1"
                  disabled={status.running}
                  value={camera.id}
                  onChange={(e) => choose(e.target.value)}
                >
                  {cameras.items.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name} · {c.source_type}
                    </option>
                  ))}
                </select>
                <button
                  className={status.running ? "danger" : "primary"}
                  disabled={busy}
                  onClick={toggle}
                >
                  {status.running ? (
                    <>
                      <Square size={15} />
                      Stop monitoring
                    </>
                  ) : (
                    <>
                      <Play size={16} />
                      Start monitoring
                    </>
                  )}
                </button>
              </div>
            ) : (
              <Link className="action" to="/cameras">
                Add a source first
              </Link>
            )}
            {error && <p role="alert">{error}</p>}
            <VideoFeed key={status.camera_id} status={status} camera={camera} />
            <div className="row flex-wrap">
              <span>
                Visible people <b>{status.people}</b>
              </span>
              <span>
                Motion <b>{status.motion ? "Yes" : "—"}</b>
              </span>
              <span>
                Frames processed <b>{status.frames}</b>
              </span>
            </div>
          </section>
          <p>
            Counts estimate the current frame. The same person may appear in
            many events. Use only authorized footage.
          </p>
        </div>
        <Preferences settings={settings} />
      </div>
    </>
  );
}
