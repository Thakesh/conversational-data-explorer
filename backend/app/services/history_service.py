import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

from app.config import settings


class HistoryService:
    def __init__(self, db_path: str):
        self.db_path = Path(db_path)
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        conn = self._get_conn()
        conn.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id TEXT PRIMARY KEY,
                question TEXT NOT NULL,
                sql TEXT NOT NULL DEFAULT '',
                answer TEXT NOT NULL DEFAULT '',
                columns TEXT NOT NULL DEFAULT '[]',
                rows TEXT NOT NULL DEFAULT '[]',
                chart TEXT,
                safe INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()
        conn.close()

    def add_entry(self, question: str, sql: str, answer: str, columns: list, rows: list,
                  chart: dict | None, safe: bool = True):
        conn = self._get_conn()
        entry_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()
        conn.execute(
            "INSERT INTO history (id, question, sql, answer, columns, rows, chart, safe, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (entry_id, question, sql, answer, json.dumps(columns), json.dumps(rows),
             json.dumps(chart) if chart else None, 1 if safe else 0, now),
        )
        conn.commit()
        conn.close()

    def get_history(self, limit: int = 50) -> list[dict]:
        conn = self._get_conn()
        rows = conn.execute(
            "SELECT id, question, sql, answer, columns, rows, chart, safe, created_at "
            "FROM history ORDER BY created_at ASC LIMIT ?", (limit,)
        ).fetchall()
        conn.close()
        result = []
        for r in rows:
            entry = dict(r)
            entry["columns"] = json.loads(entry["columns"]) if isinstance(entry["columns"], str) else entry["columns"]
            entry["rows"] = json.loads(entry["rows"]) if isinstance(entry["rows"], str) else entry["rows"]
            entry["chart"] = json.loads(entry["chart"]) if isinstance(entry["chart"], str) else entry["chart"]
            entry["safe"] = bool(entry["safe"])
            result.append(entry)
        return result

    def clear_history(self):
        conn = self._get_conn()
        conn.execute("DELETE FROM history")
        conn.commit()
        conn.close()


history_service = HistoryService(settings.history_path)
