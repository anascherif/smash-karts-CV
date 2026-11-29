# Lesson 1: Images are NumPy arrays, and the webcam loop

**Goal:** understand what an image really is inside the computer, and write
the loop that every computer vision program is built on:
*read frame → process → show → repeat*.

---

## 0. Setup (do it yourself)

Open PowerShell in the `smash-karts` folder:

```powershell
python -m venv .venv               # a private Python just for this project
.venv\Scripts\Activate.ps1         # turn it on (your prompt shows (.venv))
pip install opencv-python numpy    # we add mediapipe in Lesson 2
```

**Why a venv?** Every project gets its own packages and versions, so this
project can't break your other projects (or the other way round).

> If PowerShell refuses to run `Activate.ps1`, run
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.

---

## 1. Theory: what is an image?

A digital image is a **grid of numbers**. For a colour image, every cell
(pixel) holds 3 numbers: how much **Blue**, **Green** and **Red** light.

```
           x (column) →  0     1     2   ...  639
 y (row) 0   [B,G,R] [B,G,R] [B,G,R] ...
   ↓     1   [B,G,R] [B,G,R] ...
        ...
       479
```

In OpenCV that grid is a NumPy array:

| Property | Typical webcam value | Meaning |
|---|---|---|
| `frame.shape` | `(480, 640, 3)` | (height, width, channels): **rows first!** |
| `frame.dtype` | `uint8` | unsigned 8-bit integer: values 0–255 |
| `frame[y, x]` | `[ 34  50 200]` | one pixel: B=34, G=50, R=200 (reddish) |

### Three facts that cause most beginner bugs

**1. Indexing is `[y, x]` (row, column), but OpenCV drawing functions take `(x, y)`.**
```python
frame[100, 300]                         # pixel at row 100, column 300
cv2.circle(frame, (300, 100), 5, ...)   # the same spot, written as (x, y)
```
Arrays think in "row, column" like a matrix. Drawing functions think in
"x, y" like a graph. You'll mix these up at least once; everyone does.

**2. OpenCV uses BGR, almost everything else uses RGB.**
It's a historical accident from the early days of OpenCV. MediaPipe expects
RGB, so in Lesson 2 you'll convert with `cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)`.
If you forget, the model sees a blue-skinned person and accuracy drops.

