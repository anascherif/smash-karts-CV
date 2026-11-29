# Smash Karts Hand Controller: Course Plan

You play Smash Karts in the browser using only your hands and mouth.
You write every line of code. I explain the theory, give experiments and
exercises, and review what you write.

## What we are building

```
webcam ──> Python program ──────────────────────────────> fake key presses ──> Windows ──> Chrome (Smash Karts)
            │ 1. read frame (OpenCV)
            │ 2. find 21 points on each hand (MediaPipe Hand Landmarker)
            │ 3. find ~470 points on the face   (MediaPipe Face Landmarker)
            │ 4. turn points into decisions (your geometry code)
            │ 5. turn decisions into keys (pydirectinput)
```

### Controls

| Game action | Your body | How the program knows |
|---|---|---|
| Forward (W) | both hands are **fists** | finger-curl ratio is small |
| Reverse (S) | both hands are **open palms** | finger-curl ratio is large |
| Steer (A / D) | **tilt** the imaginary wheel | angle of the line between your hands (`atan2`) |
| Shoot (Space) | **open your mouth wide** | mouth aspect ratio (MAR) passes a threshold |
| Safety | hands leave the camera / unclear gesture | **release every key** |

Keys are named by their QWERTY position: on an AZERTY keyboard, W and A are
the Z and Q keys. A key is only on or off, so the final controller (Lesson 7)
taps the steering key: a small tilt holds it a small part of the time, a big
tilt holds it all the time.

## Goals
- A working controller you can actually race with.
- You can explain every line, every number (threshold) and every design choice.

## Non-goals
- Training our own neural network. We use MediaPipe's pretrained models
  and do the geometry ourselves. Training a gesture model could be a bonus project later.
- Supporting every game. It's built for Smash Karts' keys, but you'll
  understand it well enough to adapt it.

## Anti-goals (failure even if it "works")
- Code you can't explain.
- A kart that keeps driving after your hands leave the camera.

## Tools (and why)
- **Python 3.11**: you already know it.
- **OpenCV** (`cv2`): camera, image handling, drawing.
- **NumPy**: images *are* NumPy arrays; all our geometry is vector math.
- **MediaPipe Tasks API** (`mediapipe.tasks`): the old `mp.solutions`
  (Hands / Holistic) API has been removed from new MediaPipe versions, so
  most old tutorials online won't run. We use the current API.
- **pydirectinput**: sends keys the way a real keyboard does (scan codes),
  which games handle more reliably than pyautogui.

## Lessons

| # | Lesson | You finish with |
|---|---|---|
| 1 | Images are NumPy arrays; the webcam loop | a mirrored webcam window with FPS and drawings |
| 2 | How hand tracking works (detector + landmark model); the 21 hand points | your hand skeleton drawn live, with point numbers |
| 3 | Fist vs palm: distances, scale invariance, thresholds, hysteresis | the program prints FIST / PALM / ? for each hand |
| 4 | The wheel: two hands, `atan2`, dead zone, smoothing (EMA) | a live on-screen steering wheel showing LEFT / STRAIGHT / RIGHT |
| 5 | Face landmarks: MAR from lip points vs the model's `jawOpen` score; calibration | "SHOOT!" appears when you open your mouth |
| 6 | Talking to the game: key states, press/release on change, safety release, window focus | first real race 🏁 |
| 7 | Smooth steering: tapping the keys (PWM), duty cycle, tuning in the game | the final controller, `lesson7_drive.py` |

## How each lesson works
1. **Theory**: the idea and *why* it works, with small diagrams.
2. **Experiment**: tiny snippets you type and run to *see* the idea.
3. **Exercise**: you write the lesson's program in `src/` yourself.
4. **Check questions**: answer them in the chat in your own words.
5. **Review**: tell me when you're done; I read your file and review it like a senior engineer would on a team.

### Rules between us
- I don't write your exercise code. If you're stuck, ask for a **hint**.
  Hints get gradually more specific: idea → which function → pseudo-code.
- Reading docs is part of the job. I'll point you to them.
- Every magic number gets a comment explaining where it came from.

## Folder layout
```
smash-karts/
  COURSE.md        <- this file
  lessons/         <- lesson notes (written by me)
  src/             <- your code (written by you)
  models/          <- MediaPipe model files (downloaded in Lesson 2)
```

## Progress
- [x] Lesson 1 – Images & webcam loop (done 2026-11-22, incl. mouse bonus)
- [x] Lesson 2 – Hand landmarks (done 2026-11-22)
- [x] Lesson 3 – Fist vs palm (done 2026-11-22)
- [x] Lesson 4 – The wheel (done 2026-11-23, tuned to 15° / 9°)
- [x] Lesson 5 – Mouth to shoot (done 2026-11-24, OPEN_ABOVE tuned to 0.60)
- [x] Lesson 6 – Controlling the game (done 2026-11-24, AZERTY: scan codes are positions, quit = Esc)
- [x] Lesson 7 – Smooth steering (PWM key tapping) (done 2026-11-29, DEAD_ZONE tuned to 3°)
