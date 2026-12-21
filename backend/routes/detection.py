"""Start asynchronously. Status polling also acts as a viewer heartbeat."""

from time import monotonic
from flask import Blueprint, Response
from routes.common import database, monitor, body, integer, require
from database import preferences

bp = Blueprint("monitoring", __name__)


@bp.post("/monitoring/start")
def start():
    data = body()
    worker = monitor()
    with worker.lock, database() as db:
        require(not worker.state["running"], "Stop the current source first.", 409)
        camera = db.execute(
            "SELECT * FROM cameras WHERE id=?", (integer(data.get("camera_id")),)
        ).fetchone()
        require(camera, "Unknown source.", 404)
        require(
            camera["source_type"] != "webcam" or data.get("consent") is True,
            "Webcam permission required.",
            403,
        )
        worker.start(dict(camera), preferences(db))
        return worker.state.copy(), 202


@bp.post("/monitoring/stop")
def stop():
    require(monitor().stop(), "Waiting for video device. Check status again.", 503)
    return {"ok": True}


@bp.get("/monitoring/status")
def status():
    worker = monitor()
    worker.heartbeat = monotonic()
    return worker.state.copy()


@bp.get("/monitoring/stream")
def stream():
    worker = monitor()
    require(worker.state["running"], "No active source.", 409)
    return Response(
        worker.stream(worker.cancel),
        content_type="multipart/x-mixed-replace; boundary=frame",
    )
