"""The worker creates one model on demand and reuses it across sessions."""

import cv2
from config import MODEL


class Detector:
    def __init__(self):
        if not MODEL.is_file():
            raise RuntimeError(
                "Model missing. Run python scripts/download_model.py first."
            )
        import torch
        from ultralytics import YOLO, settings

        settings.update({"sync": False})
        torch.set_num_threads(2)
        self.model = YOLO(str(MODEL))

    def draw(self, frame, options):
        """Annotate a BGR frame in place and return (class, score) pairs."""
        result = self.model.predict(
            frame,
            device="cpu",
            imgsz=options["resolution"],
            conf=options["confidence"],
            verbose=False,
            classes=[0, 24, 39, 56, 63],
        )[0]
        detections = []
        for box in result.boxes:
            label = result.names[int(box.cls.item())]
            score = float(box.conf.item())
            detections.append((label, score))
            x, y, right, bottom = map(int, box.xyxy[0].tolist())
            color = (179, 226, 39)
            cv2.rectangle(frame, (x, y), (right, bottom), color, 2)
            tag = f"{label}  {score:.0%}"
            width = cv2.getTextSize(tag, cv2.FONT_HERSHEY_SIMPLEX, 0.52, 1)[0][0] + 12
            left = min(x, frame.shape[1] - width)
            base = max(24, y)
            cv2.rectangle(frame, (left, base - 24), (left + width, base), color, -1)
            cv2.putText(
                frame,
                tag,
                (left + 6, base - 7),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.52,
                (21, 26, 10),
                1,
                cv2.LINE_AA,
            )
        return detections
