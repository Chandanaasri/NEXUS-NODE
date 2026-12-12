"""SQLite-backed command cache and interaction history."""
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

class CommandCache:
    def __init__(self, database):
        self.database = Path(database)
        self.database.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(str(self.database), timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS commands (
                normalized_command TEXT PRIMARY KEY,
                action_name TEXT NOT NULL,
                response_text TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )""")
            db.execute("""CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                command_text TEXT NOT NULL,
                source TEXT NOT NULL,
                cache_result TEXT NOT NULL,
                outcome TEXT NOT NULL
            )""")

    @staticmethod
    def normalize(command):
        return " ".join(str(command).lower().strip().replace(".", "").replace(",", "").split())

    def get(self, command):
        key = self.normalize(command)
        with self._connect() as db:
            row = db.execute(
                "SELECT action_name, response_text FROM commands WHERE normalized_command=?",
                (key,)
            ).fetchone()
        return (row["action_name"], row["response_text"]) if row else None

    def put(self, command, action_name, response_text):
        key = self.normalize(command)
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as db:
            db.execute("""INSERT INTO commands
                (normalized_command, action_name, response_text, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(normalized_command) DO UPDATE SET
                action_name=excluded.action_name,
                response_text=excluded.response_text,
                updated_at=excluded.updated_at""",
                (key, action_name, response_text, now, now))

    def log(self, command, source, cache_result, outcome):
        with self._connect() as db:
            db.execute("""INSERT INTO interactions
                (timestamp, command_text, source, cache_result, outcome)
                VALUES (?, ?, ?, ?, ?)""",
                (datetime.now(timezone.utc).isoformat(), command, source, cache_result, outcome))

    def list_commands(self):
        with self._connect() as db:
            rows = db.execute(
                "SELECT normalized_command, action_name, response_text FROM commands ORDER BY normalized_command"
            ).fetchall()
        return [dict(row) for row in rows]
