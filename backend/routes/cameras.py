"""Manage labels and approved local inputs without scanning devices."""

from flask import Blueprint
from ai.camera import videos
from routes.common import body, database, monitor, require

bp = Blueprint("cameras", __name__)


def name(data):
    value = data.get("name")
    require(
        isinstance(value, str) and 0 < len(value.strip()) <= 60 and value.isprintable(),
        "Enter a label up to 60 characters.",
    )
    return value.strip()


@bp.get("/cameras")
def cameras():
    with database() as db:
        return {
            "items": [
                dict(row) for row in db.execute("SELECT * FROM cameras ORDER BY id")
            ],
            "videos": videos(),
        }


@bp.post("/cameras")
def add():
    data = body()
    kind, source = data.get("source_type"), data.get("source")
    require(
        (kind == "video" and source in videos() and data.get("authorized") is True)
        or (kind == "webcam" and source in list("0123456789")),
        "Choose an authorized file or local device index 0–9.",
    )
    with database() as db:
        row = db.execute(
            "INSERT INTO cameras(name,source_type,source) VALUES (?,?,?)",
            (name(data), kind, source),
        )
        return {"id": row.lastrowid}, 201


def change(camera_id, label=None):
    worker = monitor()
    with worker.lock, database() as db:
        require(worker.state["camera_id"] != camera_id, "Stop this camera first.", 409)
        if label:
            row = db.execute("UPDATE cameras SET name=? WHERE id=?", (label, camera_id))
        else:
            row = db.execute("DELETE FROM cameras WHERE id=?", (camera_id,))
        require(row.rowcount, "Source not found.", 404)
        return {"ok": True}


@bp.put("/cameras/<int:camera_id>")
def rename(camera_id):
    return change(camera_id, name(body()))


@bp.delete("/cameras/<int:camera_id>")
def remove(camera_id):
    return change(camera_id)
