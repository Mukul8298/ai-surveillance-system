"""Fetch the release used for testing. Never load arbitrary .pt files."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

path = Path(__file__).resolve().parents[1] / "backend/models/yolov8n.pt"
path.parent.mkdir(exist_ok=True)
with urlopen(
    "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt",
    timeout=120,
) as response:
    data = response.read()
if (
    hashlib.sha256(data).hexdigest()
    != "f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36"
):
    raise SystemExit("Unexpected download. Check the release before continuing.")
path.write_bytes(data)
print(path)