**3. `uint8` wraps around.** 250 + 10 is not 260 (it doesn't fit in 8 bits). It's 4.
```python
import numpy as np
a = np.full((2, 2), 250, dtype=np.uint8)   # a tiny 2x2 "image", every pixel = 250
b = np.full((2, 2), 10,  dtype=np.uint8)
print(a + b)            # [[4 4] [4 4]]        NumPy wraps around!
print(cv2.add(a, b))    # [[255 255] [255 255]] OpenCV clips at 255 ("saturates")
```
That's why brightening an image with `frame + 50` gives strange colours.

### Slicing = cropping, for free

Because the image is an array, NumPy slicing works on it:
```python
top_left = frame[0:100, 0:200]   # rows 0-99, columns 0-199 → a 100x200 crop
red      = frame[:, :, 2]        # only the R channel → shape (480, 640)
frame[50:60, :] = (0, 255, 0)    # paint a green horizontal band
```
A slice is a **view**, not a copy: changing `top_left` changes `frame` too.
Use `.copy()` when you want an independent image.

---

## 2. Theory: the webcam loop

A video is just images shown quickly, one after another. Your program does this:

```
open camera
while True:
    ok, frame = read next image     # ok = False if the camera failed
    ... process + draw on frame ...
    show frame in a window
    check keyboard: 'q' → stop
release camera, close windows
```

The OpenCV functions:

| Function | What it does |
|---|---|
| `cv2.VideoCapture(0)` | opens camera number 0 (your laptop webcam) |
| `cap.read()` | returns `(ok, frame)` |
| `cv2.imshow("name", frame)` | shows the frame in a window called "name" |
| `cv2.waitKey(1)` | waits 1 ms for a key; **also lets the window repaint** |
| `cap.release()` / `cv2.destroyAllWindows()` | clean up |

`cv2.waitKey(1)` returns the key code, or `-1` if no key was pressed. People
write `cv2.waitKey(1) & 0xFF == ord('q')`. The `& 0xFF` keeps only the
last 8 bits of the code, because on some systems extra bits are set.

> **Windows tip:** if the camera takes several seconds to open, try
> `cv2.VideoCapture(0, cv2.CAP_DSHOW)` (DirectShow backend).

### Mirroring: why it matters for us

The webcam sees you like another person would: raise your right hand and
it appears on the left of the image. That feels wrong when you're steering.
`cv2.flip(frame, 1)` mirrors it horizontally (1 = around the vertical axis),
so the image behaves like a mirror. **Decide now: we mirror at the start, and
all our later math works on the mirrored image.**

### FPS: why it matters for us

FPS = frames per second. If your loop runs at 30 FPS, each frame takes
about 33 ms. The time from moving your hands to the kart turning is at
least one frame. Hand and face models will slow the loop down, so you need
to measure it from day one.

Measure it with a high-precision clock:
```python
import time
t0 = time.perf_counter()
# ... one loop iteration ...
dt = time.perf_counter() - t0   # seconds for this frame
fps = 1.0 / dt
```
The raw value jumps around a lot. In Lesson 4 you'll learn the standard fix,
smoothing (an exponential moving average), which we'll also use for the
steering angle.

---

## 3. Experiments (type them, run them, look)

Create `src/experiments_lesson1.py` and try these, one at a time:

1. Read **one** frame and print `frame.shape`, `frame.dtype`, `frame[0, 0]`.
   Is your camera 640x480 or bigger?
2. Point the camera at something red. Print the pixel in the centre of the
   image. Which of the three numbers is biggest?
3. Show a frame, but **remove** `cv2.waitKey`. What happens to the window?
4. Run the uint8 example above. Then try `frame + 100` and display it.
   What do you see?
5. Show `frame[:, :, 2]` (just the red channel) with `imshow`. Why is it grey?

---

## 4. Exercise: `src/lesson1_webcam.py`

Write it yourself. Requirements:

1. Open the webcam and show a **mirrored** live feed. Exit cleanly when you press `q`.
   If `cap.read()` fails, the program must stop with a clear message, not crash.
2. Show the **FPS** in the top-left corner with `cv2.putText`.
3. Draw a small **crosshair** at the exact centre of the image. Compute the
   centre from `frame.shape`, so it works with any camera resolution.
4. Press `g` to switch between colour and **grayscale** (`cv2.cvtColor`).
   Careful: a grayscale image has a different shape. What does that break
   when you then draw coloured text on it? Find a fix.
5. **Wheel preview:** draw a line between two points, `P1 = (200, 240)` and
   `P2 = (440, 300)`. Use `math.atan2` to compute the line's angle in
   **degrees** and draw it on screen. Is it what you expected? Watch out:
   in images, **y grows downward**. Does that flip the sign of your angle?
   (This is exactly the math of Lesson 4.)

**Bonus:** make P2 follow your mouse with `cv2.setMouseCallback`, so the
angle updates live as you move it.

Useful docs:
- OpenCV drawing functions: https://docs.opencv.org/4.x/dc/da5/tutorial_py_drawing_functions.html
- `math.atan2`: https://docs.python.org/3/library/math.html#math.atan2

---

## 5. Check questions (answer in the chat, your own words)

1. Why is a pixel `frame[y, x]` but a circle `cv2.circle(frame, (x, y), ...)`?
2. What is the `shape` of a 640x480 **grayscale** image?
3. What two jobs does `cv2.waitKey(1)` do?
4. Why do we mirror the frame, and why do we have to decide that *before*
   writing any steering math?
5. `np.array([200], dtype=np.uint8) + 100` → what's the result and why?
6. If your loop runs at 20 FPS, what's the minimum delay between a gesture
   and the program noticing it?

When you're done, tell me "Lesson 1 done" and I'll review `src/lesson1_webcam.py`
and your answers.
