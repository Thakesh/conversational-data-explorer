import json
import os
from typing import Optional

from app.config import settings
from app.safety import validate_query


def _get_client():
    key = settings.gemini_api_key or os.environ.get("GEMINI_API_KEY", "")
    if not key:
        return None
    try:
        from google import genai
        return genai.Client(api_key=key)
    except Exception:
        return None


def format_schema(schema: dict) -> str:
    lines = []
    for table_name, info in schema.items():
        lines.append(f"Table: {table_name} ({info['row_count']} rows)")
        for col in info["columns"]:
            pk = " PK" if col["primary_key"] else ""
            lines.append(f"  - {col['name']} ({col['type']}){pk}")
        for fk in info["foreign_keys"]:
            lines.append(f"  - FK: {fk['column']} -> {fk['references']}({fk['ref_column']})")
        lines.append("")
    return "\n".join(lines)


def format_history(history: list, max_items: int = 5) -> str:
    recent = history[-max_items:] if len(history) > max_items else history
    lines = []
    for h in recent:
        q = h.get("question", "")
        a = h.get("answer", "")
        lines.append(f"Q: {q}\nA: {a}\n")
    return "\n".join(lines)


async def generate_sql(question: str, schema: dict, history: list) -> str:
    client = _get_client()
    if client is None:
        return _mock_sql(question)

    schema_text = format_schema(schema)
    history_text = format_history(history)
    prompt = (
        f"You are a SQL expert for an IT help desk database.\n\n"
        f"Schema:\n{schema_text}\n\n"
        f"Conversation history:\n{history_text}\n"
        f"Question: {question}\n\n"
        f"Return ONLY valid JSON: {{\"sql\": \"...\"}}"
    )

    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt,
            config={
                "system_instruction": "Write a single read-only SELECT query. Return only JSON.",
                "response_mime_type": "application/json",
            },
        )
        data = json.loads(response.text)
        sql = data.get("sql", "")
        if sql:
            return validate_query(sql)
    except Exception:
        pass

    return _mock_sql(question)


def _mock_sql(question: str) -> str:
    q = question.lower()
    if "count" in q and "ticket" in q:
        return "SELECT COUNT(*) as ticket_count FROM tickets"
    if "overdue" in q or "late" in q:
        return "SELECT c.name, i.amount, i.issued_at FROM invoices i JOIN clients c ON i.client_id = c.id WHERE i.paid_at IS NULL AND i.issued_at < '2026-02-01'"
    if "average" in q or "avg" in q:
        return "SELECT category, AVG(amount) as avg_amount FROM tickets JOIN invoices ON tickets.id = invoices.ticket_id GROUP BY category"
    if "revenue" in q or "total" in q:
        return "SELECT SUM(amount) as total_revenue FROM invoices WHERE paid_at IS NOT NULL"
    if "top" in q or "best" in q or "most" in q:
        return "SELECT t.name, COUNT(*) as ticket_count FROM tickets tk JOIN technicians t ON tk.technician_id = t.id GROUP BY t.id ORDER BY ticket_count DESC LIMIT 5"
    if "open" in q or "pending" in q:
        return "SELECT status, COUNT(*) as count FROM tickets WHERE status = 'Open' GROUP BY status"
    if "resolved" in q or "closed" in q:
        return "SELECT status, COUNT(*) as count FROM tickets WHERE status = 'Resolved' GROUP BY status"
    return "SELECT * FROM tickets LIMIT 10"


async def generate_answer(question: str, sql: str, columns: list, rows: list) -> dict:
    client = _get_client()
    if client is None:
        return _mock_answer(question, rows, columns)

    prompt = (
        f"Question: {question}\n"
        f"SQL: {sql}\n"
        f"Columns: {columns}\n"
        f"Rows (first 20): {json.dumps(rows[:20])}\n\n"
        f"Return ONLY valid JSON: {{\"answer\": \"...\", \"chart_type\": \"bar|line|pie|null\"}}"
    )

    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt,
            config={
                "system_instruction": "You are a data analyst. Write a one-sentence answer. Suggest chart type if data is aggregable.",
                "response_mime_type": "application/json",
            },
        )
        return json.loads(response.text)
    except Exception:
        return _mock_answer(question, rows, columns)


def _mock_answer(question: str, rows: list, columns: list) -> dict:
    if not rows:
        return {"answer": "No results found.", "chart_type": None}
    count = len(rows)
    chart_type = None
    if len(columns) >= 2 and count >= 2:
        numeric_idx = None
        for i, col in enumerate(columns):
            try:
                float(rows[0][i]) if rows[0][i] is not None else None
                numeric_idx = i
                break
            except (ValueError, TypeError, IndexError):
                continue
        if numeric_idx is not None:
            chart_type = "bar"
    return {"answer": f"Found {count} result{'s' if count != 1 else ''}.", "chart_type": chart_type}
