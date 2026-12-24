from collections import deque
import math
import os
import time
import cv2
import mediapipe as mp
import pyautogui
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

pyautogui.PAUSE = 0
pyautogui.MINIMUM_DURATION = 0
pyautogui.MINIMUM_SLEEP = 0

MODEL_PATH = os.path.join(os.path.dirname(__file__), "hand_landmarker.task")
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError("Missing hand_landmarker.task in subway_surfers folder.")

options = vision.HandLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=vision.RunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.6,
    min_hand_presence_confidence=0.5,
    min_tracking_confidence=0.5,
)

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 60)

start_time = time.monotonic()
last_timestamp_ms = -1

trail = deque(maxlen=12)
last_swipe_time = 0.0
last_hover_time = 0.0
last_pause_time = 0.0
last_label = "READY"

SWIPE_COOLDOWN = 0.22
WINDOW_SEC = 0.28
MIN_SWIPE_PX = 60
AXIS_DOMINANCE = 1.25
DOWN_BIAS = 0.80

PINCH_COOLDOWN = 1.2
PINCH_RATIO = 0.28          # normalized by hand scale (wrist 0 -> middle MCP 9)
PAUSE_COOLDOWN = 1.5


def dist(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def is_peace_sign(lm):
    index_up = lm[8].y < lm[6].y
    middle_up = lm[12].y < lm[10].y
    ring_down = lm[16].y > lm[14].y
    pinky_down = lm[20].y > lm[18].y
    return index_up and middle_up and ring_down and pinky_down


with vision.HandLandmarker.create_from_options(options) as landmarker:
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        timestamp_ms = int((time.monotonic() - start_time) * 1000)
        if timestamp_ms <= last_timestamp_ms:
            timestamp_ms = last_timestamp_ms + 1
        last_timestamp_ms = timestamp_ms

        result = landmarker.detect_for_video(mp_image, timestamp_ms)
        now = time.monotonic()

        if result.hand_landmarks:
            lm = result.hand_landmarks[0]
            tip = lm[8]
            cx, cy = int(tip.x * w), int(tip.y * h)
            trail.append((cx, cy, now))

            # Neon fading finger trail
            pts = list(trail)
            for i in range(1, len(pts)):
                t = i / len(pts)
                color = (int(255 * (1 - t)), 255, int(255 * t))
                thickness = max(2, int(t * 8))
                cv2.line(frame, (pts[i - 1][0], pts[i - 1][1]), (pts[i][0], pts[i][1]), color, thickness)
            cv2.circle(frame, (cx, cy), 8, (255, 255, 255), -1)

            # 1) Pause check (peace sign)
            if is_peace_sign(lm) and (now - last_pause_time) > PAUSE_COOLDOWN:
                pyautogui.press("p")
                last_label = "PAUSE"
                last_pause_time = now
                trail.clear()
                print(last_label)
            else:
                # 2) Hoverboard check (thumb-index pinch)
                palm_scale = max(dist(lm[0], lm[9]), 1e-5)
                pinch_dist = dist(lm[4], lm[8]) / palm_scale
                if pinch_dist < PINCH_RATIO and (now - last_hover_time) > PINCH_COOLDOWN:
                    pyautogui.press("space")
                    last_label = "HOVERBOARD"
                    last_hover_time = now
                    trail.clear()
                    print(last_label)
                else:
                    # 3) Swipe detection over sliding window
                    anchor = None
                    for px, py, pt in trail:
                        if now - pt <= WINDOW_SEC:
                            anchor = (px, py)
                            break

                    if anchor is not None and (now - last_swipe_time) > SWIPE_COOLDOWN:
                        dx = cx - anchor[0]
                        dy = cy - anchor[1]
                        adx, ady = abs(dx), abs(dy)
                        effective_ady = ady / DOWN_BIAS if dy > 0 else ady

                        triggered = None
                        if adx > MIN_SWIPE_PX and adx > effective_ady * AXIS_DOMINANCE:
                            triggered = ("right", "RIGHT") if dx > 0 else ("left", "LEFT")
                        elif ady > MIN_SWIPE_PX and effective_ady > adx * AXIS_DOMINANCE:
                            triggered = ("up", "UP (JUMP)") if dy < 0 else ("down", "DOWN (ROLL)")

                        if triggered:
                            key, label = triggered
                            pyautogui.press(key)
                            last_label = label
                            last_swipe_time = now
                            trail.clear()
                            trail.append((cx, cy, now))
                            print(label)
        else:
            trail.clear()

        cv2.putText(
            frame, f"Move: {last_label}", (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2
        )
        cv2.imshow("Subway Surfers CV Controller", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

cap.release()
cv2.destroyAllWindows()
