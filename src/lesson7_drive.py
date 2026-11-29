# Lesson 7: the final controller, with smooth steering by tapping the keys (PWM).
# Keys: p = keys on (3 s countdown) / off, g = grayscale on/off, Esc = quit.
# Run from the smash-karts folder:  .venv\Scripts\python src\lesson7_drive.py
import cv2
import time
import math
import mediapipe as mp
from mediapipe.tasks import python as mp_tasks
from mediapipe.tasks.python import vision
from gestures import curl_ratio, classify
from steering import Smoother, wheel_angle
from mouth import (
    mouth_ratio,
    ShotDetector,
    UPPER_LIP,
    LOWER_LIP,
    LEFT_CORNER,
    RIGHT_CORNER,
)
from keys import Keyboard, keys_for
from pwm import pwm_direction, duty_for

WRIST = 0
TIPS = (4, 8, 12, 16, 20)
BONES = vision.HandLandmarksConnections.HAND_CONNECTIONS
REAL_HAND = {"Left": "Right", "Right": "Left"}


def to_pixels(landmark, width, height):
    return int(landmark.x * width), int(landmark.y * height)


options = vision.HandLandmarkerOptions(
    base_options=mp_tasks.BaseOptions(model_asset_path="models/hand_landmarker.task"),
    running_mode=vision.RunningMode.VIDEO,
    num_hands=2,
)
landmarker = vision.HandLandmarker.create_from_options(options)
face_options = vision.FaceLandmarkerOptions(
    base_options=mp_tasks.BaseOptions(model_asset_path="models/face_landmarker.task"),
    running_mode=vision.RunningMode.VIDEO,
    num_faces=1,
    output_face_blendshapes=True,  # also give us the 52 scores like jawOpen
)
face_landmarker = vision.FaceLandmarker.create_from_options(face_options)

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise SystemExit("Cannot open camera")
is_gray = False
start_time = time.perf_counter()
prev_time = start_time
timestamp_ms = -1
states = []  # last answer for each hand, from left to right on screen
angle_smoother = Smoother(0.5)  # steering: must react fast
time_smoother = Smoother(0.1)  # seconds per frame, for the FPS text: can be slow
direction = "STRAIGHT"
shot = ShotDetector()
flash_until = 0.0  # time until which "SHOOT!" stays on screen
keyboard = Keyboard()
armed_at = None  # None = keys OFF. Otherwise: the time when keys turn ON
WINDOW = "Smash Karts controller"
cv2.namedWindow(WINDOW)
cv2.setWindowProperty(WINDOW, cv2.WND_PROP_TOPMOST, 1)  # stay visible on top of Chrome


