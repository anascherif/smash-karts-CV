# Lesson 1: mirrored webcam with FPS, a centre marker and a mouse-following angle.
# Keys: g = grayscale on/off, q = quit.
# Run from the smash-karts folder:  .venv\Scripts\python src\lesson1_webcam.py
import cv2
import time
import math

cap = cv2.VideoCapture(0)
prev_time = time.perf_counter()
is_gray = False  # Tracks whether grayscale mode is active
mouse_position = (0, 0)


def update_mouse_position(event, x, y, flags, param):
    global mouse_position
    if event == cv2.EVENT_MOUSEMOVE:
        mouse_position = (x, y)


cv2.namedWindow("Live Webcam")
cv2.setMouseCallback("Live Webcam", update_mouse_position)

while True:
    ok, frame = cap.read()
    if not ok:
        print("Error: Could not read frame from webcam.")
        break

    # 1. Flip horizontally
    frame = cv2.flip(frame, 1)

    # 2. Apply grayscale if toggled ON, then convert back to 3-channel BGR
    if is_gray:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        frame = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

    # 3. Draw the crosshair and the FPS (in colour, in both modes)
    h, w, _ = frame.shape
    cv2.drawMarker(frame, (w // 2, h // 2), (0, 0, 255), cv2.MARKER_CROSS, 20, 2)

    curr_time = time.perf_counter()
    dt = curr_time - prev_time
    prev_time = curr_time
    fps = 1.0 / dt if dt > 0 else 0

    cv2.putText(
        frame, f"FPS: {fps:.2f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2
    )
    p1 = (200, 240)
    p2 = mouse_position
    cv2.line(frame, p1, p2, (255, 0, 0), 2)
    angle = math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0]))
    cv2.putText(
        frame,
        f"angle: {angle:.2f}",
        (10, 70),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255, 0, 0),
        2,
    )

    cv2.imshow("Live Webcam", frame)

    # 4. Read keyboard ONCE per frame
    key = cv2.waitKey(1) & 0xFF
    if key == ord("g"):
        is_gray = not is_gray  # Flip True <-> False
    elif key == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
