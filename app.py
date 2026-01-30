import streamlit as st
import time
import os
from datetime import datetime

from video_processor import start_webcam
from database import (
    save_attendance,
    get_today_attendance,
    save_alert,
    get_all_alerts,
    get_alert_count,
    add_child,
    get_all_children
)

from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors


# -------- PDF FUNCTION --------

def generate_attendance_pdf(data):

    file_name = "Daily_Attendance_Report.pdf"

    pdf = SimpleDocTemplate(file_name, pagesize=A4)

    table_data = [["Name", "Time", "Status"]]

    for row in data:
        table_data.append(list(row))

    table = Table(table_data)

    style = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("ALIGN", (0, 0), (-1, -1), "CENTER")
    ])

    table.setStyle(style)
    pdf.build([table])

    return file_name


# -------- UI SETUP --------

st.set_page_config(page_title="Smart Daycare System", layout="wide")
st.title("Smart Daycare Monitoring System")

if "zone_x1" not in st.session_state:
    st.session_state.zone_x1 = 0
    st.session_state.zone_y1 = 0
    st.session_state.zone_x2 = 250
    st.session_state.zone_y2 = 250

if "last_alert_time" not in st.session_state:
    st.session_state.last_alert_time = 0

ALERT_COOLDOWN = 10


menu = st.sidebar.radio(
    "Menu",
    ["Dashboard", "Safety Monitoring", "Emotion Monitoring",
     "Attendance", "Alerts & Logs", "Settings"]
)


# -------- DASHBOARD --------

if menu == "Dashboard":

    col1, col2, col3 = st.columns(3)

    col1.metric("System", "Running")
    col2.metric("AI Engine", "Active")
    col3.metric("Total Alerts", get_alert_count())


# -------- SAFETY --------

elif menu == "Safety Monitoring":

    start_btn = st.button("Start Safety Camera")

    if start_btn:

        frame_box = st.image([])

        for frame, zone_alert, inactivity_alert, snapshot_path in start_webcam("safety"):

            frame_box.image(frame)

            now = time.time()

            if zone_alert and now - st.session_state.last_alert_time > ALERT_COOLDOWN:
                save_alert("Restricted Zone Entry",
                           datetime.now().strftime("%H:%M:%S"),
                           snapshot_path)
                st.session_state.last_alert_time = now

            if inactivity_alert and now - st.session_state.last_alert_time > ALERT_COOLDOWN:
                save_alert("Inactivity Detected",
                           datetime.now().strftime("%H:%M:%S"),
                           snapshot_path)
                st.session_state.last_alert_time = now


# -------- EMOTION --------

elif menu == "Emotion Monitoring":

    start_btn = st.button("Start Emotion Camera")

    if start_btn:

        frame_box = st.image([])

        for frame, emotion_alert, emotion_type, snapshot_path in start_webcam("emotion"):

            frame_box.image(frame)

            now = time.time()

            if emotion_alert and now - st.session_state.last_alert_time > ALERT_COOLDOWN:
                save_alert(f"Emotion - {emotion_type}",
                           datetime.now().strftime("%H:%M:%S"),
                           snapshot_path)
                st.session_state.last_alert_time = now


# -------- ATTENDANCE --------

elif menu == "Attendance":

    data = get_today_attendance()

    st.subheader("Today Attendance")

    if data:
        st.table(data)
    else:
        st.info("No attendance recorded")

    st.subheader("Mark Attendance")

    children = get_all_children()

    if not children:
        st.warning("No children registered")

    child = st.selectbox("Select Child", children)
    status = st.radio("Status", ["Present", "Absent"])

    if st.button("Save Attendance"):

        time_now = datetime.now().strftime("%I:%M %p")
        if status == "Absent":
            time_now = "-"

        save_attendance(child, time_now, status)
        st.success("Attendance Saved")
        st.rerun()

    st.subheader("Export Attendance")

    if data and st.button("Generate PDF"):

        pdf = generate_attendance_pdf(data)

        with open(pdf, "rb") as f:
            st.download_button("Download PDF", f,
                               file_name="Daily_Attendance_Report.pdf",
                               mime="application/pdf")


# -------- REGISTER CHILD --------

    st.subheader("Register New Child")

    name = st.text_input("Child Name")
    age = st.number_input("Age", min_value=1, max_value=10)
    contact = st.text_input("Guardian Contact Number")

    if st.button("Register Child"):

        if name and contact:
            add_child(name, age, contact)
            st.success("Child Registered Successfully")
            st.rerun()
        else:
            st.error("Fill all fields")


# -------- ALERT LOGS --------

elif menu == "Alerts & Logs":

    alerts = get_all_alerts()

    if not alerts:
        st.info("No alerts yet")

    for a in alerts:

        st.error(f"{a[0]} at {a[1]} | {a[2]}")

        if a[3] and os.path.exists(a[3]):
            st.image(a[3], width=300)


# -------- SETTINGS --------

elif menu == "Settings":

    st.subheader("Danger Zone Settings")

    st.session_state.zone_x1 = st.slider("Left", 0, 640, st.session_state.zone_x1)
    st.session_state.zone_y1 = st.slider("Top", 0, 480, st.session_state.zone_y1)

    st.session_state.zone_x2 = st.slider("Right", 0, 640, st.session_state.zone_x2)
    st.session_state.zone_y2 = st.slider("Bottom", 0, 480, st.session_state.zone_y2)

    st.success("Zone Updated")
