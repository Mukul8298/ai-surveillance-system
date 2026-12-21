"""Use the same date, text and camera filters for the table and CSV."""

import csv, io
from datetime import date
from flask import Blueprint, request, Response, abort
from routes.common import database, body, integer, require

bp = Blueprint("events", __name__)


def filters(alert=False):
    args = request.args
    clauses, params = [], []
    for key, op in [("from", ">="), ("to", "<")]:
        if args.get(key):
            try:
                day = date.fromisoformat(args[key]).isoformat()
            except ValueError:
                abort(400, "Use YYYY-MM-DD.")
            extra = ",'+1 day'" if key == "to" else ""
            clauses.append(f"e.created_at {op} datetime(?{extra},'utc')")
            params.append(day)
    if args.get("from") and args.get("to"):
        require(args["from"] <= args["to"], "Check date order.")
    if args.get("camera_id"):
        clauses.append("e.camera_id=?")
        params.append(integer(args["camera_id"]))
    if args.get("type"):
        require(args["type"] in ("motion", "object", "person"), "Unknown event type.")
        clauses.append("e.event_type=?")
        params.append(args["type"])
    if args.get("q"):
        clauses.append(
            "(e.camera_name LIKE ? OR e.object_class LIKE ? OR e.event_type LIKE ?)"
        )
        params.extend(["%" + args["q"] + "%"] * 3)
    if alert and args.get("status"):
        require(args["status"] in ("pending", "reviewed"), "Unknown review status.")
        clauses.append("a.status=?")
        params.append(args["status"])
    return (" WHERE " + " AND ".join(clauses) if clauses else ""), params


@bp.get("/events")
@bp.get("/alerts")
def listing():
    alert = request.path.endswith("alerts")
    where, params = filters(alert)
    page = integer(request.args.get("page", 1))
    size = min(100, integer(request.args.get("size", 10)))
    source = " FROM detection_events e"
    fields = "e.*"
    if alert:
        source += " JOIN alerts a ON a.event_id=e.id"
        fields = "a.*,e.camera_name,e.event_type,e.object_class"
    with database() as db:
        total = db.execute("SELECT COUNT(*)" + source + where, params).fetchone()[0]
        rows = db.execute(
            "SELECT "
            + fields
            + source
            + where
            + " ORDER BY e.id DESC LIMIT ? OFFSET ?",
            params + [size, (page - 1) * size],
        )
        return {
            "items": [dict(row) for row in rows],
            "total": total,
            "page": page,
            "size": size,
        }


@bp.patch("/alerts/<int:item>")
def review(item):
    require(body().get("status") == "reviewed", "Expected reviewed.")
    with database() as db:
        require(
            db.execute(
                "UPDATE alerts SET status='reviewed' WHERE id=?", (item,)
            ).rowcount,
            "Alert not found.",
            404,
        )
        return {"ok": True}


@bp.delete("/events/<int:item>")
def delete(item):
    with database() as db:
        require(
            db.execute("DELETE FROM detection_events WHERE id=?", (item,)).rowcount,
            "Event not found.",
            404,
        )
        return {"ok": True}


@bp.get("/events/export")
def export():
    where, params = filters()
    output = io.StringIO()
    writer = csv.writer(output)
    with database() as db:
        cursor = db.execute(
            "SELECT * FROM detection_events e" + where + " ORDER BY id DESC", params
        )
        writer.writerow([col[0] for col in cursor.description])
        for row in cursor:
            # Protect spreadsheets from formula-like labels.
            writer.writerow(
                [
                    (
                        "'" + v
                        if isinstance(v, str)
                        and v.lstrip().startswith(("=", "+", "-", "@"))
                        else v
                    )
                    for v in row
                ]
            )
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=events.csv"},
    )
