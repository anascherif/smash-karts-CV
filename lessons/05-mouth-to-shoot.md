# Lesson 5: Open your mouth to shoot

**Goal:** "SHOOT!" appears once each time you open your mouth wide.
You type the parts; **part 2 is yours to write**.

## 0. Setup

```powershell
Invoke-WebRequest "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task" -OutFile models\face_landmarker.task
```

## 1. Theory (4 ideas)

**Idea 1: the Face Landmarker.** It's the same two-stage idea as hands: a
face detector, then a landmark model on the crop. It gives **478 points**
(468 for the face plus 10 for the irises), as normalised x, y, z.

**Idea 2: the mouth aspect ratio (MAR).** Four points matter. I checked
these numbers by drawing them on real faces:

```
              13  (inner upper lip)
     78 ●─────●─────● 308         MAR = gap / width
              ●                       = dist(13, 14) / dist(78, 308)
              14  (inner lower lip)
```

It's a ratio again, so the distance to the camera cancels out, as in
Lesson 3. There are no world points for the face, so we measure in
**pixels**. (Why not normalised x and y? Same reason as Lesson 3.)

What I measured on sample photos:

| Face | MAR | jawOpen |
|---|---|---|
| lips closed | 0.00 | 0.00 |
| big smile, teeth showing | 0.19 to 0.27 | 0.12 to 0.32 |
| mouth wide open | **you'll measure it** | |

A smile already reaches 0.27, so the "open" threshold must be well above
that, or you'll shoot every time you laugh.

**Idea 3: blendshapes, the model's own opinion.** With
`output_face_blendshapes=True`, the model also gives 52 scores from 0 to 1,
like `jawOpen`, `eyeBlinkLeft` and `mouthSmileLeft`. These come from a
neural network, not from your geometry. We show both and compare them.

**Idea 4: shoot on the opening, not while open.** There are two kinds of signal:

```
 mouth:     closed ──┐ open open open ┌── closed ──┐ open
                     │                │            │
 level:     F    F   T   T    T    T  F   F    F   T     "is it open?"
 edge:      F    F   T   F    F    F  F   F    F   T     "did it JUST open?"
```

We want the **edge**: one shot per opening. Add hysteresis again (open
above 0.35, closed below 0.20) so a shaky half-open mouth doesn't fire 10 times.

## 2. Part 1: new file `src/mouth.py`

```python
import math

UPPER_LIP, LOWER_LIP = 13, 14        # inner lip centres
LEFT_CORNER, RIGHT_CORNER = 78, 308  # inner mouth corners
OPEN_ABOVE = 0.35    # first guess: a smile measured up to 0.27. Calibrate it!
CLOSE_BELOW = 0.20   # closed lips measured 0.00


def mouth_ratio(face, width, height):
    """Mouth opening divided by mouth width, measured in pixels."""
    def px(i):
        return (face[i].x * width, face[i].y * height)

    gap = math.dist(px(UPPER_LIP), px(LOWER_LIP))
    mouth_width = math.dist(px(LEFT_CORNER), px(RIGHT_CORNER))
    return gap / mouth_width if mouth_width > 0 else 0.0
```

## 3. Part 2: YOUR piece, at the end of `mouth.py`

A small class, like `Smoother` in Lesson 4:

```python
class ShotDetector:
    """Says True on the ONE frame where the mouth becomes open."""

    def __init__(self):
        self.is_open = False

    def update(self, ratio):
        """Return True only when the mouth was closed and is now open."""
```

Hints: update `self.is_open` with the two thresholds (like `classify`), and
remember what it was **before** you changed it.

Check it with `python src\check_mouth.py` until it says **All good!**

## 4. Part 3: the webcam program

Copy `lesson4_wheel.py` to `lesson5_mouth.py`, then make 6 changes.

**a) With the imports:**
```python
from mouth import mouth_ratio, ShotDetector, UPPER_LIP, LOWER_LIP, LEFT_CORNER, RIGHT_CORNER
```

**b) Right after the line `landmarker = vision.HandLandmarker.create_from_options(...)`:**
```python
face_option = vision.FaceLandmarkerOptions(
    base_options=mp_tasks.BaseOptions(model_asset_path="models/face_landmarker.task"),
    running_mode=vision.RunningMode.VIDEO,
    num_faces=1,
    output_face_blendshapes=True,    # also give us the 52 scores like jawOpen
)
face_landmarker = vision.FaceLandmarker.create_from_options(face_option)
```

**c) Just above `try:`**
```python
shot = ShotDetector()
flash_until = 0.0        # time until which "SHOOT!" stays on screen
```

**d) Right after `result = landmarker.detect_for_video(image, timestamp_ms)`:**
```python
        # Same image, same timestamp: each model keeps its own time line.
        face_result = face_landmarker.detect_for_video(image, timestamp_ms)
```

**e) Just above `if states == ["FIST", "FIST"]:`**
```python
        if face_result.face_landmarks:
            face = face_result.face_landmarks[0]
            mar = mouth_ratio(face, w, h)
            scores = {c.category_name: c.score for c in face_result.face_blendshapes[0]}
            if shot.update(mar):
                flash_until = now + 0.3          # keep "SHOOT!" visible for 0.3 s
            for i in (UPPER_LIP, LOWER_LIP, LEFT_CORNER, RIGHT_CORNER):
                cv2.circle(frame, to_pixels(face[i], w, h), 3, (255, 0, 255), -1)
            cv2.putText(frame, f"MAR {mar:.2f}  jawOpen {scores['jawOpen']:.2f}", (10, 150),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 255), 2)
        else:
            shot.update(0.0)                     # no face: count it as a closed mouth

        if now < flash_until:
            cv2.putText(frame, "SHOOT!", (w // 2 - 100, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 4)
```

Why the 0.3 s flash? The shot is true for **one** frame, about 40 ms.
Your eye would miss it.

**f) In `finally:`, next to `landmarker.close()`:**
```python
    face_landmarker.close()
```

## 5. Try it (calibration)

1. Write down your MAR for: closed mouth, talking, laughing, wide open.
2. Does 0.35 sit between "laughing" and "wide open"? If not, move it, and
   keep `CLOSE_BELOW` well under it.
3. Compare MAR with `jawOpen`. Which one moves first? Which one is steadier?
4. Look at the FPS. How much did the face model cost?

## 6. Check questions

1. Why does a smile give a MAR above 0?
2. What's the difference between "level" and "edge"? Which one do we want for shooting, and why?
3. Why do we call `shot.update(0.0)` when no face is found?
4. MAR is our geometry, jawOpen is a neural network. Name one advantage of each.
