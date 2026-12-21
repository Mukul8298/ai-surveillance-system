"""Integration tests use a temporary SQLite database and never open a real webcam."""

import time, secrets
import pytest
import numpy as np
from app import create_app
from database import connect, preferences, initialize
from config import MODEL
from ai.motion import Motion
from ai.counter import count_people
from services.event_service import Recorder


@pytest.fixture
def app(tmp_path):
    instance = create_app(tmp_path / "test.db")
    instance.testing = True
    yield instance
    instance.extensions["monitor"].stop()


@pytest.fixture
def client(app):
    password = secrets.token_urlsafe(22)
    email = "student@example.org"
    result = app.test_cli_runner().invoke(
        args=["auth", "init-admin", "--email", email, "--password", password]
    )
    assert result.exit_code == 0, result.output
    client = app.test_client()
    assert client.get("/api/events").status_code == 401
    assert (
        client.post(
            "/api/auth/login", json=dict(email=email, password="wrong")
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/auth/login", json=dict(email=email, password=password)
        ).status_code
        == 200
    )
    return client


def test_initialize(app):
    path = app.config["DB"]
    initialize(path)
    with connect(path) as db:
        assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert db.execute("SELECT count(*) FROM cameras").fetchone()[0] == 1
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"


def test_session(client):
    assert client.get("/api/health").json == {"ok": True}
    assert client.get("/api/auth/me").json["email"] == "student@example.org"
    assert client.post("/api/auth/logout", json={}).status_code == 200
    assert client.get("/api/auth/me").status_code == 401


def test_access(client):
    assert (
        client.get("/api/events", headers={"Origin": "https://example.org"}).status_code
        == 403
    )
    assert client.post("/api/monitoring/start", data="bad").status_code == 415
    assert client.post("/api/monitoring/start", json={}).status_code == 400
    assert client.get("/api/monitoring/stream").status_code == 409
    assert client.get("/api/events?from=bad").status_code == 400
    assert client.get("/api/events?page=-1").status_code == 400


def test_sources_and_consent(client):
    cam = dict(name="Desk", source_type="webcam", source="0")
    assert client.post("/api/cameras", json=cam).status_code == 201
    assert client.post("/api/cameras", json=cam).status_code == 409
    assert client.put("/api/cameras/2", json={"name": "Lab"}).status_code == 200
    assert (
        client.post("/api/monitoring/start", json={"camera_id": 2}).status_code == 403
    )
    assert client.delete("/api/cameras/2", json={}).status_code == 200
    for path in ["../outside.mp4", "rtsp://example.org", "unknown.mp4"]:
        assert (
            client.post(
                "/api/cameras",
                json=dict(
                    name="Clip", source_type="video", source=path, authorized=True
                ),
            ).status_code
            == 400
        )
    assert client.delete("/api/cameras/1", json={}).status_code == 200
    video = dict(name="Demo", source_type="video", source="city.webm")
    assert client.post("/api/cameras", json=video).status_code == 400
    assert (
        client.post("/api/cameras", json=dict(**video, authorized=True)).status_code
        == 201
    )


def test_motion_and_count():
    motion = Motion()
    frame = np.zeros((180, 320, 3), dtype=np.uint8)
    assert not motion.changed(frame, 600)
    assert not motion.changed(frame, 600)
    frame[:80] = 255
    assert motion.changed(frame, 600)
    assert count_people([("person", 0.7), ("person", 0.9), ("chair", 0.8)]) == 2


def seed(app):
    path = app.config["DB"]
    with connect(path) as db:
        camera = dict(db.execute("SELECT * FROM cameras").fetchone())
        options = preferences(db)
    recorder = Recorder(path, camera)
    for second in [0, 1, 9, 10]:
        recorder.record(
            [("person", 0.7), ("person", 0.9), ("chair", 0.6)], 2, True, options, second
        )


