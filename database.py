import sqlite3
import time

DB = "traffic.db"


# -----------------------------
# CREATE DATABASE
# -----------------------------
def create_database():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS traffic_data(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_count INTEGER,
            timestamp TEXT
        )
    """)

    conn.commit()
    conn.close()


# -----------------------------
# SAVE RESULT
# -----------------------------
def save_result(count):

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    current_time = time.strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO traffic_data(vehicle_count,timestamp)
        VALUES(?,?)
    """,(count,current_time))

    conn.commit()
    conn.close()


# -----------------------------
# GET ALL DATA
# -----------------------------
def get_all_data():

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
        id,
        vehicle_count,
        timestamp
        FROM traffic_data
        ORDER BY id DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return data


# -----------------------------
# TOTAL VEHICLES
# -----------------------------
def get_total_vehicle():

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT SUM(vehicle_count)
        FROM traffic_data
    """)

    total = cursor.fetchone()[0]

    conn.close()

    if total is None:
        total = 0

    return total