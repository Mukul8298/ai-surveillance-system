"""Measure changed regions at a fixed width so sensitivity stays predictable."""

import cv2


class Motion:
    def __init__(self):
        self.previous = None

    def changed(self, frame, min_area):
        """Return True if a connected region exceeds min_area in square pixels."""
        gray = cv2.cvtColor(cv2.resize(frame, (320, 180)), cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (11, 11), 0)
        old, self.previous = self.previous, gray
        if old is None:
            return False
        diff = cv2.absdiff(gray, old)
        mask = cv2.threshold(diff, 22, 255, cv2.THRESH_BINARY)[1]
        contours, _ = cv2.findContours(
            cv2.dilate(mask, None, iterations=2),
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE,
        )
        return any(cv2.contourArea(c) >= min_area for c in contours)
