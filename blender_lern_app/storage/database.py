from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from .platformdirs_fallback import app_data_dir

class ProgressStore:
    """Small SQLite store; all learning data remains on this device."""

    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS progress (
                lesson_id TEXT PRIMARY KEY,
                completed INTEGER NOT NULL DEFAULT 0,
                attempts INTEGER NOT NULL DEFAULT 0,
                last_result TEXT
            )""")

    @classmethod
    def default(cls) -> "ProgressStore":
        return cls(app_data_dir() / "progress.sqlite3")

    def _connect(self):
        return sqlite3.connect(self.path)

    def get(self, lesson_id: str) -> dict:
        with self._connect() as db:
            row = db.execute("SELECT completed, attempts, last_result FROM progress WHERE lesson_id=?", (lesson_id,)).fetchone()
        if not row:
            return {"completed": False, "attempts": 0, "last_result": None}
        return {"completed": bool(row[0]), "attempts": row[1], "last_result": json.loads(row[2]) if row[2] else None}

    def record(self, lesson_id: str, result: dict) -> None:
        previous = self.get(lesson_id)
        completed = previous["completed"] or bool(result.get("passed"))
        with self._connect() as db:
            db.execute("""INSERT INTO progress(lesson_id, completed, attempts, last_result)
                VALUES(?,?,?,?) ON CONFLICT(lesson_id) DO UPDATE SET
                completed=excluded.completed, attempts=excluded.attempts, last_result=excluded.last_result""",
                (lesson_id, int(completed), previous["attempts"] + 1, json.dumps(result, ensure_ascii=False)))
