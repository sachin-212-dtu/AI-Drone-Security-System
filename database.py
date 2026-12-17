
import sqlite3
import json

from config import DATABASE_NAME


# Create database connection
def get_connection():

    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# Create database tables
def initialize_database():

    conn = get_connection()

    try:

        conn.executescript("""
        CREATE TABLE IF NOT EXISTS frames (
            frame_id INTEGER PRIMARY KEY,
            timestamp TEXT NOT NULL,
            location TEXT,
            latitude REAL,
            longitude REAL,
            altitude REAL,
            battery INTEGER,
            description TEXT,
            hazards TEXT,
            analysis_status TEXT
        );

        CREATE TABLE IF NOT EXISTS objects (
            object_id INTEGER PRIMARY KEY AUTOINCREMENT,
            frame_id INTEGER NOT NULL,
            object_type TEXT,
            subtype TEXT,
            color TEXT,
            identity TEXT,
            activity TEXT,
            FOREIGN KEY (frame_id)
                REFERENCES frames(frame_id)
        );

        CREATE TABLE IF NOT EXISTS alerts (
            alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
            frame_id INTEGER NOT NULL,
            alert_type TEXT,
            severity TEXT,
            message TEXT,
            recommendation TEXT,
            FOREIGN KEY (frame_id)
                REFERENCES frames(frame_id),
            UNIQUE(frame_id, alert_type)
        );

        CREATE INDEX IF NOT EXISTS idx_timestamp
        ON frames(timestamp);

        CREATE INDEX IF NOT EXISTS idx_object_type
        ON objects(object_type);

        CREATE INDEX IF NOT EXISTS idx_subtype
        ON objects(subtype);

        CREATE INDEX IF NOT EXISTS idx_identity
        ON objects(identity);

        CREATE INDEX IF NOT EXISTS idx_object_frame
        ON objects(frame_id);
        """)

        conn.commit()

    finally:
        conn.close()


# Store analysed frame and its objects
def save_frame(frame):

    conn = get_connection()

    try:

        with conn:

            conn.execute("""
                INSERT INTO frames (
                    frame_id, timestamp, location,
                    latitude, longitude, altitude,
                    battery, description, hazards,
                    analysis_status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(frame_id) DO UPDATE SET
                    timestamp = excluded.timestamp,
                    location = excluded.location,
                    latitude = excluded.latitude,
                    longitude = excluded.longitude,
                    altitude = excluded.altitude,
                    battery = excluded.battery,
                    description = excluded.description,
                    hazards = excluded.hazards,
                    analysis_status = excluded.analysis_status
            """, (
                frame["frame_id"],
                frame["timestamp"],
                frame["location"],
                frame["latitude"],
                frame["longitude"],
                frame["altitude"],
                frame["battery"],
                frame["description"],
                json.dumps(frame.get("hazards", [])),
                frame.get("analysis_status", "unknown")
            ))

            # Prevent duplicate object records
            conn.execute(
                "DELETE FROM objects WHERE frame_id = ?",
                (frame["frame_id"],)
            )

            for obj in frame.get("objects", []):

                conn.execute("""
                    INSERT INTO objects (
                        frame_id, object_type, subtype,
                        color, identity, activity
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    frame["frame_id"],
                    obj["object_type"],
                    obj["subtype"],
                    obj["color"],
                    obj["identity"],
                    obj["activity"]
                ))

    finally:
        conn.close()


# Helper function for reading records
def fetch_records(query, params=()):

    conn = get_connection()

    try:

        rows = conn.execute(query, params).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


# Retrieve all indexed frames
def get_all_frames():

    return fetch_records("""
        SELECT * FROM frames
        ORDER BY timestamp
    """)


# Retrieve all detected objects with context
def get_all_objects():

    return fetch_records("""
        SELECT objects.*, frames.timestamp,
               frames.location
        FROM objects
        JOIN frames
        ON objects.frame_id = frames.frame_id
        ORDER BY frames.timestamp
    """)


# Search objects by category, subtype or identity
def search_by_object(keyword):

    pattern = f"%{keyword}%"

    return fetch_records("""
        SELECT objects.*, frames.timestamp,
               frames.location, frames.description
        FROM objects
        JOIN frames
        ON objects.frame_id = frames.frame_id
        WHERE objects.object_type LIKE ?
           OR objects.subtype LIKE ?
           OR objects.identity LIKE ?
           OR objects.color LIKE ?
        ORDER BY frames.timestamp
    """, (pattern, pattern, pattern, pattern))


# Search frames within a time range
def search_by_time(start_time, end_time):

    return fetch_records("""
        SELECT * FROM frames
        WHERE timestamp BETWEEN ? AND ?
        ORDER BY timestamp
    """, (start_time, end_time))


# Store a generated security alert
def save_alert(alert):

    conn = get_connection()

    try:

        with conn:

            conn.execute("""
                INSERT OR IGNORE INTO alerts (
                    frame_id, alert_type, severity,
                    message, recommendation
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                alert["frame_id"],
                alert["alert_type"],
                alert["severity"],
                alert["message"],
                alert["recommendation"]
            ))

    finally:
        conn.close()


# Retrieve all security alerts
def get_all_alerts():

    return fetch_records("""
        SELECT alerts.*, frames.timestamp,
               frames.location
        FROM alerts
        JOIN frames
        ON alerts.frame_id = frames.frame_id
        ORDER BY frames.timestamp
    """)


# Reset simulation records
def reset_database():

    conn = get_connection()

    try:

        with conn:

            conn.execute("DELETE FROM alerts")
            conn.execute("DELETE FROM objects")
            conn.execute("DELETE FROM frames")

    finally:
        conn.close()


# Test database functionality
if __name__ == "__main__":

    from simulator import generate_frames

    initialize_database()

    print("Database initialized successfully.")

    frame = generate_frames()[0]

    # Mock detector output for database testing
    # No API request is required
    frame["objects"] = [
        {
            "object_type": "vehicle",
            "subtype": "truck",
            "color": "blue",
            "identity": "Ford F150",
            "activity": "entering"
        }
    ]

    frame["hazards"] = []
    frame["analysis_status"] = "mock_test"

    save_frame(frame)

    print("\nFrame saved successfully.")

    print("\nAll indexed frames:")
    print(json.dumps(get_all_frames(), indent=4))

    print("\nTruck search results:")
    print(json.dumps(search_by_object("truck"), indent=4))

    print("\nTime search results:")
    print(json.dumps(search_by_time(
        "2026-12-16T09:00:00",
        "2026-12-16T10:00:00"
    ), indent=4))
