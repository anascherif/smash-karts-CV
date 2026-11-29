# Lesson 1, experiment: one webcam frame is a NumPy array.
# Run from the smash-karts folder:  .venv\Scripts\python src\experiments_lesson1.py
import cv2

cap = cv2.VideoCapture(0)
ok, frame = cap.read()
cap.release()
print(ok, frame.shape)  # (height, width, 3 colour channels)
print(frame.dtype)  # uint8: every value is 0..255

cv2.imshow("test", frame)
cv2.waitKey(0)
cv2.destroyAllWindows()

cv2.imshow("test", frame[:, :, 2])  # channel 2 = red (OpenCV is BGR)
cv2.waitKey(0)
cv2.destroyAllWindows()
