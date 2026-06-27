"""
SQLite database layer for Vehicle Detection System.
"""

import sqlite3
import os
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "detections.db"


def get_connection() -> sqlite3.Connection:
    os.makedirs(DB_PATH.parent, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Create tables if they do not exist."""
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS detection_sessions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            source_type TEXT    NOT NULL,          -- 'video' | 'camera'
            source_name TEXT,
            started_at  TEXT    NOT NULL,
            ended_at    TEXT,
            total_frames INTEGER DEFAULT 0,
            fps         REAL    DEFAULT 0.0
        );

        CREATE TABLE IF NOT EXISTS detections (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id    INTEGER REFERENCES detection_sessions(id),
            frame_number  INTEGER NOT NULL,
            timestamp_ms  REAL    NOT NULL,
            track_id      INTEGER,
            vehicle_class TEXT    NOT NULL,
            confidence    REAL    NOT NULL,
            bbox_x1       REAL, bbox_y1 REAL,
            bbox_x2       REAL, bbox_y2 REAL,
            created_at    TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS hourly_stats (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            hour_bucket   TEXT    NOT NULL,        -- 'YYYY-MM-DD HH'
            vehicle_class TEXT    NOT NULL,
            count         INTEGER DEFAULT 0,
            UNIQUE(hour_bucket, vehicle_class)
        );

        CREATE INDEX IF NOT EXISTS idx_detections_session
            ON detections(session_id);
        CREATE INDEX IF NOT EXISTS idx_detections_class
            ON detections(vehicle_class);
        CREATE INDEX IF NOT EXISTS idx_hourly_bucket
            ON hourly_stats(hour_bucket);
        """
    )
    conn.commit()
    conn.close()


# ── Session helpers ───────────────────────────────────────────────────────────

def create_session(source_type: str, source_name: str = "") -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO detection_sessions (source_type, source_name, started_at) VALUES (?,?,?)",
        (source_type, source_name, datetime.utcnow().isoformat()),
    )
    session_id = cur.lastrowid
    conn.commit()
    conn.close()
    return session_id


def close_session(session_id: int, total_frames: int, fps: float):
    conn = get_connection()
    conn.execute(
        "UPDATE detection_sessions SET ended_at=?, total_frames=?, fps=? WHERE id=?",
        (datetime.utcnow().isoformat(), total_frames, fps, session_id),
    )
    conn.commit()
    conn.close()


# ── Detection helpers ─────────────────────────────────────────────────────────

def insert_detection(session_id: int, frame_number: int, timestamp_ms: float,
                     track_id: int, vehicle_class: str, confidence: float,
                     bbox: tuple):
    conn = get_connection()
    x1, y1, x2, y2 = bbox
    conn.execute(
        """INSERT INTO detections
           (session_id,frame_number,timestamp_ms,track_id,vehicle_class,
            confidence,bbox_x1,bbox_y1,bbox_x2,bbox_y2)
           VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (session_id, frame_number, timestamp_ms, track_id, vehicle_class,
         confidence, x1, y1, x2, y2),
    )
    # upsert hourly stat
    hour_bucket = datetime.utcnow().strftime("%Y-%m-%d %H")
    conn.execute(
        """INSERT INTO hourly_stats (hour_bucket, vehicle_class, count)
           VALUES (?,?,1)
           ON CONFLICT(hour_bucket, vehicle_class)
           DO UPDATE SET count = count + 1""",
        (hour_bucket, vehicle_class),
    )
    conn.commit()
    conn.close()


def bulk_insert_detections(rows: list):
    """rows: list of (session_id,frame,ts,track_id,cls,conf,x1,y1,x2,y2)"""
    if not rows:
        return
    conn = get_connection()
    conn.executemany(
        """INSERT INTO detections
           (session_id,frame_number,timestamp_ms,track_id,vehicle_class,
            confidence,bbox_x1,bbox_y1,bbox_x2,bbox_y2)
           VALUES (?,?,?,?,?,?,?,?,?,?)""",
        rows,
    )
    conn.commit()
    conn.close()


# ── Analytics queries ─────────────────────────────────────────────────────────

def get_summary_stats() -> dict:
    conn = get_connection()
    row = conn.execute(
        """SELECT
               COUNT(DISTINCT session_id) AS sessions,
               COUNT(*)                  AS total_detections,
               COUNT(DISTINCT track_id)  AS unique_vehicles
           FROM detections"""
    ).fetchone()
    conn.close()
    return dict(row) if row else {}


def get_class_distribution() -> list:
    conn = get_connection()
    rows = conn.execute(
        """SELECT vehicle_class, COUNT(*) AS count
           FROM detections
           GROUP BY vehicle_class
           ORDER BY count DESC"""
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_hourly_trend(last_hours: int = 24) -> list:
    conn = get_connection()
    rows = conn.execute(
        """SELECT hour_bucket, vehicle_class, count
           FROM hourly_stats
           ORDER BY hour_bucket ASC
           LIMIT ?""",
        (last_hours * 10,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_recent_sessions(limit: int = 10) -> list:
    conn = get_connection()
    rows = conn.execute(
        """SELECT id, source_type, source_name, started_at, ended_at,
                  total_frames, fps
           FROM detection_sessions
           ORDER BY id DESC
           LIMIT ?""",
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_confidence_distribution() -> list:
    conn = get_connection()
    rows = conn.execute(
        """SELECT
               ROUND(confidence,1) AS bucket,
               COUNT(*) AS count
           FROM detections
           GROUP BY bucket
           ORDER BY bucket"""
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def clear_all_data():
    conn = get_connection()
    conn.executescript(
        "DELETE FROM detections; DELETE FROM detection_sessions; DELETE FROM hourly_stats;"
    )
    conn.commit()
    conn.close()
