import sqlite3
from datetime import datetime

DB_PATH = "parking.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create occupancy log table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS occupancy_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            camera_id INTEGER NOT NULL,
            total_spaces INTEGER NOT NULL,
            occupied_spaces INTEGER NOT NULL,
            available_spaces INTEGER NOT NULL
        )
    """)
    
    conn.commit()
    conn.close()

def log_occupancy(camera_id, total_spaces, occupied_spaces, available_spaces):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute("""
        INSERT INTO occupancy_log (timestamp, camera_id, total_spaces, occupied_spaces, available_spaces)
        VALUES (?, ?, ?, ?, ?)
    """, (timestamp, camera_id, total_spaces, occupied_spaces, available_spaces))
    
    conn.commit()
    conn.close()

def get_latest_stats():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Get latest entry for each camera
    cursor.execute("""
        SELECT camera_id, total_spaces, occupied_spaces, available_spaces, timestamp
        FROM occupancy_log
        WHERE id IN (
            SELECT MAX(id)
            FROM occupancy_log
            GROUP BY camera_id
        )
    """)
    rows = cursor.fetchall()
    conn.close()
    
    stats = {}
    for row in rows:
        stats[str(row[0])] = {
            "total": row[1],
            "occupied": row[2],
            "available": row[3],
            "timestamp": row[4]
        }
    return stats

def get_history(limit=20):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Fetch recent history grouped by camera
    cursor.execute("""
        SELECT timestamp, camera_id, occupied_spaces, available_spaces
        FROM occupancy_log
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    
    # Return in chronological order
    return rows[::-1]

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
