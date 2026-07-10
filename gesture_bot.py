"""
Gesture-Controlled Robot Car — Vision + MQTT Publisher
--------------------------------------------------------
Captures webcam frames, detects hand landmarks using MediaPipe's
Hand Landmarker, counts extended fingers, and publishes the
corresponding drive command over MQTT to the bot's ESP32.

Gesture mapping:
    1 finger  -> forward
    2 fingers -> right
    3 fingers -> left
    4 fingers -> reverse
    fist (0)  -> stop

Author: Iniyan
"""

import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import paho.mqtt.client as mqtt
import time

# ---- MQTT config ----
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC = "gesturebot/command"

client = mqtt.Client()
client.connect(MQTT_BROKER, MQTT_PORT, 60)
client.loop_start()

# ---- MediaPipe setup ----
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = vision.HandLandmarker
HandLandmarkerOptions = vision.HandLandmarkerOptions
VisionRunningMode = vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='hand_landmarker.task'),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.6,
    min_tracking_confidence=0.5
)
landmarker = HandLandmarker.create_from_options(options)


def count_fingers(hand_landmarks, handedness_label):
    """Counts extended fingers from hand landmark positions."""
    fingers = []

    # Thumb: compare x-coordinates (mirror-aware)
    if handedness_label == "Right":
        fingers.append(1 if hand_landmarks[4].x < hand_landmarks[3].x else 0)
    else:
        fingers.append(1 if hand_landmarks[4].x > hand_landmarks[3].x else 0)

    # Other 4 fingers: tip above pip joint = extended
    for tip_id in [8, 12, 16, 20]:
        fingers.append(1 if hand_landmarks[tip_id].y < hand_landmarks[tip_id - 2].y else 0)

    return sum(fingers)


GESTURE_MAP = {
    1: "forward",
    2: "right",
    3: "left",
    4: "reverse",
    0: "stop"
}

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
last_command = None
last_sent_time = 0
COOLDOWN = 0.5  # seconds between repeated publishes

frame_timestamp_ms = 0

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

    frame_timestamp_ms += 33
    result = landmarker.detect_for_video(mp_image, frame_timestamp_ms)

    command = "stop"

    if result.hand_landmarks:
        hand_landmarks = result.hand_landmarks[0]
        handedness = result.handedness[0][0].category_name
        finger_count = count_fingers(hand_landmarks, handedness)
        command = GESTURE_MAP.get(finger_count, "stop")

        cv2.putText(frame, f"Fingers: {finger_count}", (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.putText(frame, f"Command: {command}", (10, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

    # Publish only on change or after cooldown
    now = time.time()
    if command != last_command or (now - last_sent_time) > COOLDOWN:
        client.publish(MQTT_TOPIC, command)
        last_command = command
        last_sent_time = now

    cv2.imshow("Gesture Bot Control", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
client.loop_stop()
client.disconnect()
