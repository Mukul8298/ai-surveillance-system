"""Paths are relative to this module, so startup works from any directory."""

from pathlib import Path
from dotenv import load_dotenv
import os

BASE = Path(__file__).resolve().parent
load_dotenv(BASE.parent / ".env")
VIDEOS = BASE.parent / "sample_data/videos"
MODEL = BASE / "models/yolov8n.pt"
DB = Path(os.getenv("SURVEILLANCE_DB", BASE / "instance/surveillance.db")).resolve()
ORIGINS = ["http://127.0.0.1:5173", "http://localhost:5173", "http://127.0.0.1:5050"]
DEFAULTS = dict(
    confidence=0.4,
    resolution=416,
    sample_every=3,
    interval=10,
    motion_area=600,
    notifications=True,
    retention_days=30,
    store_events=True,
)
os.environ.setdefault("YOLO_CONFIG_DIR", str(BASE / "instance"))
os.environ.setdefault("MPLCONFIGDIR", str(BASE / "instance/mpl"))
os.environ["YOLO_OFFLINE"] = "true"
