# Lesson 3: Fist or palm?

**Goal:** the program says FIST or PALM for each hand, then shows FORWARD,
REVERSE or STOP. You type the parts; **part 2 is yours to write**.

## 1. Theory (4 ideas)

**Idea 1: measure the curl.** In an open hand the fingertip is far from the
wrist. In a fist it folds back close to it.

```
 open:  wrist ----- knuckle ----------- tip     tip is far
 fist:  wrist -- tip - knuckle                  tip is near
```

**Idea 2: use a ratio, not a distance.** Near the camera your whole hand
looks bigger, so a plain distance changes when you move. Divide by another
distance on the same hand, and the size cancels out (*scale invariance*):

```
curl ratio = distance(tip, wrist) / distance(knuckle, wrist)
```

We average 4 fingers and skip the thumb, because it folds sideways.

**Idea 3: measure in world coordinates (metres).** Normalised `x` and `y`
can't be mixed: 0.1 of the width is 64 pixels, but 0.1 of the height is 48.
World points have one unit for x, y and z. Having z also helps when fingers
point towards the camera and look shorter in the image.

**Idea 4: two thresholds (*hysteresis*).** These are ratios I measured on sample photos:

| Photo | Ratio |
|---|---|
| fist, thumb-up (4 fingers closed) | 0.84 and 0.87 |
| open palms (6 hands) | 1.58 to 1.98 |
| victory sign (half open) | 1.35 and 1.63 |

With a single threshold, a hand sitting right on it flickers
FIST-PALM-FIST. So we use two, and in between we **keep the last answer**:

```
        FIST        |   keep previous   |        PALM
 ------------------1.15---------------1.40------------------> ratio
```

A victory sign can read as PALM. That's fine, because we don't use it.

## 2. Part 1: new file `src/gestures.py`

It has no webcam code, so it can be tested alone and reused in later lessons.

```python
import math

WRIST = 0
# (tip, knuckle) for index, middle, ring, pinky. No thumb: it folds sideways.
FINGERS = ((8, 5), (12, 9), (16, 13), (20, 17))
FIST_BELOW = 1.15     # measured fists: about 0.85
PALM_ABOVE = 1.40     # measured open palms: 1.58 and more


def distance(a, b):
    """Straight-line 3D distance between two landmarks."""
    return math.dist((a.x, a.y, a.z), (b.x, b.y, b.z))


def curl_ratio(world):
    """Small = fist, large = open palm. world = the 21 world points of one hand."""
    ratios = []
    for tip, knuckle in FINGERS:
        ratios.append(distance(world[tip], world[WRIST]) / distance(world[knuckle], world[WRIST]))
    return sum(ratios) / len(ratios)
```

## 3. Part 2: YOUR piece, at the end of `gestures.py`

Write `classify`. It's about 5 lines:

```python
def classify(ratio, previous):
    """Return "FIST", "PALM", or previous when the ratio is in between."""
```

Check it with `python src\check_gestures.py` until it says **All good!**

## 4. Part 3: the webcam program

Copy `lesson2_webcam.py` to `lesson3_gestures.py`, then make 5 changes.

**a) With the imports:**
```python
from gestures import curl_ratio, classify
```

**b) Just above `try:`**
```python
states = []          # last answer for each hand, from left to right on screen
```

**c) Replace these two lines** (`wrists = []` and `for i, hand in enumerate(...)`):
```python
        count = len(result.hand_landmarks)
        if len(states) != count:         # a hand appeared or left: forget the past
            states = ["?"] * count

        # MediaPipe gives hands in any order. Sort them left to right on screen.
        order = sorted(range(count), key=lambda i: result.hand_landmarks[i][wrist].x)

        wrists = []
        for slot, i in enumerate(order):     # slot 0 = leftmost hand
            hand = result.hand_landmarks[i]
            ratio = curl_ratio(result.hand_world_landmarks[i])
            states[slot] = classify(ratio, states[slot])
```

Why not remember by "Left"/"Right"? Because the label is only the model's
guess, and nothing stops both hands from getting the same label. Then they
would share one memory. Their position on screen doesn't have that problem.

**d) Replace the `text = ...` line:**
```python
            text = f"{real_hand[guess.category_name]} {states[slot]} {ratio:.2f}"
```

**e) Just above `fps = ...`:**
```python
        if states == ["FIST", "FIST"]:
            command = "FORWARD"
        elif states == ["PALM", "PALM"]:
            command = "REVERSE"
        else:
            command = "STOP"             # one hand, mixed hands, or unsure: be safe
        cv2.putText(frame, command, (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
```

## 5. Try it

1. Write down **your** ratio for a fist and for a palm. Do 1.15 and 1.40 fit between them?
2. Move your fist near the camera, then far. Does the ratio stay about the same?
3. Hold the fists as if gripping a wheel, and tilt. Does it still say FIST?
4. Point your open fingers at the camera. Does it still say PALM?

## 6. Check questions

1. Why divide by the knuckle distance?
2. What would happen with a single threshold at 1.25?
3. Why does `classify` need `previous`?
4. Why does one fist plus one palm give STOP?
