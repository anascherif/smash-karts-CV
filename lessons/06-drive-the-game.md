# Lesson 6: Drive the game

**Goal:** your fists, wheel and mouth press real keys in Smash Karts: your first race.
You type the parts; **part 2 is yours to write**.

## 0. Setup

```powershell
.venv\Scripts\pip install pydirectinput
```

Open Smash Karts in Chrome, check the controls in its settings, and play
one round with the keyboard first: **W A S D** to drive, **Space** to fire.
We use WASD and not the arrows: they're plain keys (one scan code each),
while arrows need an extra "extended key" flag and act strangely when
NumLock is on.

## 1. Theory (4 ideas)

**Idea 1: how a fake key press works.** Your program calls Windows'
`SendInput` (pydirectinput does it for you) with a **scan code**, the
number a real keyboard sends. Windows can't tell it from your real
keyboard, and gives it to the window that has the **focus**:

```
 your program ── SendInput(W down) ──> Windows ──> the FOCUSED window
                                                     │
                       Chrome with the game? ───────┘  the kart moves
                       the OpenCV window?     ───────  nothing happens
```

So the game must have the focus. That's why we arm the keys with a
3-second countdown: press P, then click on the game.

**Idea 2: a key is a STATE, not an event.** A real key is down or up, and
it stays down while you hold it. So we keep the set of keys we hold, and
on every frame we compare it with the set of keys we **want**:

```
 held   {W, A}         want {W, D}
 release  held - want = {A}        ← let go first, so A and D are never down together
 press    want - held = {D}
 W: in both, do NOTHING (it's already down)
```

This is the **edge** idea from Lesson 5 again: talk to Windows only when
something **changes**. Calling keyDown on every frame would look like a
key being hammered 30 times a second.

**Idea 3: safety.** A key you pressed stays down **until you release it**,
even after your program crashes. A stuck W means the kart (and your
typing in every other window) keeps going. So:
- no hands, one hand or an unsure gesture → STOP → we want no keys → all released;
- P again → keys OFF;
- `finally:` → `release_all()`, **before** anything else.

**Idea 4: pydirectinput's two hidden settings.**
- `PAUSE = 0.1`: it sleeps 0.1 s after **every** call. Three key changes
  would freeze your loop for 0.3 s. We set it to 0.
- `FAILSAFE = True`: when the mouse is in a screen corner, every call
  raises an error, **including the release calls**, so keys would stay
  stuck. We turn it off and use our own stops (Idea 3).

## 2. Part 1: new file `src/keys.py`

```python
import pydirectinput

pydirectinput.PAUSE = 0          # default: sleep 0.1 s after EVERY key. Would kill our FPS.
pydirectinput.FAILSAFE = False   # its corner stop would also block our key RELEASES (see Idea 4)

FORWARD, REVERSE = "w", "s"
LEFT, RIGHT = "a", "d"
FIRE = "space"


def keys_for(command, direction, shooting):
    """The set of keys that SHOULD be down right now."""
    wanted = set()
    if command == "FORWARD":
        wanted.add(FORWARD)
    elif command == "REVERSE":
        wanted.add(REVERSE)
    if command != "STOP":            # steer only while driving
        if direction == "LEFT":
            wanted.add(LEFT)
        elif direction == "RIGHT":
            wanted.add(RIGHT)
    if shooting:
        wanted.add(FIRE)
    return wanted


class Keyboard:
    """Remembers which keys are down. Talks to Windows only when something CHANGES."""

    def __init__(self, press=pydirectinput.keyDown, release=pydirectinput.keyUp):
        self.press = press           # function that pushes a key down
        self.release = release       # function that lets a key go
        self.down = set()            # keys we are holding right now

    def release_all(self):
        """Let go of everything. Called when keys are OFF and when the program ends."""
        for key in self.down:
            self.release(key)
        self.down = set()
```

Why pass `press` and `release` in? So the check script can give fake
ones that only **write down** what was called, and test your code
without pressing real keys on your computer.

## 3. Part 2: YOUR piece, at the end of the `Keyboard` class

```python
    def update(self, wanted):
        """Press and release keys so that exactly `wanted` is down."""
```

Hints: Python sets do `a - b` (in a but not in b). Release first, then
press. At the end, `self.down` must be the new set.

Check it with `python src\check_keys.py` until it says **All good!**
(It never presses real keys.)

## 4. Part 3: the program

Copy `lesson5_mouth.py` to `lesson6_drive.py`, then make 6 changes.

**a) With the imports:**
```python
from keys import Keyboard, keys_for
```

**b) Just above `try:`**
```python
keyboard = Keyboard()
armed_at = None              # None = keys OFF. Otherwise: the time when keys turn ON
WINDOW = "Smash Karts controller"
cv2.namedWindow(WINDOW)
cv2.setWindowProperty(WINDOW, cv2.WND_PROP_TOPMOST, 1)   # stay visible on top of Chrome
```

**c) Change the `cv2.imshow` line** to use that window:
```python
        cv2.imshow(WINDOW, frame)
```

**d) Right after the `if states == ... else: command = "STOP"` block:**
```python
        shooting = now < flash_until          # hold Space while "SHOOT!" is on screen
        live = armed_at is not None and now >= armed_at
        if live:
            keyboard.update(keys_for(command, direction, shooting))
        else:
            keyboard.release_all()

        if armed_at is None:
            status, color = "KEYS OFF - press P", (0, 0, 255)
        elif not live:
            status, color = f"click the game! {math.ceil(armed_at - now)}", (0, 165, 255)
        else:
            status, color = "KEYS ON: " + " ".join(sorted(keyboard.down)), (0, 255, 0)
        cv2.putText(frame, status, (10, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
```

Why hold Space for 0.3 s and not just tap it? The game reads the keyboard
once per game frame. A press and release in the same few milliseconds
can fall **between** two game frames and be missed.

**e) In the key handling, next to `g` and `q`:**
```python
        elif key == ord("p"):
            if armed_at is None:
                armed_at = now + 3.0     # 3 seconds to click on the game
            else:
                armed_at = None          # keys OFF: released on the next frame
```

To press P again, click the OpenCV window first (it needs the focus).

**f) First line of `finally:`**, before closing anything:
```python
    keyboard.release_all()           # FIRST: a crash must never leave W held down
```

## 5. First race

1. Run it. The status says **KEYS OFF**. Make fists: you see FORWARD, but
   no key is pressed yet.
2. Open Notepad, press P, and click into Notepad within 3 s. Make fists:
   you see **one** `z` (on AZERTY), not `zzzz`. That's correct: the repeat
   you get when you hold a real key comes from the keyboard itself, and a
   fake key press has none. The key is still **held down**, and the game
   reads that state, not the letters. Drop your hands, then make fists
   again: a new `z` appears, so the release worked. That's your safety
   test, before the game.
3. Now the same with the game: P, click the game, drive.
4. Write down what feels wrong (turning too late? too strong? shooting
   by accident?). We fix it in Lesson 7.

## 6. Check questions

1. Why do we press a key only when it **changes**, and not call `keyDown` on every frame?
2. Why release first, then press?
3. Your program crashes while you hold two fists. What happens without the `finally` line, and why?
4. What would happen to your FPS with the default `PAUSE = 0.1`?
5. You press P but forget to click the game. Where do the W key presses go?
