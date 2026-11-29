# Lesson 2: How hand tracking works, and the 21 hand points

**Goal:** understand what MediaPipe's Hand Landmarker does inside, and draw
your own live hand skeleton from its output, using your own drawing code.

---

## 0. Setup

With `(.venv)` active in the VS Code terminal:

```powershell
pip install mediapipe
Invoke-WebRequest "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task" -OutFile models\hand_landmarker.task
```

The `.task` file (~7.8 MB) holds the trained neural networks.
`pip install mediapipe` gives you the code that *runs* them.

> ⚠️ Most MediaPipe tutorials online use `mp.solutions.hands`. **That API
> no longer exists** in current MediaPipe. If you see `mp.solutions` in a
> tutorial, it's outdated. We use `mediapipe.tasks`.

---

## 1. Theory: why not use colour like your HSV project?

In your `hsv detector` project, you found objects by their colour range.
For hands that breaks fast: skin colour changes with lighting, your face
and arms are the same colour, a wooden desk might be too, and colour can't
tell you where your *fingertips* are. Modern CV solves this with **neural
networks trained on many thousands of labelled hand images**. We use a
model that has already been trained, and we write all the logic around it.

## 2. Theory: the two-stage pipeline

Finding 21 precise points in a full 640×480 image is hard. So MediaPipe
splits the job into two smaller neural networks:

```
 full frame ──> [1. PALM DETECTOR] ──> box around each hand
                                              │ crop + rotate the hand upright
                                              ▼
                                   [2. LANDMARK MODEL] ──> 21 points (x, y, z)
                                                          + "is this really a hand?" score
                                                          + left / right
```

- **Why detect palms, not whole hands?** A palm is roughly a rigid square:
  it looks similar whether your fingers are open, closed or crossed. A
  whole hand changes shape all the time, so it's much harder to detect.
  Fingers are handled later, by the landmark model.
- **Why crop first?** The landmark model only ever sees a small, centred,
  upright hand. That's an easier problem, so the model can be small and
  fast while staying precise.

### Tracking: the speed trick

In **VIDEO** mode, MediaPipe doesn't run the palm detector on every frame.
Your hand barely moves in 33 ms, so it reuses the **previous frame's
landmarks** to guess where to crop next. The detector only runs again when
the model's confidence that it still sees a hand drops below
`min_tracking_confidence`.

| | Benefit | Cost |
|---|---|---|
| Tracking | much faster; points are steadier | a very fast movement can "lose" the hand for a few frames |

Because tracking links frames together in time, VIDEO mode needs a
**timestamp** with every frame, and timestamps **must strictly increase**.
Sending the same timestamp twice raises an error.

### The three running modes

| Mode | Use | How |
|---|---|---|
| `IMAGE` | single photos | `detect(image)`: no tracking |
| `VIDEO` | **us (for now)** | `detect_for_video(image, timestamp_ms)`: waits for the answer |
| `LIVE_STREAM` | max speed | `detect_async(...)` + a callback: answers arrive later (Lesson 7) |

---

## 3. Theory: the 21 points

```
              8   12  16  20        TIP   (fingertip)
              |   |   |   |
              7   11  15  19        DIP
       4      |   |   |   |
       |      6   10  14  18        PIP
       3      |   |   |   |
        \     5---9---13--17        MCP   (knuckles)
         2     \          /
          \     \        /
           1     \      /
             \    \    /
              ------0------         0 = WRIST
```
- Thumb: 1–4 · Index: 5–8 · Middle: 9–12 · Ring: 13–16 · Pinky: 17–20
- Every finger counts up from the knuckle (MCP) to the tip. Remember
  **tips = 4, 8, 12, 16, 20**: you'll use them in Lesson 3.

### What each point contains

`result.hand_landmarks` is a list of hands. Each hand is a list of 21
points, and each point has `.x`, `.y`, `.z`:

| Field | Meaning |
|---|---|
| `x`, `y` | **normalised**: 0.0 = left/top edge, 1.0 = right/bottom edge |
| `z` | depth relative to the wrist (smaller = closer to the camera), roughly the same scale as `x` |

To draw a point, convert it to pixels: `px = int(lm.x * width)`, `py = int(lm.y * height)`.

**Why normalised?** The model doesn't care about your camera resolution.
The same numbers are correct at 640×480 and at 1920×1080. Values can be
slightly **below 0 or above 1** when part of your hand is outside the frame,
because the model guesses where the hidden points are.

There's also `result.hand_world_landmarks`: the same 21 points in **real
metres**, centred on the hand. We'll come back to it in Lesson 3.

