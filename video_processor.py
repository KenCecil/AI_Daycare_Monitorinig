import cv2
import os
import streamlit as st
from datetime import datetime

from detector import detect_safety, detect_emotion

OUTPUT_FOLDER = "outputs"

if not os.path.exists(OUTPUT_FOLDER):
    os.makedirs(OUTPUT_FOLDER)


def start_webcam(mode="safety"):

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    frame_count = 0

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        frame = cv2.resize(frame, (640, 480))

        frame_count += 1

        if frame_count % 2 != 0:
            continue

        snapshot_path = None

        if mode == "safety":

            output, zone_alert, inactivity_alert = detect_safety(
                frame,
                st.session_state.zone_x1,
                st.session_state.zone_y1,
                st.session_state.zone_x2,
                st.session_state.zone_y2
            )

            emotion_alert = False
            emotion_type = None

        else:

            output, emotion_alert, emotion_type = detect_emotion(frame)

            zone_alert = False
            inactivity_alert = False

        if zone_alert or inactivity_alert or emotion_alert:

            name = datetime.now().strftime("alert_%Y%m%d_%H%M%S.jpg")
            snapshot_path = os.path.join(OUTPUT_FOLDER, name)

            cv2.imwrite(snapshot_path, output)

        display = cv2.cvtColor(output, cv2.COLOR_BGR2RGB)

        cv2.waitKey(1)

        if mode == "safety":
            yield display, zone_alert, inactivity_alert, snapshot_path
        else:
            yield display, emotion_alert, emotion_type, snapshot_path

    cap.release()
