# Checks YOUR pwm_direction from pwm.py. No webcam, no keys.
# Run from the smash-karts folder:  .venv\Scripts\python src\check_pwm.py
from pwm import pwm_direction, duty_for, DEAD_ZONE, FULL_TURN, CYCLE

failed = 0


def report(ok, why, detail=""):
    global failed
    if ok:
        print(f"ok    {why}")
    else:
        failed += 1
        print(f"FAIL  {why}\n      {detail}")


angles = [
    0,
    DEAD_ZONE / 2,
    -DEAD_ZONE / 2,
    (DEAD_ZONE + FULL_TURN) / 2,
    -(DEAD_ZONE + FULL_TURN) / 2,
    DEAD_ZONE + (FULL_TURN - DEAD_ZONE) / 4,
    -(DEAD_ZONE + (FULL_TURN - DEAD_ZONE) / 4),
    FULL_TURN,
    -FULL_TURN,
    60,
    -60,
]
steps = 2000  # 2000 moments spread over 20 cycles
for angle in angles:
    side = "RIGHT" if angle > 0 else "LEFT"
    got = [pwm_direction(angle, 1000 + 20 * CYCLE * k / steps) for k in range(steps)]
    wrong = sorted({d for d in got if d not in ("STRAIGHT", side)})
    turning = sum(d == side for d in got) / steps
    want = duty_for(angle)
    report(
        not wrong and abs(turning - want) < 0.02,
        f"angle {angle:6.1f}: turns {want:.0%} of the time",
        f"turned {turning:.0%} of the time, should be {want:.0%}"
        + (f"; wrong answers: {wrong}" if wrong else ""),
    )

# One cycle at 50%: the key must be held in ONE block, not flicker inside the cycle.
mid = (DEAD_ZONE + FULL_TURN) / 2
one = [pwm_direction(mid, 1000 + CYCLE * k / 100) for k in range(100)]
changes = sum(a != b for a, b in zip(one, one[1:]))
report(
    changes <= 2,
    "one press and one release per cycle",
    f"the answer changed {changes} times in one cycle",
)

print("\nAll good!" if failed == 0 else f"\n{failed} check(s) failed")
