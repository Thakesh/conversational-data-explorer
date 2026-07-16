# Conversational Data Explorer — Review

## What was built
- FastAPI backend with 6 REST endpoints
- SQLAlchemy schema introspection (`inspect()`) for live schema
- Safety module (safety.py) with 7 validation checks and 20 adversarial tests
- Two-stage Gemini pipeline (SQL generation → answer generation)
- Mock fallback for both stages when no API key configured
- Chat UI with collapsible SQL, results table, and Chart.js
- History service with persistent SQLite storage
- 25 passing tests (20 safety + 5 schema)
- IT Help Desk themed database with 6 tables and 89 rows

## Key design decisions
- Safety runs after model output — defense in depth
- Read-only SQLite connection as final safety layer
- SQLAlchemy `inspect()` for schema reflection (not hardcoded)
- Mock fallbacks use keyword matching for reasonable default SQL

## Example questions that work
- "How many tickets are open?"
- "Which technician resolved the most tickets?"
- "Show me overdue invoices"
- "What's the total revenue?"
- "Average resolution time by category"

## Limitations
- Mock SQL only handles ~7 question patterns (full Gemini adds much more)
- No follow-up question memory across turns (single-turn only)
- Frontend polls for schema once at load time