try:
    while True:
        ok, frame = cap.read()
        if not ok:
            print("ERROR: empty camera frame.")
            break
        frame = cv2.flip(frame, 1)
        h, w = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        now = time.perf_counter()
        timestamp_ms = max(timestamp_ms + 1, int((now - start_time) * 1000))
        result = landmarker.detect_for_video(image, timestamp_ms)
        # Same image, same timestamp: each model keeps its own time line.
        face_result = face_landmarker.detect_for_video(image, timestamp_ms)

        if is_gray:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            frame = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        count = len(result.hand_landmarks)
        if len(states) != count:  # a hand appeared or left: forget the past
            states = ["?"] * count

        # MediaPipe gives hands in any order. Sort them left to right on screen.
        order = sorted(range(count), key=lambda i: result.hand_landmarks[i][WRIST].x)

        wrists = []
        for slot, i in enumerate(order):  # slot 0 = leftmost hand
            hand = result.hand_landmarks[i]
            ratio = curl_ratio(result.hand_world_landmarks[i])
            states[slot] = classify(ratio, states[slot])

            points = [to_pixels(lm, w, h) for lm in hand]
            wrists.append(points[WRIST])
            for bone in BONES:
                cv2.line(
                    frame, points[bone.start], points[bone.end], (255, 255, 255), 2
                )
            for n, point in enumerate(points):
                color = (0, 255, 0) if n in TIPS else (0, 0, 255)
                cv2.circle(frame, point, 5, color, -1)
                cv2.putText(
                    frame,
                    str(n),
                    (point[0] + 6, point[1] - 6),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.4,
                    (255, 255, 255),
                    1,
                )
            guess = result.handedness[i][0]
            text = f"{REAL_HAND[guess.category_name]} {states[slot]} {ratio:.2f}"
            x, y = points[WRIST]
            cv2.putText(
                frame,
                text,
                (x - 40, y + 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2,
            )
        if len(wrists) == 2:
            p1, p2 = wrists  # already left to right, thanks to `order`
            raw = wheel_angle(p1, p2)
            angle = angle_smoother.update(raw)
            direction = pwm_direction(angle, now)

            # Draw the wheel: its centre is the middle point between the wrists.
            center = ((p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2)
            radius = int(math.dist(p1, p2) / 2)
            cv2.circle(frame, center, radius, (255, 0, 0), 3)
            cv2.line(frame, p1, p2, (255, 0, 0), 3)
            cv2.putText(
                frame,
                f"raw {raw:.0f}  smooth {angle:.0f}  turn {duty_for(angle):.0%}",
                (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 0, 0),
                2,
            )
        else:
            angle_smoother.reset()  # an old angle must not leak into the next turn
            direction = "STRAIGHT"
        if face_result.face_landmarks:
            face = face_result.face_landmarks[0]
            mar = mouth_ratio(face, w, h)
            scores = {c.category_name: c.score for c in face_result.face_blendshapes[0]}
            if shot.update(mar):
                flash_until = now + 0.3  # keep "SHOOT!" visible for 0.3 s
            for i in (UPPER_LIP, LOWER_LIP, LEFT_CORNER, RIGHT_CORNER):
                cv2.circle(frame, to_pixels(face[i], w, h), 3, (255, 0, 255), -1)
            cv2.putText(
                frame,
                f"MAR {mar:.2f}  jawOpen {scores['jawOpen']:.2f}",
                (10, 150),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 0, 255),
                2,
            )
        else:
            shot.update(0.0)  # no face: count it as a closed mouth

        if now < flash_until:
            cv2.putText(
                frame,
                "SHOOT!",
                (w // 2 - 100, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                2,
                (0, 0, 255),
                4,
            )
        if states == ["FIST", "FIST"]:
            command = "FORWARD"
        elif states == ["PALM", "PALM"]:
            command = "REVERSE"
        else:
            command = "STOP"  # one hand, mixed hands, or unsure: be safe
        cv2.putText(
            frame,
            f"{command} {direction}",
            (10, 110),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 255),
            2,
        )
        shooting = now < flash_until  # hold Space while "SHOOT!" is on screen
        live = armed_at is not None and now >= armed_at
        if live:
            keyboard.update(
                keys_for(command=command, direction=direction, shooting=shooting)
            )
        else:
            keyboard.release_all()

        if armed_at is None:
            status, color = "KEYS OFF - press P", (0, 0, 255)
        elif not live:
            status, color = f"click the game! {math.ceil(armed_at - now)}", (
                0,
                165,
                255,
            )
        else:
            status, color = "KEYS ON: " + " ".join(sorted(keyboard.down)), (0, 255, 0)
        cv2.putText(
            frame, status, (10, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2
        )

        seconds = time_smoother.update(now - prev_time)  # smooth the TIME, not the FPS
        fps = 1.0 / seconds if seconds > 0 else 0.0

        prev_time = now
        cv2.putText(
            frame,
            f"FPS: {fps:.2f}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2,
        )
        cv2.imshow(WINDOW, frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("g"):
            is_gray = not is_gray
        elif key == 27:  # ESC
            break
        elif key == ord("p"):
            if armed_at is None:
                armed_at = now + 3.0  # 3 seconds to click on the game
            else:
                armed_at = None  # keys OFF: released on the next frame


finally:
    keyboard.release_all()  # FIRST: a crash must never leave W held down

    landmarker.close()
    face_landmarker.close()

    cap.release()
    cv2.destroyAllWindows()
