import sqlite3
from typing import List, Optional, Dict
import os
import re


def _sanitize_filename(s: str) -> str:
    s = re.sub(r"^https?://", "", s)
    s = re.sub(r"[^0-9A-Za-z._-]", "_", s)
    return s.strip("_")


class Storage:
    """Simple SQLite-backed storage for chunks and optional Markdown files.

    By default this writes chunks to an in-memory SQLite DB and also saves
    a Markdown `.md` file per URL under `crawl4AI-agent-v2/docs/`.
    """

    def __init__(self, db_path: Optional[str] = None, save_docs: bool = True, docs_dir: Optional[str] = None):
        # Default to in-memory DB to avoid creating hardcoded files in the repo
        self.db_path = db_path or ":memory:"
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._ensure_table()

        self.save_docs = save_docs
        # Default docs directory: sibling `docs` folder under crawl4AI-agent-v2
        if docs_dir:
            self.docs_dir = docs_dir
        else:
            root = os.path.dirname(os.path.dirname(__file__))
            self.docs_dir = os.path.join(root, "docs")
        if self.save_docs:
            os.makedirs(self.docs_dir, exist_ok=True)

    def _ensure_table(self):
        cur = self._conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT,
            chunk_text TEXT
        )""")
        self._conn.commit()

    def insert_chunks(self, url: str, chunks: List[str], metadata: Optional[Dict] = None):
        cur = self._conn.cursor()
        for c in chunks:
            cur.execute("INSERT INTO chunks(url, chunk_text) VALUES(?,?)", (url, c))
        self._conn.commit()

        # Optionally write a single Markdown file per URL with the chunks
        if self.save_docs and chunks:
            safe_name = _sanitize_filename(url)
            filename = f"{safe_name}.md"
            path = os.path.join(self.docs_dir, filename)
            # Avoid overwriting by adding numeric suffix if needed
            base, ext = os.path.splitext(path)
            idx = 1
            while os.path.exists(path):
                path = f"{base}_{idx}{ext}"
                idx += 1

            with open(path, "w", encoding="utf-8") as f:
                f.write(f"# Source: {url}\n\n")
                if metadata:
                    for k, v in (metadata or {}).items():
                        f.write(f"- **{k}**: {v}\n")
                    f.write("\n")
                for i, c in enumerate(chunks, start=1):
                    f.write(f"## Chunk {i}\n\n")
                    f.write(c.strip() + "\n\n")

    def close(self):
        try:
            self._conn.close()
        except Exception:
            pass
import sqlite3
from typing import List, Optional, Dict
import os
import re


def _sanitize_filename(s: str) -> str:
    s = re.sub(r"^https?://", "", s)
    s = re.sub(r"[^0-9A-Za-z._-]", "_", s)
    return s.strip("_")


class Storage:
    """Simple SQLite-backed storage for chunks and optional Markdown files.

    By default this writes chunks to an in-memory SQLite DB and also saves
    a Markdown `.md` file per URL under `crawl4AI-agent-v2/docs/`.
    """

    def __init__(self, db_path: Optional[str] = None, save_docs: bool = True, docs_dir: Optional[str] = None):
        # Default to in-memory DB to avoid creating hardcoded files in the repo
        self.db_path = db_path or ":memory:"
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._ensure_table()

        self.save_docs = save_docs
        # Default docs directory: sibling `docs` folder under crawl4AI-agent-v2
        if docs_dir:
            self.docs_dir = docs_dir
        else:
            root = os.path.dirname(os.path.dirname(__file__))
            self.docs_dir = os.path.join(root, "docs")
        if self.save_docs:
            os.makedirs(self.docs_dir, exist_ok=True)

    def _ensure_table(self):
        cur = self._conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT,
            chunk_text TEXT
        )""")
        self._conn.commit()

    def insert_chunks(self, url: str, chunks: List[str], metadata: Optional[Dict] = None):
        cur = self._conn.cursor()
        for c in chunks:
            cur.execute("INSERT INTO chunks(url, chunk_text) VALUES(?,?)", (url, c))
        self._conn.commit()

        # Optionally write a single Markdown file per URL with the chunks
        if self.save_docs and chunks:
            safe_name = _sanitize_filename(url)
            filename = f"{safe_name}.md"
            path = os.path.join(self.docs_dir, filename)
            # Avoid overwriting by adding numeric suffix if needed
            base, ext = os.path.splitext(path)
            idx = 1
            while os.path.exists(path):
                path = f"{base}_{idx}{ext}"
                idx += 1

            with open(path, "w", encoding="utf-8") as f:
                f.write(f"# Source: {url}\n\n")
                if metadata:
                    for k, v in (metadata or {}).items():
                        f.write(f"- **{k}**: {v}\n")
                    f.write("\n")
                for i, c in enumerate(chunks, start=1):
                    f.write(f"## Chunk {i}\n\n")
                    f.write(c.strip() + "\n\n")

    def close(self):
        try:
            self._conn.close()
        except Exception:
            pass
