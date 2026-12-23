import os
import sqlite3
from datetime import datetime


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_PATH = os.path.join(BASE_DIR, "sentinelIq.db")


def get_connection():
    return sqlite3.connect(DATABASE_PATH)


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS investigations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL,
                prediction TEXT,
                confidence REAL,
                risk_level TEXT,
                risk_score INTEGER,
                created_at TEXT NOT NULL
            )
        """)


def save_investigation(message, prediction, confidence, risk_level, risk_score):
    initialize_database()

    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO investigations
            (message, prediction, confidence, risk_level, risk_score, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            message,
            prediction,
            confidence,
            risk_level,
            risk_score,
            datetime.now().isoformat(timespec="seconds")
        ))

        return cursor.lastrowid


def get_all_investigations():
    initialize_database()

    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT id, message, prediction, confidence,
                   risk_level, risk_score, created_at
            FROM investigations
            ORDER BY id DESC
        """)

        return cursor.fetchall()