### Left or right?

`result.handedness[i][0].category_name` is `"Left"` or `"Right"`, with a
`.score` (confidence). The Tasks API **assumes the image is NOT mirrored**.
A mirror turns a right hand into the shape of a left hand, so if you detect
on a flipped frame, **your real right hand is labelled "Left"**. (Older
tutorials say the opposite: the removed `mp.solutions` API expected mirrored images.)

You have two possible fixes: swap the labels after detecting on the flipped
frame, or detect before flipping. Think about what the second one does to
every point's `x`.

---

## 4. The API, piece by piece

These are building blocks, not a program. Putting them together is your job.

```python
import mediapipe as mp
from mediapipe.tasks import python as mp_tasks
from mediapipe.tasks.python import vision

# 1. Configure: which model file, which mode, how many hands
options = vision.HandLandmarkerOptions(
    base_options=mp_tasks.BaseOptions(model_asset_path="models/hand_landmarker.task"),
    running_mode=vision.RunningMode.VIDEO,
    num_hands=2,
)

# 2. Create the landmarker ONCE, before your loop (loading the model is slow)
landmarker = vision.HandLandmarker.create_from_options(options)

# 3. Every frame: OpenCV gives BGR, MediaPipe wants RGB, wrapped in an mp.Image
rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
result = landmarker.detect_for_video(mp_image, timestamp_ms)   # timestamp_ms: an int

# 4. At the very end
landmarker.close()
```

The list of bones (which points connect to which) is available as
`vision.HandLandmarksConnections.HAND_CONNECTIONS`. It's a list of 21
items, each with `.start` and `.end` point indices, e.g. `start=0, end=1`.

> MediaPipe has a ready-made `drawing_utils.draw_landmarks`. **Don't use
> it in this lesson.** Converting normalised points to pixels yourself is
> the skill every later lesson needs.

You'll see some `INFO:` / `W0000` log lines when the model loads. They're
normal and not errors.

---

## 5. Experiments (`src/experiments_lesson2.py`)

1. Run the landmarker on one webcam frame **with your hand visible** and
   `print(result)`. Find the three lists: `hand_landmarks`,
   `hand_world_landmarks`, `handedness`. How many points per hand?
2. Show no hands. What does `result.hand_landmarks` look like?
3. In a loop, print the index fingertip (point **8**) `x, y` as you move it
   to each corner of the screen. Do the numbers match the diagram?
4. Push your hand half off the edge. Do you see values < 0 or > 1?
5. Print the handedness label **with** and **without** `cv2.flip`. What changes?
6. Note your FPS in Lesson 1. Now add detection: how much slower is it?

---

## 6. Exercise: `src/lesson2_hands.py`

Start from your Lesson 1 loop (copy the file, then change it).

1. Create the Hand Landmarker (VIDEO mode, 2 hands) **once**, before the loop.
2. Every frame: flip, convert to RGB, detect, using a correct, strictly
   increasing `timestamp_ms`. Think: where does a good timestamp come from?
3. Write a function `to_pixels(landmark, width, height)` that returns an
   `(x, y)` tuple of ints. Use it everywhere you draw.
4. For every detected hand, draw:
   - the **bones**, using `HAND_CONNECTIONS` and `cv2.line`
   - the **21 points** with `cv2.circle`, with **fingertips in a different colour**
   - the **number** of each point next to it (small font, e.g. scale 0.4)
   - the **handedness label + score** next to the wrist, e.g. `Right 0.97`.
     It must match your **real** hand on the mirrored display (see section 3)
5. Keep the FPS display. Keep `g` and `q`.
6. Close the landmarker when the program ends, including when the camera fails.

**Bonus (the wheel, already!):** when exactly 2 hands are visible, draw a
line between the two wrists (point 0) and show its angle with your
`atan2` code from Lesson 1.

Docs: https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker/python

---

## 7. Check questions

1. Why does MediaPipe detect **palms** instead of whole hands?
2. In VIDEO mode, why doesn't the palm detector run on every frame? What's the downside?
3. A landmark has `x = 0.25, y = 0.5` in a 640×480 frame. Which pixel is it?
   Why does MediaPipe give normalised numbers instead of pixels?
4. Why must `timestamp_ms` strictly increase?
5. What happens to the "Left"/"Right" labels if you detect on a **flipped**
   frame, and why? Which fix did you choose?
6. Why would your HSV colour approach be a bad way to find fingertips?

Then tell me "Lesson 2 done".
