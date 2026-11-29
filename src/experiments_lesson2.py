# Lesson 2, experiment 1: what does MediaPipe give us for ONE image?
# Run from the smash-karts folder:  .venv\Scripts\python src\experiments_lesson2.py
import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_tasks
from mediapipe.tasks.python import vision

# 1. Load the model. IMAGE mode = one independent picture, so no timestamp.
options = vision.HandLandmarkerOptions(
    base_options=mp_tasks.BaseOptions(model_asset_path="models/hand_landmarker.task"),
    running_mode=vision.RunningMode.IMAGE,
    num_hands=2,
)
landmarker = vision.HandLandmarker.create_from_options(options)

# 2. Live preview, so you can place your hand. SPACE takes the picture.
cap = cv2.VideoCapture(0)
while True:
    ok, frame = cap.read()
    if not ok:
        raise SystemExit("Could not read from the webcam (is another app using it?)")
    cv2.imshow("Show your hand, then press SPACE", frame)
    if cv2.waitKey(1) & 0xFF == ord(" "):
        break
cap.release()
cv2.destroyAllWindows()

# 3. OpenCV gives BGR, MediaPipe wants RGB wrapped in its own Image type.
rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

# 4. Run the two networks (palm detector, then landmark model).
result = landmarker.detect(image)
landmarker.close()

# 5. Look at the answer. All three lists have one entry PER HAND.
print("hand_landmarks:      ", len(result.hand_landmarks), "hand(s)")
print("hand_world_landmarks:", len(result.hand_world_landmarks), "hand(s)")
print("handedness:          ", len(result.handedness), "hand(s)")

for i in range(len(result.hand_landmarks)):
    label = result.handedness[i][0]  # [0] = the best guess for hand i
    points = result.hand_landmarks[i]  # the 21 points of hand i
    world = result.hand_world_landmarks[i]  # the same 21 points, in metres

    print(
        f"\n--- hand {i}: {label.category_name} (score {label.score:.2f}), {len(points)} points"
    )
    for n in (0, 8):  # 0 = wrist, 8 = index fingertip
        p, w = points[n], world[n]
        print(f"point {n}: image  x={p.x:.3f} y={p.y:.3f} z={p.z:.3f}")
        print(f"         world  x={w.x:.3f} y={w.y:.3f} z={w.z:.3f}  (metres)")
