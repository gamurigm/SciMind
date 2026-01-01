import sqlite3
from typing import Optional
import os


class Deduper:
    """Simple SQLite-backed deduper for visited URLs.

    Defaults to in-memory SQLite when `db_path` is None to avoid hardcoded files.
    """

    def __init__(self, db_path: Optional[str] = None):
        # Use in-memory DB by default to avoid creating hardcoded files in the repo
        self.db_path = db_path or ":memory:"
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._ensure_table()

    def _ensure_table(self):
        cur = self._conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS visited (
            url TEXT PRIMARY KEY
        )""")
        self._conn.commit()

    def seen(self, url: str) -> bool:
        cur = self._conn.cursor()
        cur.execute("SELECT 1 FROM visited WHERE url = ?", (url,))
        return cur.fetchone() is not None

    def add(self, url: str):
        try:
            cur = self._conn.cursor()
            cur.execute("INSERT OR IGNORE INTO visited(url) VALUES(?)", (url,))
            self._conn.commit()
        except Exception:
            pass

    def close(self):
        try:
            self._conn.close()
        except Exception:
            pass
