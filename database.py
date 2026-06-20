import sqlite3
import os
from contextlib import contextmanager
from typing import Optional, List, Dict, Any
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "pengaduan.db")

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA busy_timeout=30000;")
    conn.execute("PRAGMA cache_size=-32768;")
    return conn

@contextmanager
def db_connection():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db() -> None:
    with db_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS pengaduan (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cabang TEXT NOT NULL,
                isi_pengaduan TEXT NOT NULL,
                email TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT,
                user_agent TEXT
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_pengaduan_created_at ON pengaduan(created_at DESC)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_pengaduan_cabang ON pengaduan(cabang)")

def create_pengaduan(
    cabang: str,
    isi_pengaduan: str,
    email: Optional[str] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None
) -> int:
    with db_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO pengaduan (cabang, isi_pengaduan, email, ip_address, user_agent) VALUES (?, ?, ?, ?, ?)",
            (cabang.strip(), isi_pengaduan.strip(), email, ip_address, user_agent)
        )
        return cursor.lastrowid

def get_all_pengaduan(limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
    with db_connection() as conn:
        rows = conn.execute(
            "SELECT id, cabang, isi_pengaduan, email, created_at, ip_address, user_agent FROM pengaduan ORDER BY created_at DESC LIMIT ? OFFSET ?",
            (limit, offset)
        ).fetchall()
        return [dict(row) for row in rows]

def get_pengaduan_count() -> int:
    with db_connection() as conn:
        return conn.execute("SELECT COUNT(*) FROM pengaduan").fetchone()[0]

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully")