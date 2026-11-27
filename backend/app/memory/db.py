import os
import sqlite3
import aiosqlite
from typing import Dict, Any, List, Optional
from backend.app.config import settings

def get_db_path() -> str:
    os.makedirs(os.path.dirname(settings.SQLITE_DB_PATH), exist_ok=True)
    return settings.SQLITE_DB_PATH

def get_db_connection(timeout: float = 30.0, check_same_thread: bool = True) -> sqlite3.Connection:
    """Returns a SQLite connection configured with WAL mode and generous busy timeout."""
    conn = sqlite3.connect(get_db_path(), timeout=timeout, check_same_thread=check_same_thread)
    try:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA busy_timeout=30000;")
    except Exception:
        pass
    return conn

def init_db():
    """Synchronous database initialization for setup and scripts."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS emails (
        id TEXT PRIMARY KEY,
        thread_id TEXT,
        sender TEXT,
        sender_name TEXT,
        recipient TEXT,
        subject TEXT,
        body TEXT,
        date TEXT,
        priority INTEGER DEFAULT 3,
        category TEXT DEFAULT 'Unclassified',
        status TEXT DEFAULT 'unread',
        draft_reply TEXT,
        approval_token TEXT,
        plan_json TEXT,
        extracted_data_json TEXT,
        trace_logs_json TEXT,
        updated_at TEXT
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS contacts (
        email TEXT PRIMARY KEY,
        name TEXT,
        role TEXT,
        relationship TEXT,
        tone_preference TEXT,
        notes TEXT
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id TEXT PRIMARY KEY,
        email_id TEXT,
        description TEXT,
        assignee TEXT,
        due_date TEXT,
        status TEXT DEFAULT 'pending',
        created_at TEXT,
        FOREIGN KEY (email_id) REFERENCES emails(id)
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS calendar_events (
        id TEXT PRIMARY KEY,
        title TEXT,
        start_time TEXT,
        end_time TEXT,
        attendees TEXT,
        location TEXT
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS approval_audit (
        id TEXT PRIMARY KEY,
        email_id TEXT,
        action TEXT,
        original_draft TEXT,
        final_draft TEXT,
        timestamp TEXT,
        user_feedback TEXT,
        FOREIGN KEY (email_id) REFERENCES emails(id)
    );
    """)

    conn.commit()
    conn.close()

async def get_async_db():
    """Async generator for database connection."""
    db_path = get_db_path()
    async with aiosqlite.connect(db_path) as db:
        db.row_factory = aiosqlite.Row
        yield db
