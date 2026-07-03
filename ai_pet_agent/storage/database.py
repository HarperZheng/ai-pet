from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict
from pathlib import Path
from typing import Any

from ai_pet_agent.config.settings import DATABASE_PATH
from ai_pet_agent.storage.models import AppSettings, Message, UserProfile


class Database:
    def __init__(self, path: Path = DATABASE_PATH) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS app_state (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    is_valid INTEGER NOT NULL DEFAULT 0,
                    timestamp TEXT NOT NULL
                );
                """
            )

    def get_state(self, key: str, default: Any = None) -> Any:
        with self.connect() as conn:
            row = conn.execute("SELECT value FROM app_state WHERE key = ?", (key,)).fetchone()
        return default if row is None else json.loads(row["value"])

    def set_state(self, key: str, value: Any) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO app_state(key, value) VALUES(?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (key, json.dumps(value, ensure_ascii=False)),
            )

    def save_message(self, message: Message) -> None:
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO messages(role, content, is_valid, timestamp) VALUES(?, ?, ?, ?)",
                (message.role, message.content, int(message.is_valid), message.timestamp),
            )

    def list_messages(self, limit: int = 80) -> list[Message]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT role, content, is_valid, timestamp FROM messages ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [
            Message(row["role"], row["content"], bool(row["is_valid"]), row["timestamp"])
            for row in reversed(rows)
        ]

    def clear_messages(self) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM messages")

    def load_settings(self) -> AppSettings:
        data = self.get_state("settings", {})
        return AppSettings(**{**asdict(AppSettings()), **data})

    def save_settings(self, settings: AppSettings) -> None:
        self.set_state("settings", asdict(settings))

    def load_profile(self) -> UserProfile | None:
        data = self.get_state("profile")
        return None if data is None else UserProfile(**data)

    def save_profile(self, profile: UserProfile) -> None:
        self.set_state("profile", asdict(profile))

    def delete_profile(self) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM app_state WHERE key = 'profile'")
