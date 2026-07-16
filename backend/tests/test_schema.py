import sqlite3
from pathlib import Path

import pytest

from app.database import Database, db


@pytest.fixture(scope="module")
def seeded_db():
    db_path = Path(__file__).parent.parent / "data" / "explorer.db"
    if not db_path.exists():
        pytest.skip("Database not seeded. Run seed script first.")
    database = Database(str(db_path))
    return database


class TestSchema:
    def test_schema_has_tables(self, seeded_db):
        tables = seeded_db.table_names()
        expected = {"regions", "technicians", "clients", "products", "tickets", "invoices"}
        assert expected.issubset(set(tables)), f"Missing tables: {expected - set(tables)}"

    def test_schema_has_columns_with_types(self, seeded_db):
        schema = seeded_db.get_schema()
        tickets = schema.get("tickets", {})
        cols = {c["name"]: c["type"] for c in tickets.get("columns", [])}
        assert "REAL" in cols.get("priority", "") or "TEXT" in cols.get("priority", "") or "VARCHAR" in cols.get("priority", "")

    def test_schema_has_relationships(self, seeded_db):
        schema = seeded_db.get_schema()
        tickets_fks = schema.get("tickets", {}).get("foreign_keys", [])
        fk_tables = {fk["references"] for fk in tickets_fks}
        assert "clients" in fk_tables

    def test_row_counts(self, seeded_db):
        schema = seeded_db.get_schema()
        assert schema["regions"]["row_count"] == 4
        assert schema["technicians"]["row_count"] == 8
        assert schema["clients"]["row_count"] == 15
        assert schema["products"]["row_count"] == 12
        assert schema["tickets"]["row_count"] == 30
        assert schema["invoices"]["row_count"] == 20

    def test_execute_read_query(self, seeded_db):
        columns, rows = seeded_db.execute_read_query("SELECT COUNT(*) as cnt FROM tickets")
        assert rows[0][0] == 30
