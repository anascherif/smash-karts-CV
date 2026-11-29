# Checks YOUR Keyboard.update from keys.py. It NEVER presses real keys:
# it gives the Keyboard fake press/release functions that only write down what was called.
# Run from the smash-karts folder:  .venv\Scripts\python src\check_keys.py
from keys import Keyboard

cases = [
    # wanted sets on each frame, what the LAST frame must do, why
    ([{"w"}], {"press": {"w"}, "release": set()}, "fists: press W"),
    (
        [{"w"}, {"w"}],
        {"press": set(), "release": set()},
        "still fists: do NOTHING (W is already down)",
    ),
    ([{"w"}, set()], {"press": set(), "release": {"w"}}, "hands gone: release W"),
    (
        [{"w", "a"}, {"w", "d"}],
        {"press": {"d"}, "release": {"a"}},
        "left to right: release A, press D, leave W alone",
    ),
    (
        [{"w"}, {"w", "space"}],
        {"press": {"space"}, "release": set()},
        "shoot while driving: press Space only",
    ),
    (
        [{"w", "space"}, {"w"}],
        {"press": set(), "release": {"space"}},
        "shot over: release Space only",
    ),
    (
        [{"w"}, {"s"}],
        {"press": {"s"}, "release": {"w"}},
        "forward to reverse: release W, press S",
    ),
]

failed = 0
for frames, expected, why in cases:
    calls = []
    keyboard = Keyboard(
        press=lambda k: calls.append(("press", k)),
        release=lambda k: calls.append(("release", k)),
    )
    for wanted in frames[:-1]:
        keyboard.update(set(wanted))
    calls.clear()  # only look at the last frame
    keyboard.update(set(frames[-1]))

    got = {
        "press": {k for a, k in calls if a == "press"},
        "release": {k for a, k in calls if a == "release"},
    }
    kinds = [a for a, k in calls]
    problems = []
    if got != expected:
        problems.append(f"expected {expected}\n      got      {got}")
    if len(calls) != len(got["press"]) + len(got["release"]):
        problems.append(f"the same key was pressed or released twice: {calls}")
    if "press" in kinds and "release" in kinds[kinds.index("press") :]:
        problems.append(f"release BEFORE you press: {calls}")
    if keyboard.down != set(frames[-1]):
        problems.append(f"self.down should be {set(frames[-1])}, it is {keyboard.down}")

    if problems:
        failed += 1
        print(f"FAIL  {why}\n      " + "\n      ".join(problems))
    else:
        print(f"ok    {why}")

print("\nAll good!" if failed == 0 else f"\n{failed} check(s) failed")