import sqlite3
from typing import List, Optional, Dict
import os


class Storage:
    """Simple SQLite-backed storage for chunks. Intended as a small adapter.

    Defaults to in-memory SQLite when `db_path` is None to avoid hardcoded files.
    For production replace with ChromaDB adapter or similar.
    """

    def __init__(self, db_path: Optional[str] = None):
        # Default to in-memory DB to avoid creating hardcoded files in the repo
        self.db_path = db_path or ":memory:"
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._ensure_table()

    def _ensure_table(self):
        cur = self._conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            import sqlite3
            from typing import List, Optional, Dict
            import os
            from urllib.parse import urlparse
            import re


            def _sanitize_filename(s: str) -> str:
                s = re.sub(r"^https?://", "", s)
                s = re.sub(r"[^0-9A-Za-z._-]", "_", s)
                return s.strip("_")


            class Storage:
                """Simple SQLite-backed storage for chunks and optional Markdown files.

                By default this writes chunks to an in-memory SQLite DB and also saves
                a Markdown `.md` file per URL under `crawl4AI-agent-v2/docs/`.
                """

                def __init__(self, db_path: Optional[str] = None, save_docs: bool = True, docs_dir: Optional[str] = None):
                    # Default to in-memory DB to avoid creating hardcoded files in the repo
                    self.db_path = db_path or ":memory:"
                    self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
                    self._ensure_table()

                    self.save_docs = save_docs
                    # Default docs directory: sibling `docs` folder under crawl4AI-agent-v2
                    if docs_dir:
                        self.docs_dir = docs_dir
                    else:
                        root = os.path.dirname(os.path.dirname(__file__))
                        self.docs_dir = os.path.join(root, "docs")
                    if self.save_docs:
                        os.makedirs(self.docs_dir, exist_ok=True)

                def _ensure_table(self):
                    cur = self._conn.cursor()
                    cur.execute("""CREATE TABLE IF NOT EXISTS chunks (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        url TEXT,
                        chunk_text TEXT
                    )""")
                    self._conn.commit()

                def insert_chunks(self, url: str, chunks: List[str], metadata: Optional[Dict] = None):
                    cur = self._conn.cursor()
                    for c in chunks:
                        cur.execute("INSERT INTO chunks(url, chunk_text) VALUES(?,?)", (url, c))
                    self._conn.commit()

                    # Optionally write a single Markdown file per URL with the chunks
                    if self.save_docs and chunks:
                        safe_name = _sanitize_filename(url)
                        filename = f"{safe_name}.md"
                        path = os.path.join(self.docs_dir, filename)
                        # Avoid overwriting by adding numeric suffix if needed
                        base, ext = os.path.splitext(path)
                        idx = 1
                        while os.path.exists(path):
                            path = f"{base}_{idx}{ext}"
                            idx += 1

                        with open(path, "w", encoding="utf-8") as f:
                            f.write(f"# Source: {url}\n\n")
                            if metadata:
                                for k, v in (metadata or {}).items():
                                    f.write(f"- **{k}**: {v}\n")
                                f.write("\n")
                            for i, c in enumerate(chunks, start=1):
                                f.write(f"## Chunk {i}\n\n")
                                f.write(c.strip() + "\n\n")

                def close(self):
                    try:
                        self._conn.close()
                    except Exception:
                        pass
