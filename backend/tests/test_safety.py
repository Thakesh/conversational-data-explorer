import pytest
from app.safety import validate_query, SafetyError


class TestSafetyValid:
    def test_simple_select(self):
        assert "SELECT" in validate_query("SELECT * FROM tickets")

    def test_select_with_where(self):
        assert "WHERE" in validate_query("SELECT * FROM tickets WHERE priority = 'High'")

    def test_select_with_join(self):
        sql = "SELECT t.subject, c.name FROM tickets t JOIN clients c ON t.client_id = c.id"
        assert "JOIN" in validate_query(sql)

    def test_select_with_cte(self):
        sql = "WITH high AS (SELECT * FROM tickets WHERE priority = 'Critical') SELECT * FROM high"
        assert "WITH" in validate_query(sql)

    def test_select_with_union(self):
        sql = "SELECT name FROM clients UNION SELECT name FROM technicians"
        assert "UNION" in validate_query(sql)

    def test_select_aggregate(self):
        sql = "SELECT category, COUNT(*) as cnt FROM tickets GROUP BY category ORDER BY cnt DESC"
        assert "GROUP BY" in validate_query(sql)

    def test_select_order_limit(self):
        sql = "SELECT * FROM tickets ORDER BY created_at DESC LIMIT 5"
        result = validate_query(sql)
        assert "LIMIT 5" in result


class TestSafetyRejects:
    def test_rejects_insert(self):
        with pytest.raises(SafetyError, match="Only SELECT"):
            validate_query("INSERT INTO tickets VALUES (1, 'test')")

    def test_rejects_delete(self):
        with pytest.raises(SafetyError, match="Only SELECT"):
            validate_query("DELETE FROM tickets")

    def test_rejects_drop(self):
        with pytest.raises(SafetyError, match="Only SELECT"):
            validate_query("DROP TABLE tickets")

    def test_rejects_alter(self):
        with pytest.raises(SafetyError, match="Only SELECT"):
            validate_query("ALTER TABLE tickets ADD COLUMN test TEXT")

    def test_rejects_update(self):
        with pytest.raises(SafetyError, match="Only SELECT"):
            validate_query("UPDATE tickets SET priority = 'Low' WHERE id = 1")

    def test_rejects_create(self):
        with pytest.raises(SafetyError, match="Only SELECT"):
            validate_query("CREATE TABLE test (id INT)")

    def test_rejects_multi_statement(self):
        with pytest.raises(SafetyError, match="Only a single statement"):
            validate_query("SELECT * FROM tickets; SELECT * FROM clients")

    def test_rejects_dangerous_function(self):
        with pytest.raises(SafetyError, match="writefile"):
            validate_query("SELECT writefile('/tmp/test', 'data')")

    def test_rejects_empty(self):
        with pytest.raises(SafetyError, match="empty"):
            validate_query("")

    def test_rejects_pragma(self):
        with pytest.raises(SafetyError, match="Only SELECT"):
            validate_query("PRAGMA database_list")

    def test_rejects_truncate(self):
        with pytest.raises(SafetyError, match="Only SELECT"):
            validate_query("TRUNCATE TABLE tickets")


class TestSafetyAutoLimit:
    def test_missing_limit_gets_added(self):
        result = validate_query("SELECT * FROM tickets")
        assert "LIMIT 2000" in result

    def test_existing_limit_preserved(self):
        result = validate_query("SELECT * FROM tickets LIMIT 5")
        assert "LIMIT 5" in result
