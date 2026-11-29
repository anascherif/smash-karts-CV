import math

START_TURN = 15  # degrees: start turning beyond this (tuned on my arms)
STOP_TURN = 9  # degrees: stop turning below this (the gap stops flicker)


def wheel_angle(p1, p2):
    """Angle in degrees of the line p1 -> p2. Positive = tilted right."""
    return math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0]))


class Smoother:
    """Exponential moving average. Remembers the last smooth value."""

    def __init__(self, alpha):
        self.alpha = alpha  # 0..1: small = smoother but later
        self.value = None  # None = no value yet

    def update(self, new):
        if self.value is None:
            self.value = new  # first value: nothing to mix with
        else:
            self.value = self.alpha * new + (1 - self.alpha) * self.value
        return self.value

    def reset(self):
        self.value = None


def steer(angle, previous):
    """Return "LEFT", "STRAIGHT" or "RIGHT"."""
    if angle < -START_TURN:
        return "LEFT"
    elif angle > START_TURN:
        return "RIGHT"
    elif abs(angle) < STOP_TURN:
        return "STRAIGHT"
    else:
        if previous == "RIGHT" and angle < 0:
            return "STRAIGHT"
        elif previous == "LEFT" and angle > 0:
            return "STRAIGHT"
        else:
            return previous
