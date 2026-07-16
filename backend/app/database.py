import sqlite3
from pathlib import Path

from sqlalchemy import inspect as sa_inspect, create_engine, text

from app.config import settings


class Database:
    def __init__(self, db_path: str):
        self.db_path = Path(db_path)

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA query_only = ON")
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def get_schema(self) -> dict:
        engine = create_engine(f"sqlite:///{self.db_path}")
        inspector = sa_inspect(engine)
        tables = {}
        for table_name in inspector.get_table_names():
            columns = [
                {
                    "name": col["name"],
                    "type": str(col["type"]),
                    "nullable": col["nullable"],
                    "primary_key": col.get("primary_key", False),
                }
                for col in inspector.get_columns(table_name)
            ]
            foreign_keys = [
                {
                    "column": fk["constrained_columns"][0] if fk["constrained_columns"] else "",
                    "references": fk["referred_table"],
                    "ref_column": fk["referred_columns"][0] if fk["referred_columns"] else "",
                }
                for fk in inspector.get_foreign_keys(table_name)
            ]
            conn = self._get_conn()
            row_count = conn.execute(f"SELECT COUNT(*) FROM [{table_name}]").fetchone()[0]
            conn.close()
            tables[table_name] = {
                "columns": columns,
                "foreign_keys": foreign_keys,
                "row_count": row_count,
            }
        engine.dispose()
        return tables

    def execute_read_query(self, sql: str) -> tuple:
        conn = self._get_conn()
        cursor = conn.execute(sql)
        columns = [desc[0] for desc in cursor.description]
        rows = [list(row) for row in cursor.fetchall()]
        conn.close()
        return columns, rows

    def seed_from(self, source_path: str):
        import shutil
        dest = self.db_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_path, str(dest))

    def table_names(self) -> list[str]:
        engine = create_engine(f"sqlite:///{self.db_path}")
        inspector = sa_inspect(engine)
        names = inspector.get_table_names()
        engine.dispose()
        return names


db = Database(settings.database_path)
