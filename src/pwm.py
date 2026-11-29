DEAD_ZONE = 3  # degrees: below this, no steering at all (tuned in the game)
FULL_TURN = 35  # degrees: from here on, hold the key all the time
CYCLE = 0.15  # seconds: one tap cycle


def duty_for(angle):
    """0.0 to 1.0: how much of each cycle the steering key is held."""
    x = (abs(angle) - DEAD_ZONE) / (FULL_TURN - DEAD_ZONE)
    return min(max(x, 0.0), 1.0)  # clip: below the dead zone 0, above full turn 1


def pwm_direction(angle, now):
    """Return "LEFT", "RIGHT" or "STRAIGHT" for this frame. now = time in seconds."""
    duty = duty_for(angle)
    if duty == 0.0:
        return "STRAIGHT"
    cycle_pos = now % CYCLE
    if cycle_pos < duty * CYCLE:
        return "LEFT" if angle < 0 else "RIGHT"
    else:
        return "STRAIGHT"
