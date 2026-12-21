"""Local calendar buckets with explicit zeroes for periods without events."""

from datetime import date, timedelta
from flask import Blueprint, abort
from routes.common import database, monitor

bp = Blueprint("analytics", __name__)


@bp.get("/dashboard/stats")
def stats():
    with database() as db:
        row = db.execute(
            """SELECT (SELECT count(*) FROM cameras) cameras,
        (SELECT count(*) FROM cameras WHERE status='active') active,
        count(*) events, count(CASE WHEN date(created_at,'localtime')=date('now','localtime') THEN 1 END) today,
        (SELECT count(*) FROM alerts WHERE status='pending') pending FROM detection_events"""
        ).fetchone()
        return {**dict(row), "people": monitor().state["people"]}


@bp.get("/analytics/<period>")
def series(period):
    today = date.today()
    if period in ("objects", "types"):
        field = "object_class" if period == "objects" else "event_type"
        condition = "WHERE event_type!='motion'" if period == "objects" else ""
        with database() as db:
            data = db.execute(
                f"SELECT {field} label,count(*) value FROM detection_events {condition} GROUP BY 1 ORDER BY 2 DESC"
            )
            return [dict(row) for row in data]
    if period == "hourly":
        start = today
        labels = [f"{hour:02}:00" for hour in range(24)]
        expression = "strftime('%H:00',created_at,'localtime')"
    elif period in ("daily", "weekly"):
        weekly = period == "weekly"
        step = 7 if weekly else 1
        start = today - timedelta(days=today.weekday() + 49 if weekly else 6)
        labels = [
            str(start + timedelta(days=i * step)) for i in range(8 if weekly else 7)
        ]
        expression = (
            "date(created_at,'localtime','-6 days','weekday 1')"
            if weekly
            else "date(created_at,'localtime')"
        )
    else:
        abort(404, "Unknown chart.")
    with database() as db:
        counts = dict(
            db.execute(
                f"SELECT {expression},count(*) FROM detection_events WHERE created_at>=datetime(?,'utc') GROUP BY 1",
                (str(start),),
            )
        )
    return [{"label": label, "value": counts.get(label, 0)} for label in labels]
