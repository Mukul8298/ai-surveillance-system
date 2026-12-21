"""One capture thread shares its latest JPEG with authenticated viewers."""

import logging
from threading import Thread, Event, RLock
from time import monotonic, sleep
import cv2
from config import VIDEOS
from database import connect
from ai.detector import Detector
from ai.motion import Motion
from ai.counter import count_people
from services.event_service import Recorder


def videos():
    """Allow ordinary local files from the demo folder only."""
    return sorted(
        p.name
        for p in VIDEOS.iterdir()
        if p.suffix.lower() in {".mp4", ".mov", ".avi", ".m4v", ".webm"}
        and p.is_file()
        and not p.is_symlink()
    )


class Monitor:
    def __init__(self, path):
        self.path = path
        self.lock = RLock()
        self.thread = self.model = self.jpeg = None
        self.cancel = Event()
        self.options = {}
        self.state = dict(
            running=False,
            camera_id=None,
            people=0,
            motion=False,
            frames=0,
            message="Ready",
        )

    def start(self, camera, options):
        """Called with lock held. Reject simultaneous opens in the route."""
        self.cancel = Event()
        self.options = options
        self.heartbeat = monotonic()
        self.state.update(
            running=True,
            camera_id=camera["id"],
            people=0,
            motion=False,
            frames=0,
            message="Loading model",
        )
        self.thread = Thread(target=self.run, args=(camera, self.cancel), daemon=True)
        self.thread.start()

    def stop(self):
        with self.lock:
            self.cancel.set()
            thread = self.thread
        if thread:
            thread.join(timeout=5)
        return not thread or not thread.is_alive()

    def run(self, camera, cancel):
        cap = None
        message = "Stopped"
        try:
            webcam = camera["source_type"] == "webcam"
            if not webcam and camera["source"] not in videos():
                raise RuntimeError("Video missing. Check sample_data/videos.")
            if self.model is None:
                self.model = Detector()
            if cancel.is_set() or monotonic() - self.heartbeat > 30:
                return
            cap = cv2.VideoCapture(
                int(camera["source"]) if webcam else str(VIDEOS / camera["source"])
            )
            if not cap.isOpened():
                raise RuntimeError(
                    "Cannot open source. Check permissions, file format or device availability."
                )
            if webcam:
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            fps = cap.get(cv2.CAP_PROP_FPS)
            period = 1 / (fps if 1 <= fps <= 60 else 25)
            motion = Motion()
            recorder = Recorder(self.path, camera)
            index = 0
            while not cancel.is_set():
                started = monotonic()
                if started - self.heartbeat > 30:
                    message = "Stopped after dashboard disconnected"
                    break
                ok, frame = cap.read()
                if not ok:
                    if webcam:
                        raise RuntimeError("Webcam disconnected or permission denied.")
                    if not index:
                        raise RuntimeError("Could not decode video.")
                    message = "Video ended"
                    break
                options = self.options
                if index % options["sample_every"] == 0:
                    height, width = frame.shape[:2]
                    scale = min(1, 960 / max(height, width))
                    frame = cv2.resize(frame, (int(width * scale), int(height * scale)))
                    moving = motion.changed(frame, options["motion_area"])
                    boxes = self.model.draw(frame, options)
                    people = count_people(boxes)
                    ok, jpeg = cv2.imencode(
                        ".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 84]
                    )
                    if not ok:
                        raise RuntimeError("Could not encode frame.")
                    with self.lock:
                        if cancel.is_set():
                            break
                        if index == 0:
                            with connect(self.path) as db:
                                db.execute(
                                    "UPDATE cameras SET status='active' WHERE id=?",
                                    (camera["id"],),
                                )
                        recorder.record(
                            boxes, people, moving, self.options, monotonic()
                        )
                        self.jpeg = jpeg.tobytes()
                        self.state.update(
                            people=people,
                            motion=moving,
                            frames=self.state["frames"] + 1,
                            message="Monitoring",
                        )
                index += 1
                cancel.wait(max(0, period - (monotonic() - started)))
        except RuntimeError as exc:
            message = str(exc)[:180]
            logging.exception("Capture error")
        except Exception:
            logging.exception("Video worker failed")
            message = (
                "Processing failed. Check the Flask terminal and model installation."
            )
        finally:
            if cap is not None:
                cap.release()
            with self.lock:
                self.jpeg = None
                self.state.update(
                    running=False,
                    camera_id=None,
                    people=0,
                    motion=False,
                    message=message,
                )
                with connect(self.path) as db:
                    db.execute(
                        "UPDATE cameras SET status='inactive' WHERE id=?",
                        (camera["id"],),
                    )

    def stream(self, session_stop):
        """Wait for new frames without queueing old images or reopening the source."""
        last = None
        while (
            not session_stop.is_set()
            and session_stop is self.cancel
            and self.state["running"]
        ):
            data = self.jpeg
            if data and data is not last:
                last = data
                yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + data + b"\r\n"
            sleep(0.05)
