import math

WRIST = 0
# (tip, knuckle) for index, middle, ring, pinky. No thumb: it folds sideways.
FINGERS = ((8, 5), (12, 9), (16, 13), (20, 17))
FIST_BELOW = 1.15  # my fists measured about 0.78
PALM_ABOVE = 1.40  # my open palms measured about 1.70
# Between the two thresholds we keep the previous answer (hysteresis).


def distance(a, b):
    """Straight-line 3D distance between two landmarks."""
    return math.dist((a.x, a.y, a.z), (b.x, b.y, b.z))


def curl_ratio(world):
    """Small = fist, large = open palm. world = the 21 world points of one hand."""
    ratios = []
    for tip, knuckle in FINGERS:
        ratios.append(
            distance(world[tip], world[WRIST]) / distance(world[knuckle], world[WRIST])
        )
    return sum(ratios) / len(ratios)


def classify(ratio, previous):
    """Classify the hand as a fist or an open palm based on the curl ratio."""
    if ratio < FIST_BELOW:
        return "FIST"
    elif ratio > PALM_ABOVE:
        return "PALM"
    else:
        return previous
