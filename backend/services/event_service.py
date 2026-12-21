"""Reduce repeated frames to one event per camera and class per interval."""

from database import connect, prune
from services.alert_service import notify


class Recorder:
    def __init__(self, path, camera):
        self.path = path
        self.camera = camera
        self.last = {}

    def record(self, boxes, people, moving, options, now):
        """Use monotonic seconds for cooldowns and SQLite UTC for timestamps."""
        if not options["store_events"]:
            return
        best = {}
        for label, score in boxes:
            best[label] = max(score, best.get(label, 0))
        if moving:
            best["motion"] = None
        ready = [
            key
            for key in best
            if now - self.last.get(key, float("-inf")) >= options["interval"]
        ]
        if not ready:
            return
        with connect(self.path) as db:
            prune(db)
            for label in ready:
                kind = label if label in ("person", "motion") else "object"
                event = db.execute(
                    """INSERT INTO detection_events
                   (camera_id,camera_name,event_type,object_class,confidence,person_count)
                   VALUES (?,?,?,?,?,?)""",
                    (
                        self.camera["id"],
                        self.camera["name"],
                        kind,
                        label,
                        best[label],
                        people,
                    ),
                )
                if options["notifications"]:
                    notify(db, event.lastrowid, label)
                self.last[label] = now
