import sqlite3
from pathlib import Path
from typing import Optional


class Database:
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = str(Path.home() / ".majsoul" / "bindings.db")
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS bindings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nickname TEXT NOT NULL UNIQUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def bind(self, nickname: str):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("INSERT OR REPLACE INTO bindings (nickname) VALUES (?)", (nickname,))

    def unbind(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM bindings")

    def get_binding(self) -> Optional[str]:
        with sqlite3.connect(self.db_path) as conn:
            result = conn.execute("SELECT nickname FROM bindings LIMIT 1").fetchone()
            return result[0] if result else None
