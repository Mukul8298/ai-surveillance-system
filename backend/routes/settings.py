"""Persist validated settings and replace the worker snapshot in one step."""

import json
from flask import Blueprint, request
from database import preferences, prune
from routes.common import database, monitor, body, require

bp = Blueprint("settings", __name__)
limits = {
    "interval": (1, 3600),
    "sample_every": (1, 30),
    "retention_days": (1, 365),
    "motion_area": (50, 20000),
}


@bp.route("/settings", methods=["GET", "PUT"])
def settings():
    worker = monitor()
    with worker.lock:
        with database() as db:
            values = preferences(db)
            if request.method == "GET":
                return values
            changes = body()
            require(
                changes and changes.keys() <= values.keys(),
                "Unknown or missing preference.",
            )
            for key, value in changes.items():
                if key in limits:
                    low, high = limits[key]
                    valid = type(value) == int and low <= value <= high
                elif key == "confidence":
                    valid = type(value) in (float, int) and 0.1 <= value <= 0.95
                elif key == "resolution":
                    valid = type(value) == int and value in (320, 416, 512, 640)
                else:
                    valid = type(value) == bool
                require(valid, f"Invalid {key}.")
                db.execute(
                    "UPDATE settings SET setting_value=?,updated_at=CURRENT_TIMESTAMP WHERE setting_key=?",
                    (json.dumps(value), key),
                )
            prune(db)
            values = preferences(db)
        worker.options = values
        return values
