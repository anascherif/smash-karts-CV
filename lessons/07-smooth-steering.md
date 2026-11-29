# Lesson 7: Smooth steering

**Goal:** a small tilt gives a small turn and a big tilt a full turn, with
only on/off keys. You type the parts; **part 2 is yours to write**.

## 1. Theory (3 ideas)

**Idea 1: why small turns feel bad now.** A key has only two states.
Holding D always means "turn at **full** strength", whether you tilt 16°
or 60°. The hysteresis band adds to that: once you're turning, the full
turn continues until you're back under 9°.

**Idea 2: tapping (PWM, pulse-width modulation).** We can't press D
"halfway", but we can press it **half of the time**. Cut time into short
cycles, and in each cycle hold D for a fraction of it, called the **duty**:

```
 duty 25%:  D_______D_______D_______     a small turn
 duty 50%:  DDDD____DDDD____DDDD____     a medium turn
 duty 100%: DDDDDDDDDDDDDDDDDDDDDDDD     a full turn
            |-cycle-|
```

The kart can't react to every tap, so it **averages** them: 50% of the
time on gives about half the turn. That's how a dimmer dims an LED, and
how a motor speed controller works.

The duty grows with the angle:

```
 duty
 100% |                    ________
      |                  /
  50% |               /
      |            /
   0% |________/
      0°      5°     20°    35°        |angle|
           DEAD_ZONE        FULL_TURN
```

Below 5° (hand shake) there's no steering, and from 35° on it's a full
turn. In between it's a straight line.

**Idea 3: where are we in the cycle?** `now % CYCLE` is the time since
the current cycle started. Divide it by `CYCLE` to get the **phase**, from
0 to 1. While `phase < duty`, the key is down.

```
 CYCLE = 0.15 s, now = 10.33 s
 10.33 % 0.15 = 0.13 s into this cycle  ->  phase = 0.13 / 0.15 = 0.87
```

**The limits.** Your loop runs at about 30 FPS, so it can change a key only
about every 33 ms. A 0.15 s cycle is about 4.5 frames, so very small
duties are rough. The cycle length is a trade-off:
- too short: the loop and the game miss taps;
- too long: the kart wiggles left, straight, left.

0.15 s is a first guess: **tune it.**

Hysteresis isn't needed anymore. Near the dead zone the duty is close to
0%, so a shaky angle only makes tiny taps, not a full turn switching on
and off.

## 2. Part 1: new file `src/pwm.py`

```python
DEAD_ZONE = 5      # degrees: below this, no steering at all (hand shake)
FULL_TURN = 35     # degrees: from here on, hold the key all the time
CYCLE = 0.15       # seconds: one tap cycle (first guess, tune it)


def duty_for(angle):
    """0.0 to 1.0: how much of each cycle the steering key is held."""
    x = (abs(angle) - DEAD_ZONE) / (FULL_TURN - DEAD_ZONE)
    return min(max(x, 0.0), 1.0)     # clip: below the dead zone 0, above full turn 1
```

## 3. Part 2: YOUR piece, at the end of `pwm.py`

```python
def pwm_direction(angle, now):
    """"LEFT", "RIGHT" or "STRAIGHT" for this frame. now = time in seconds."""
```

Hints: get the duty, get the phase (Idea 3), then:
- if the phase is below the duty, return the side of the angle (positive = RIGHT);
- otherwise return "STRAIGHT".

Check it with `python src\check_pwm.py` until it says **All good!**

## 4. Part 3: the program

Copy `lesson6_drive.py` to `lesson7_drive.py`, then make 3 changes.

**a) With the imports:**
```python
from pwm import pwm_direction, duty_for
```

**b) Replace `direction = steer(angle, direction)` with:**
```python
            direction = pwm_direction(angle, now)
```

**c) Replace the `f"raw {raw:.0f}  smooth {angle:.0f}"` text with:**
```python
                f"raw {raw:.0f}  smooth {angle:.0f}  turn {duty_for(angle):.0%}",
```

`:.0%` turns 0.5 into `50%`. Keys stay as they are: `keys_for` and your
`Keyboard` already press and release on every change, so the taps
work without any other change.

## 5. Try it

1. In Notepad (P, click Notepad, fists, tilt a little right): you should see
   one `z`, then a new `d` about 6 times a second (one per cycle).
   Each tap of D is one new press.
2. In the game, drive a gentle curve. Then tune:
   - small tilts do nothing: lower `DEAD_ZONE`;
   - you must tilt very far for a sharp turn: lower `FULL_TURN`;
   - the kart wiggles: shorter `CYCLE`; small turns don't happen: longer `CYCLE`.
3. Write your final numbers in the comments, with the reason.

## 6. Check questions

1. With DEAD_ZONE 5, FULL_TURN 35 and CYCLE 0.15, you tilt 20°. What's the duty, and how many ms is D held in each cycle?
2. Why can't we use `CYCLE = 0.01`?
3. Why don't we need the hysteresis from Lesson 4 anymore?
4. What would a 1-second cycle feel like in the game?
