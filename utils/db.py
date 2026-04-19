"""
db.py — SQLite database helper for the AI Logistics Tracking Dashboard.

Provides functions to initialize the database, insert sensor readings,
and query latest/historical data for the dashboard and anomaly detection.
"""

import sqlite3
import os
import pandas as pd
from utils.constants import DB_PATH, DB_DIR


def _get_connection():
    """Get a SQLite connection, creating the data directory if needed."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the sensor_readings table if it doesn't exist."""
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            shipment_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            temperature REAL NOT NULL,
            vibration REAL NOT NULL DEFAULT 0.0,
            status TEXT NOT NULL DEFAULT 'on_schedule',
            expected_lat REAL,
            expected_lng REAL,
            tick_number INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


def insert_reading(shipment_id, timestamp, latitude, longitude, temperature,
                   vibration=0.0, status="on_schedule", expected_lat=None,
                   expected_lng=None, tick_number=0):
    """Insert a single sensor reading into the database."""
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO sensor_readings
            (shipment_id, timestamp, latitude, longitude, temperature,
             vibration, status, expected_lat, expected_lng, tick_number)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (shipment_id, timestamp, latitude, longitude, temperature,
          vibration, status, expected_lat, expected_lng, tick_number))
    conn.commit()
    conn.close()


def get_latest_readings():
    """
    Get the most recent reading for each shipment.
    Returns a pandas DataFrame.
    """
    conn = _get_connection()
    query = """
        SELECT sr.*
        FROM sensor_readings sr
        INNER JOIN (
            SELECT shipment_id, MAX(id) as max_id
            FROM sensor_readings
            GROUP BY shipment_id
        ) latest ON sr.id = latest.max_id
        ORDER BY sr.shipment_id
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


def get_all_readings(shipment_id=None, limit=500):
    """
    Get all readings, optionally filtered by shipment_id.
    Returns a pandas DataFrame.
    """
    conn = _get_connection()
    if shipment_id:
        query = """
            SELECT * FROM sensor_readings
            WHERE shipment_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        """
        df = pd.read_sql_query(query, conn, params=(shipment_id, limit))
    else:
        query = """
            SELECT * FROM sensor_readings
            ORDER BY timestamp DESC
            LIMIT ?
        """
        df = pd.read_sql_query(query, conn, params=(limit,))
    conn.close()
    return df


def get_readings_last_n(n=20):
    """
    Get the last N readings across all shipments.
    Useful for anomaly detection on recent data.
    """
    conn = _get_connection()
    query = """
        SELECT * FROM sensor_readings
        ORDER BY id DESC
        LIMIT ?
    """
    df = pd.read_sql_query(query, conn, params=(n,))
    conn.close()
    return df


def get_reading_count():
    """Get total number of readings in the database."""
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM sensor_readings")
    count = cursor.fetchone()[0]
    conn.close()
    return count


def clear_all_data():
    """Delete all sensor readings. Used for reset functionality."""
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sensor_readings")
    conn.commit()
    conn.close()


def get_shipment_history(shipment_id):
    """
    Get full chronological history for a specific shipment.
    Returns a pandas DataFrame ordered by timestamp ascending.
    """
    conn = _get_connection()
    query = """
        SELECT * FROM sensor_readings
        WHERE shipment_id = ?
        ORDER BY tick_number ASC
    """
    df = pd.read_sql_query(query, conn, params=(shipment_id,))
    conn.close()
    return df
