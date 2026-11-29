# Lesson 4: The wheel

**Goal:** turn the angle into LEFT / STRAIGHT / RIGHT that doesn't shake.
You type the parts; **part 2 is yours to write**.

## 1. Theory (3 ideas)

**Idea 1: the sign.** You measured it: positive = right, negative = left,
because y grows downward. `p1` must always be the left hand on screen.

> Don't turn past vertical. The leftmost hand is always `p1`, so at 90° the
> hands swap roles and the angle jumps from +90 to -90.

**Idea 2: smoothing (EMA, exponential moving average).** Every landmark
shakes a little on every frame, so the angle shakes too. Mix the new value
with the old one:

```
smooth = alpha * new + (1 - alpha) * old
```

What happens when the real angle jumps from 0 to 30:

| Frame | alpha = 0.5 | alpha = 0.1 |
|---|---|---|
| 1 | 15.0 | 3.0 |
| 2 | 22.5 | 5.7 |
| 3 | 26.3 | 8.1 |
| 4 | 28.1 | 10.3 |

Small alpha = very smooth but **late**. Big alpha = fast but shaky. That
trade-off has no perfect answer. For steering we need speed, so 0.5. For
the FPS text nobody cares about a delay, so 0.1.

**Idea 3: dead zone with hysteresis.** It's the same trick as FIST/PALM:
one threshold to **start** turning, and a smaller one to **stop**.

```
    LEFT     |  keep  |     STRAIGHT     |  keep  |    RIGHT
 ----------(-20)----(-12)------0------(+12)-----(+20)---------> angle
```

**The trap:** "keep" only makes sense on the same side. If you were turning
RIGHT and a fast move brings you to -15, you must not keep RIGHT.

## 2. Part 1: new file `src/steering.py`

```python
import math

START_TURN = 20     # degrees: start turning beyond this (our first guess, tune it)
STOP_TURN = 12      # degrees: stop turning below this


def wheel_angle(p1, p2):
    """Angle in degrees of the line p1 -> p2. Positive = tilted right."""
    return math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0]))


class Smoother:
    """Exponential moving average. Remembers the last smooth value."""

    def __init__(self, alpha):
        self.alpha = alpha       # 0..1: small = smoother but later
        self.value = None        # None = no value yet

    def update(self, new):
        if self.value is None:
            self.value = new     # first value: nothing to mix with
        else:
            self.value = self.alpha * new + (1 - self.alpha) * self.value
        return self.value

    def reset(self):
        self.value = None
```

## 3. Part 2: YOUR piece, at the end of `steering.py`

```python
def steer(angle, previous):
    """Return "LEFT", "STRAIGHT" or "RIGHT"."""
```

The rules, in order:
1. Beyond +20 or -20: turn that way.
2. Between 12 and 20 on one side: keep turning **only if** you were already
   turning to that same side.
3. Everything else: straight.

Check it with `python src\check_steering.py` until it says **All good!**

## 4. Part 3: the webcam program

Copy `lesson3_gestures.py` to `lesson4_wheel.py`, then make 5 changes.

**a) With the imports:**
```python
from steering import Smoother, wheel_angle, steer
```

**b) Just above `try:`**
```python
angle_smoother = Smoother(0.5)   # steering: must react fast
time_smoother = Smoother(0.1)    # seconds per frame, for the FPS text: can be slow
direction = "STRAIGHT"
```

**c) Replace the whole `if len(wrists) == 2:` block:**
```python
        if len(wrists) == 2:
            p1, p2 = wrists              # already left to right, thanks to `order`
            raw = wheel_angle(p1, p2)
            angle = angle_smoother.update(raw)
            direction = steer(angle, direction)

            # Draw the wheel: its centre is the middle point between the wrists.
            center = ((p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2)
            radius = int(math.dist(p1, p2) / 2)
            cv2.circle(frame, center, radius, (255, 0, 0), 3)
            cv2.line(frame, p1, p2, (255, 0, 0), 3)
            cv2.putText(frame, f"raw {raw:.0f}  smooth {angle:.0f}", (10, 70),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
        else:
            angle_smoother.reset()       # an old angle must not leak into the next turn
            direction = "STRAIGHT"
```

**d) Replace the `cv2.putText` that shows `command`:**
```python
        cv2.putText(frame, f"{command} {direction}", (10, 110),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
```

**e) Replace the `fps = ...` line:**
```python
        seconds = time_smoother.update(now - prev_time)   # smooth the TIME, not the FPS
        fps = 1.0 / seconds if seconds > 0 else 0.0
```

Why smooth the time and not the FPS? One tiny time gap (like the very first
frame) gives a huge FPS value, and a slow smoother takes a long time to
forget it. A tiny *time* barely moves the average.

## 5. Try it

1. Hold still and compare **raw** with **smooth**. Which one shakes?
2. Set alpha to 0.1 for the angle and turn fast. What do you feel? Put 0.5 back.
3. Turn slowly around 20°. Does it flicker? Now set `STOP_TURN = 20` and try again.
4. Is 20° comfortable? Tune it to your arms.

## 6. Check questions

1. With alpha = 0.5, old = 10 and new = 20, what's the smooth value?
2. Why not use a very small alpha for steering?
3. Why do we reset the smoother when a hand disappears?
4. You're turning RIGHT and the angle becomes 15. What do we do, and why?
   And if it becomes -15?
