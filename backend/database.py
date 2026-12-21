"""Short transactions for Flask requests and the independent video thread."""

import sqlite3
import json
from contextlib import contextmanager
from config import BASE, DEFAULTS


@contextmanager
def connect(path):
    """Yield a fresh connection, commit on success and always release it."""
    db = sqlite3.connect(path, timeout=5)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    try:
        with db:
            yield db
    finally:
        db.close()


def initialize(path):
    path.parent.mkdir(exist_ok=True, parents=True)
    with connect(path) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.executescript((BASE / "schema.sql").read_text())
        # Seed once. Removing the demonstration source must survive a restart.
        if not db.execute("SELECT 1 FROM settings").fetchone():
            db.execute(
                "INSERT OR IGNORE INTO cameras(name,source_type,source) VALUES ('Demo · City walk','video','city.webm')"
            )
        db.executemany(
            "INSERT OR IGNORE INTO settings(setting_key,setting_value) VALUES (?,?)",
            [(k, json.dumps(v)) for k, v in DEFAULTS.items()],
        )
        db.execute("UPDATE cameras SET status='inactive'")
        prune(db)


def preferences(db):
    return {
        k: json.loads(v)
        for k, v in db.execute("SELECT setting_key,setting_value FROM settings")
    }


def prune(db):
    days = preferences(db)["retention_days"]
    db.execute(
        "DELETE FROM detection_events WHERE created_at < datetime('now',?)",
        (f"-{days} days",),
    )
