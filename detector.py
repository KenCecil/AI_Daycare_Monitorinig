from ultralytics import YOLO
from deepface import DeepFace
import cv2
import time
import math

model = YOLO("yolov8n.pt")

INACTIVITY_TIME_LIMIT = 15
MOVEMENT_THRESHOLD = 15

last_position = None
last_move_time = time.time()


# -------- SAFETY PIPELINE --------

def detect_safety(frame, zx1, zy1, zx2, zy2):

    global last_position, last_move_time

    results = model(frame, conf=0.5)
    annotated = results[0].plot()

    zone_alert = False
    inactivity_alert = False

    # Draw danger zone
    cv2.rectangle(annotated, (zx1, zy1), (zx2, zy2), (0, 0, 255), 2)
    cv2.putText(annotated, "RESTRICTED ZONE", (zx1+5, zy1+20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

    for box in results[0].boxes:

        if int(box.cls[0]) == 0:

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2

            if zx1 < cx < zx2 and zy1 < cy < zy2:
                zone_alert = True

            current_pos = (cx, cy)

            if last_position:

                dist = math.dist(current_pos, last_position)

                if dist > MOVEMENT_THRESHOLD:
                    last_move_time = time.time()
                else:
                    if time.time() - last_move_time > INACTIVITY_TIME_LIMIT:
                        inactivity_alert = True

            last_position = current_pos

    annotated = cv2.cvtColor(annotated, cv2.COLOR_RGB2BGR)

    return annotated, zone_alert, inactivity_alert


# -------- EMOTION PIPELINE --------

def detect_emotion(frame):

    emotion_alert = False
    emotion_type = None

    try:
        analysis = DeepFace.analyze(
            frame,
            actions=['emotion'],
            enforce_detection=False,
            detector_backend='opencv',
            prog_bar=False
        )

        dominant = analysis[0]['dominant_emotion']

        cv2.putText(frame, dominant.upper(), (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        if dominant in ["angry", "sad"]:
            emotion_alert = True
            emotion_type = dominant

    except:
        pass

    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

    return frame, emotion_alert, emotion_type
