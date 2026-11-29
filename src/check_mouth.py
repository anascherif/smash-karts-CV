# Checks YOUR ShotDetector from mouth.py. No webcam needed.
# Run from the smash-karts folder:  .venv\Scripts\python src\check_mouth.py
from mouth import ShotDetector, OPEN_ABOVE, CLOSE_BELOW

CLOSED = CLOSE_BELOW / 2  # clearly closed, whatever your thresholds are
OPEN = OPEN_ABOVE + 0.20  # clearly open, whatever your thresholds are
BETWEEN = (OPEN_ABOVE + CLOSE_BELOW) / 2  # in the "keep" zone

cases = [
    # mouth ratio on each frame, expected answer on each frame, why
    ([CLOSED, CLOSED], [False, False], "closed mouth never shoots"),
    ([CLOSED, OPEN], [False, True], "opening the mouth shoots once"),
    ([OPEN, OPEN, OPEN], [True, False, False], "keeping it open does NOT shoot again"),
    ([OPEN, CLOSED, OPEN], [True, False, True], "close then open again: a second shot"),
    (
        [CLOSED, BETWEEN, BETWEEN],
        [False, False, False],
        "half open is not enough to shoot",
    ),
    (
        [OPEN, BETWEEN, OPEN],
        [True, False, False],
        "half closing is not enough to re-arm",
    ),
    (
        [OPEN, CLOSED, BETWEEN, OPEN],
        [True, False, False, True],
        "fully closed, then open: shoots",
    ),
]

failed = 0
for ratios, expected, why in cases:
    detector = ShotDetector()  # a fresh detector for each case
    got = [detector.update(r) for r in ratios]
    if got == expected:
        print(f"ok    {why}")
    else:
        failed += 1
        print(
            f"FAIL  {why}\n      ratios   {[round(r, 2) for r in ratios]}\n      expected {expected}\n      got      {got}"
        )

print("\nAll good!" if failed == 0 else f"\n{failed} check(s) failed")
