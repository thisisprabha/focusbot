"""SQLite persistence layer."""
import aiosqlite
import json
from datetime import datetime, timedelta
from typing import Optional

from config import DATABASE_PATH


async def init_db():
    """Create tables if they don't exist."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                discord_id TEXT PRIMARY KEY,
                github_username TEXT,
                focus_mode_until TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS focus_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                discord_id TEXT,
                started_at TEXT DEFAULT CURRENT_TIMESTAMP,
                ended_at TEXT,
                blocked_notifications INTEGER DEFAULT 0
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS github_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                repo_name TEXT,
                event_type TEXT,
                payload TEXT,
                received_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS daily_summaries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                discord_id TEXT,
                date TEXT,
                summary TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()


async def set_user(discord_id: str, github_username: Optional[str] = None):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO users (discord_id, github_username) VALUES (?, ?)",
            (discord_id, github_username),
        )
        await db.commit()


async def get_user(discord_id: str) -> Optional[dict]:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM users WHERE discord_id = ?", (discord_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def start_focus(discord_id: str, minutes: int) -> datetime:
    until = datetime.utcnow() + timedelta(minutes=minutes)
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "UPDATE users SET focus_mode_until = ? WHERE discord_id = ?",
            (until.isoformat(), discord_id),
        )
        await db.execute(
            "INSERT INTO focus_sessions (discord_id, started_at) VALUES (?, ?)",
            (discord_id, datetime.utcnow().isoformat()),
        )
        await db.commit()
    return until


async def end_focus(discord_id: str):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "UPDATE users SET focus_mode_until = NULL WHERE discord_id = ?",
            (discord_id,),
        )
        await db.execute(
            """UPDATE focus_sessions
               SET ended_at = ?
               WHERE discord_id = ? AND ended_at IS NULL""",
            (datetime.utcnow().isoformat(), discord_id),
        )
        await db.commit()


async def is_in_focus(discord_id: str) -> bool:
    user = await get_user(discord_id)
    if not user or not user.get("focus_mode_until"):
        return False
    until = datetime.fromisoformat(user["focus_mode_until"])
    if datetime.utcnow() > until:
        await end_focus(discord_id)
        return False
    return True


async def log_github_event(repo_name: str, event_type: str, payload: dict):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "INSERT INTO github_events (repo_name, event_type, payload) VALUES (?, ?, ?)",
            (repo_name, event_type, json.dumps(payload)),
        )
        await db.commit()


async def get_recent_commits(hours: int = 24) -> list:
    since = (datetime.utcnow() - timedelta(hours=hours)).isoformat()
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT repo_name, event_type, payload, received_at
               FROM github_events
               WHERE received_at > ? AND event_type IN ('push', 'pull_request')
               ORDER BY received_at DESC""",
            (since,),
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]


async def save_summary(discord_id: str, date: str, summary: str):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO daily_summaries (discord_id, date, summary) VALUES (?, ?, ?)",
            (discord_id, date, summary),
        )
        await db.commit()
