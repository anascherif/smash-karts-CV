# Checks YOUR classify() from gestures.py. No webcam needed.
# Run from the smash-karts folder:  .venv\Scripts\python src\check_gestures.py
from gestures import classify

cases = [
    # ratio, previous, expected, why
    (0.85, "?", "FIST", "clearly a fist"),
    (1.80, "?", "PALM", "clearly a palm"),
    (0.85, "PALM", "FIST", "a palm that closes becomes a fist"),
    (1.80, "FIST", "PALM", "a fist that opens becomes a palm"),
    (1.25, "FIST", "FIST", "in between: stay a fist"),
    (1.25, "PALM", "PALM", "in between: stay a palm"),
    (1.25, "?", "?", "in between and no history: still unknown"),
]

failed = 0
for ratio, previous, expected, why in cases:
    got = classify(ratio, previous)
    if got == expected:
        print(f"ok    classify({ratio}, {previous!r}) -> {got!r}   {why}")
    else:
        failed += 1
        print(
            f"FAIL  classify({ratio}, {previous!r}) -> {got!r}, expected {expected!r}   {why}"
        )

print("\nAll good!" if failed == 0 else f"\n{failed} check(s) failed")
