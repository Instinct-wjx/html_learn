import sqlite3
from pathlib import Path


DB_FILE = Path(__file__).with_name("history.db")


def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT,
                score REAL,
                label TEXT,
                pinyin TEXT,
                created_at TEXT,
                session_id TEXT
            )
        """)
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_history_session_created "
            "ON history(session_id, created_at)"
        )
        conn.commit()
    finally:
        conn.close()


def save_record(record, session_id):
    conn = get_conn()
    try:
        conn.execute(
            """
            INSERT INTO history (text, score, label, pinyin, created_at, session_id)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                record["text"],
                record["score"],
                record["label"],
                record["pinyin"],
                record["created_at"],
                session_id,
            ],
        )
        conn.commit()
    finally:
        conn.close()


def get_history(session_id, limit):
    conn = get_conn()
    try:
        rows = conn.execute(
            """
            SELECT id, text, score, label, pinyin, created_at FROM history
            WHERE session_id = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            [session_id, limit],
        ).fetchall()
    finally:
        conn.close()

    return [dict(row) for row in rows]
