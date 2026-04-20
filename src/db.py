import sqlite3

def init_db():
    conn = sqlite3.connect("traffic.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS violations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        time TEXT,
        lat REAL,
        lon REAL,
        heading REAL,
        road REAL,
        angle_diff REAL
    )
    """)

    conn.commit()
    conn.close()


def insert_violation(data):
    conn = sqlite3.connect("traffic.db")
    c = conn.cursor()

    c.execute("""
    INSERT INTO violations (time, lat, lon, heading, road, angle_diff)
    VALUES (?, ?, ?, ?, ?, ?)
    """, data)

    conn.commit()
    conn.close()