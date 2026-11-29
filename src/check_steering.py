# Checks YOUR steer() from steering.py. No webcam needed.
# Run from the smash-karts folder:  .venv\Scripts\python src\check_steering.py
from steering import steer

cases = [
    # angle, previous, expected, why
    (0, "STRAIGHT", "STRAIGHT", "level wheel"),
    (30, "STRAIGHT", "RIGHT", "clearly tilted right (positive)"),
    (-30, "STRAIGHT", "LEFT", "clearly tilted left (negative)"),
    (15, "STRAIGHT", "STRAIGHT", "in between, was straight: stay straight"),
    (15, "RIGHT", "RIGHT", "in between, was turning right: keep turning"),
    (-15, "LEFT", "LEFT", "in between, was turning left: keep turning"),
    (5, "RIGHT", "STRAIGHT", "back near the middle: stop turning"),
    (-5, "LEFT", "STRAIGHT", "back near the middle: stop turning"),
    (-30, "RIGHT", "LEFT", "fast swing from right to left"),
    (-15, "RIGHT", "STRAIGHT", "in between but on the OTHER side: don't keep RIGHT"),
    (15, "LEFT", "STRAIGHT", "in between but on the OTHER side: don't keep LEFT"),
]

failed = 0
for angle, previous, expected, why in cases:
    got = steer(angle, previous)
    if got == expected:
        print(f"ok    steer({angle}, {previous!r}) -> {got!r}   {why}")
    else:
        failed += 1
        print(
            f"FAIL  steer({angle}, {previous!r}) -> {got!r}, expected {expected!r}   {why}"
        )

print("\nAll good!" if failed == 0 else f"\n{failed} check(s) failed")
