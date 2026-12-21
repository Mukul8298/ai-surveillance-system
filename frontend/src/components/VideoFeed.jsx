import { useState } from "react";
import { Maximize, VideoOff, LoaderCircle } from "lucide-react";
export default function VideoFeed({ status, camera }) {
  const [broken, setBroken] = useState(false);
  return (
    <div className="feed">
      {status.running && status.frames > 0 && !broken ? (
        <img
          alt="Processed camera frames"
          src="/api/monitoring/stream"
          onError={() => setBroken(true)}
        />
      ) : (
        <div className="empty">
          {broken ? (
            <button className="secondary" onClick={() => setBroken(false)}>
              Reconnect stream
            </button>
          ) : status.running ? (
            <LoaderCircle className="animate-spin" />
          ) : (
            <VideoOff />
          )}
          {!broken && status.message}
        </div>
      )}
      {camera && (
        <span className="source">
          {camera.source_type === "video" ? "SAMPLE VIDEO" : "WEBCAM"} ·{" "}
          {camera.name}
        </span>
      )}
      {status.running && status.frames > 0 && (
        <button
          className="expand"
          aria-label="Fullscreen"
          onClick={(e) =>
            document.fullscreenElement
              ? document.exitFullscreen()
              : e.currentTarget.parentElement.requestFullscreen()
          }
        >
          <Maximize size={18} />
        </button>
      )}
    </div>
  );
}
