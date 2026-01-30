import sqlite3
from datetime import date

DB_NAME = "daycare.db"


def create_database():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Children Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS children (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            age INTEGER,
            guardian_contact TEXT
        )
    """)

    # Attendance Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            date TEXT,
            time TEXT,
            status TEXT
        )
    """)

    # Alerts Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alert_type TEXT,
            time TEXT,
            date TEXT,
            image_path TEXT
        )
    """)

    conn.commit()
    conn.close()


# ---------- CHILD FUNCTIONS ----------

def add_child(name, age, contact):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO children (name, age, guardian_contact)
            VALUES (?, ?, ?)
        """, (name, age, contact))

        conn.commit()
    except:
        pass

    conn.close()


def get_all_children():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM children")

    data = cursor.fetchall()
    conn.close()

    return [row[0] for row in data]


# ---------- ATTENDANCE ----------

def save_attendance(name, time, status):

    today = date.today().strftime("%Y-%m-%d")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id FROM attendance WHERE name=? AND date=?
    """, (name, today))

    record = cursor.fetchone()

    if record:
        cursor.execute("""
            UPDATE attendance SET time=?, status=? WHERE id=?
        """, (time, status, record[0]))

    else:
        cursor.execute("""
            INSERT INTO attendance (name, date, time, status)
            VALUES (?, ?, ?, ?)
        """, (name, today, time, status))

    conn.commit()
    conn.close()


def get_today_attendance():

    today = date.today().strftime("%Y-%m-%d")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name, time, status FROM attendance WHERE date=?
    """, (today,))

    data = cursor.fetchall()
    conn.close()

    return data


# ---------- ALERTS ----------

def save_alert(alert_type, time, image_path):

    today = date.today().strftime("%Y-%m-%d")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO alerts (alert_type, time, date, image_path)
        VALUES (?, ?, ?, ?)
    """, (alert_type, time, today, image_path))

    conn.commit()
    conn.close()


def get_all_alerts():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT alert_type, time, date, image_path
        FROM alerts ORDER BY id DESC
    """)

    data = cursor.fetchall()
    conn.close()

    return data


def get_alert_count():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM alerts")

    count = cursor.fetchone()[0]
    conn.close()

    return count


if __name__ == "__main__":
    create_database()
    print("Database Ready")
