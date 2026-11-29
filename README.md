<div align="center">

# 🏎️ Smash Karts CV

### Drive a kart with your fists. Steer with an invisible wheel. Shoot by opening your mouth.

A webcam controller for the browser game **Smash Karts**, built from scratch with
computer vision. No gloves, no gamepad, no keyboard: just your hands and your face.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5.1-5C3EE8?logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-1.2.3-0097A7?logo=google&logoColor=white)
![Platform](https://img.shields.io/badge/Windows-only-0078D6?logo=windows&logoColor=white)

</div>

---

## 🎮 Controls

| In the game | With your body | How the program knows |
|---|---|---|
| ⬆️ **Forward** (W) | two **fists** ✊✊ | fingertips are close to the wrist |
| ⬇️ **Reverse** (S) | two **open palms** 🖐️🖐️ | fingertips are far from the wrist |
| ↩️↪️ **Steer** (A / D) | **tilt** an invisible steering wheel | angle of the line between your wrists |
| 💥 **Shoot** (Space) | **open your mouth** 😮 | lip gap divided by mouth width |
| 🛑 **Safety stop** | drop your hands | every key is released at once |

The steering is **proportional**: a small tilt gives a gentle curve, a big tilt
gives a full turn, even though a keyboard key can only be on or off (see
[how it works](#-how-it-works)).

---

## ⚡ Quick start

```powershell
git clone https://github.com/anascherif/smash-karts-CV.git
cd smash-karts-CV

python -m venv .venv
.venv\Scripts\pip install -r requirements.txt

# the two MediaPipe models (about 11 MB)
mkdir models
Invoke-WebRequest "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task" -OutFile models\hand_landmarker.task
Invoke-WebRequest "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task" -OutFile models\face_landmarker.task

.venv\Scripts\python src\lesson7_drive.py
```

Then:

1. Open Smash Karts in Chrome and join a match.
2. Click the controller window and press **P**: a 3-second countdown starts.
3. **Click inside the game** before it ends, so the game gets the key presses.
4. Make two fists and race. 🏁

| Key (in the controller window) | Action |
|---|---|
| **P** | keys on (with countdown) / keys off |
| **G** | grayscale view on / off |
| **Esc** | quit (all keys are released) |

> **AZERTY keyboard?** Nothing to change. Keys are sent by **position**, so
> "W" is the key in the W/Z spot on any layout.

---

## 🧠 How it works

```mermaid
flowchart LR
    A[📷 Webcam frame] --> B[Mirror + RGB]
    B --> C[MediaPipe<br/>Hand Landmarker<br/>21 points per hand]
    B --> D[MediaPipe<br/>Face Landmarker<br/>478 points]
    C --> E[✊ Fist or palm?<br/>curl ratio + hysteresis]
    C --> F[🛞 Wheel angle<br/>atan2 + smoothing]
    D --> G[😮 Mouth open?<br/>MAR, edge detection]
    E --> H[Command<br/>FORWARD / REVERSE / STOP]
    F --> I[PWM steering<br/>tap A or D]
    G --> J[Shot]
    H --> K[⌨️ Keyboard<br/>press / release on change]
    I --> K
    J --> K
    K --> L[🏎️ Smash Karts]
```

Every part is plain geometry on top of MediaPipe's pretrained landmark
models. No model was trained for this project.

<details>
<summary><b>✊ Fist or palm: the curl ratio</b></summary>

For each finger: `distance(tip, wrist) / distance(knuckle, wrist)`, averaged
over four fingers, using MediaPipe's 3D world landmarks in metres. A fist
measures about **0.78** and an open palm about **1.70**. It's a ratio, so it
doesn't change when your hand moves closer to or farther from the camera.

Two thresholds with a gap between them (**hysteresis**) stop the answer from
flickering when your hand is half open: below 1.15 is FIST, above 1.40 is
PALM, and in between it keeps the last answer.
</details>

<details>
<summary><b>🛞 The invisible wheel</b></summary>

The two hands are sorted left to right on screen, and the wheel angle is
`atan2(dy, dx)` of the line between the wrists. Positive means tilted right,
because image y grows downward. An **exponential moving average**
(`alpha = 0.5`) removes the landmark jitter without adding much delay.
</details>

<details>
<summary><b>↪️ Proportional steering with key tapping (PWM)</b></summary>

A key is on or off, but it can be on **part of the time**. In every 0.15 s
cycle the steering key is held for a fraction of the cycle, called the
**duty**:

```
 small tilt:  D_______D_______D_______    gentle turn
 big tilt:    DDDDDDDDDDDDDDDDDDDDDDDD    full turn
```

The duty is 0% inside a 3° dead zone, then grows in a straight line up to
100% at 35°. The kart averages the taps into a smooth curve, the same way a
dimmer dims a light.
</details>

<details>
<summary><b>😮 Shooting with your mouth</b></summary>

**MAR** (mouth aspect ratio) = gap between the inner lips / mouth width. A
big smile stays under 0.30, so it shoots above **0.60** and re-arms once the
mouth is back below 0.20.

It fires on the **edge**, not the level: one shot when the mouth *opens*,
not one shot per frame while it *stays* open. The program also shows the
Face Landmarker's own `jawOpen` score next to the MAR, to compare geometry
with the neural network.
</details>

<details>
<summary><b>⌨️ Talking to the game safely</b></summary>

- Keys are sent as **scan codes** with `SendInput` (via pydirectinput), like
  a real keyboard, so the game can't tell the difference.
- A key is a **state**: the program keeps the set of keys it holds and only
  presses or releases what **changed** (releases first, so A and D are never
  down together).
- **Safety first:** unclear gesture, one hand or no hands means STOP, and all
  keys are released. A `finally` block releases everything even if the
  program crashes, so W can never stay stuck.
</details>

---

## 🗂️ Project structure

```
smash-karts-CV/
├── COURSE.md              course plan and progress
├── lessons/               7 lessons: theory, diagrams, check questions
├── requirements.txt
└── src/
    ├── lesson1_webcam.py   ┐
    ├── ...                 │ one program per lesson, each building on the last
    ├── lesson7_drive.py    ┘ ← the final controller
    ├── gestures.py         fist / palm
    ├── steering.py         wheel angle, smoothing
    ├── mouth.py            mouth ratio, shot detector
    ├── keys.py             key states for the game
    ├── pwm.py              proportional steering
    └── check_*.py          tests for each module (no webcam needed)
```

Run any test with `.venv\Scripts\python src\check_pwm.py`. Each one ends
with **All good!**

---

## 📚 Built lesson by lesson

| # | Lesson | Big idea |
|---|---|---|
| 1 | Images and the webcam loop | an image is a NumPy array `(h, w, 3)` |
| 2 | Hand landmarks | detector + landmark model, 21 points, handedness |
| 3 | Fist vs palm | scale-invariant ratios, hysteresis |
| 4 | The wheel | `atan2`, EMA smoothing, dead zones |
| 5 | Mouth to shoot | face landmarks, MAR vs blendshapes, edge detection |
| 6 | Drive the game | scan codes, key states, focus, safety |
| 7 | Smooth steering | PWM, duty cycle, tuning |

Every commit in this repo is one lesson.

---

## ⚠️ Notes

- **Windows only**: key presses go through the Windows `SendInput` API.
- Good, even lighting helps a lot. Keep both fists **and** your face in view.
- About 30 FPS on a laptop webcam with both models running.
- A personal learning project, not affiliated with Smash Karts or its developers.
