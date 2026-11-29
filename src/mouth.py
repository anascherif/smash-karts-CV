import math

UPPER_LIP, LOWER_LIP = 13, 14  # inner lip centres
LEFT_CORNER, RIGHT_CORNER = 78, 308  # inner mouth corners
OPEN_ABOVE = 0.60  # tuned on my mouth (a big smile measured up to 0.27)
CLOSE_BELOW = 0.20  # closed lips measure about 0.00


def mouth_ratio(face, width, height):
    """Mouth opening divided by mouth width, measured in pixels."""

    def px(i):
        return (face[i].x * width, face[i].y * height)

    gap = math.dist(px(UPPER_LIP), px(LOWER_LIP))
    mouth_width = math.dist(px(LEFT_CORNER), px(RIGHT_CORNER))
    return gap / mouth_width if mouth_width > 0 else 0.0


class ShotDetector:
    """Says True on the ONE frame where the mouth becomes open."""

    def __init__(self):
        self.is_open = False

    def update(self, ratio):
        """Return True only when the mouth was closed and is now open."""
        if ratio > OPEN_ABOVE and not self.is_open:
            self.is_open = True
            return True
        elif ratio < CLOSE_BELOW:
            self.is_open = False
        return False