def test_interval_alerts_and_stats(app, client):
    seed(app)
    stats = client.get("/api/dashboard/stats").json
    assert stats["events"] == stats["today"] == stats["pending"] == 6
    assert stats["people"] == 0
    item = client.get("/api/events?type=person").json["items"][0]
    assert item["person_count"] == 2 and item["confidence"] == 0.9
    assert client.patch("/api/alerts/1", json={"status": "reviewed"}).status_code == 200
    assert client.get("/api/alerts?status=reviewed").json["total"] == 1
    assert client.delete("/api/events/1", json={}).status_code == 200
    assert client.get("/api/alerts").json["total"] == 5
    assert client.delete("/api/cameras/1", json={}).status_code == 200
    assert client.get("/api/events").json["items"][0]["camera_id"] is None


def test_filters_analytics_csv(app, client):
    seed(app)
    assert (
        client.get("/api/events?camera_id=1&q=chair&type=object&size=1&page=2").json[
            "items"
        ][0]["id"]
        == 2
    )
    assert client.get("/api/events?to=2000-01-01").json["total"] == 0
    csv = client.get("/api/events/export?q=chair").text
    assert len(csv.splitlines()) == 3 and "person,person" not in csv
    for period in ["hourly", "daily", "weekly", "types", "objects"]:
        values = client.get("/api/analytics/" + period).json
        assert sum(row["value"] for row in values) == (4 if period == "objects" else 6)


def test_storage(app, client):
    assert client.put("/api/settings", json={"resolution": 0}).status_code == 400
    assert client.put("/api/settings", json={"store_events": False}).status_code == 200
    seed(app)
    assert client.get("/api/events").json["total"] == 0
    client.put("/api/settings", json={"store_events": True, "notifications": False})
    seed(app)
    assert client.get("/api/alerts").json["total"] == 0
    with connect(app.config["DB"]) as db:
        db.execute("UPDATE detection_events SET created_at='2000-01-01 12:00:00'")
    client.put("/api/settings", json={"retention_days": 1})
    assert client.get("/api/events").json["total"] == 0


def test_unavailable_release(app, client, monkeypatch):
    class Unavailable:
        released = False

        def isOpened(self):
            return False

        def release(self):
            self.released = True

    source = Unavailable()
    worker = app.extensions["monitor"]
    worker.model = object()
    monkeypatch.setattr("ai.camera.cv2.VideoCapture", lambda path: source)
    client.post("/api/monitoring/start", json={"camera_id": 1})
    worker.thread.join(5)
    assert source.released and "Cannot open" in worker.state["message"]


@pytest.mark.skipif(not MODEL.exists(), reason="Download weights first")
def test_real_video(app, client):
    worker = app.extensions["monitor"]
    assert (
        client.post("/api/monitoring/start", json={"camera_id": 1}).status_code == 202
    )
    assert (
        client.post("/api/monitoring/start", json={"camera_id": 1}).status_code == 409
    )
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline and worker.state["running"]:
        status = client.get("/api/monitoring/status").json
        if status["people"] > 0:
            break
        time.sleep(0.1)
    assert worker.state["people"] > 0, worker.state
    stream = client.get("/api/monitoring/stream", buffered=False)
    assert b"image/jpeg" in next(iter(stream.response))
    stream.close()
    assert client.get("/api/events?type=person").json["total"] >= 1
    assert client.post("/api/monitoring/stop", json={}).status_code == 200
    assert not worker.thread.is_alive() and worker.jpeg is None
    assert client.get("/api/cameras").json["items"][0]["status"] == "inactive"


@pytest.mark.skipif(not MODEL.exists(), reason="Download weights first")
def test_video_end(app, client):
    client.put("/api/settings", json={"resolution": 320, "sample_every": 15})
    client.post("/api/monitoring/start", json={"camera_id": 1})
    worker = app.extensions["monitor"]
    deadline = time.monotonic() + 150
    while worker.state["running"] and time.monotonic() < deadline:
        client.get("/api/monitoring/status")
        time.sleep(0.25)
    assert worker.state["message"] == "Video ended", worker.state
    assert worker.state["frames"] > 0 and worker.jpeg is None
    assert client.get("/api/dashboard/stats").json["active"] == 0


def test_missing_file(app, client, monkeypatch, tmp_path):
    monkeypatch.setattr("ai.camera.VIDEOS", tmp_path)
    client.post("/api/monitoring/start", json={"camera_id": 1})
    worker = app.extensions["monitor"]
    worker.thread.join(4)
    assert not worker.state["running"] and "missing" in worker.state["message"]
