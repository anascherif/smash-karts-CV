import pydirectinput

pydirectinput.PAUSE = 0  # default: sleep 0.1 s after EVERY key. Would kill our FPS.
# Its corner stop would also block our key RELEASES, so we use our own stops.
pydirectinput.FAILSAFE = False

# pydirectinput names keys by their QWERTY position (scan codes, not letters).
# On my AZERTY keyboard "w" is the Z key and "a" is the Q key.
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
    if command != "STOP":  # steer only while driving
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
        self.press = press  # function that pushes a key down
        self.release = release  # function that lets a key go
        self.down = set()  # keys we are holding right now

    def release_all(self):
        """Let go of everything. Called when keys are OFF and when the program ends."""
        for key in self.down:
            self.release(key)
        self.down = set()

    def update(self, wanted):
        """Press and release keys so that exactly `wanted` is down."""
        for key in self.down - wanted:  # keys that are down but shouldn't be
            self.release(key)
        for key in wanted - self.down:  # keys that should be down but aren't
            self.press(key)
        self.down = set(wanted)
