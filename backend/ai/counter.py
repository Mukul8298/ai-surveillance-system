"""An estimate for one frame. No identity or cross-frame tracking."""


def count_people(boxes):
    return sum(label == "person" for label, score in boxes)
