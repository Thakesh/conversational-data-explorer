# Conversational Data Explorer

Chat with your IT help desk database in plain English. Type a question — get an answer, the SQL that produced it, and a chart.

**Core principle:** The model proposes SQL. The backend decides whether it is allowed to run.

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate
cd backend
pip install -r requirements.txt
copy .env.example .env   # add your GEMINI_API_KEY (optional — works without it using mock fallback)
python ../scripts/seed_db.py
python -m pytest ../tests/ -v
uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/schema` | Introspected DB schema |
| POST | `/api/ask` | Question → SQL + rows + answer + chart |
| GET | `/api/history` | Previous questions |
| DELETE | `/api/history` | Clear history |
| POST | `/api/seed` | Load seeded IT help desk database |

## Database Schema (IT Help Desk)

| Table | Rows | Description |
|-------|------|-------------|
| `regions` | 4 | Service regions (North, South, East, West) |
| `technicians` | 8 | IT support staff |
| `clients` | 15 | Companies submitting tickets |
| `products` | 12 | IT assets and software |
| `tickets` | 30 | Support tickets with categories and priorities |
| `invoices` | 20 | Billing records |

## Safety (Read-Only Enforcement)

1. Single statement only — multi-statement queries rejected
2. Must start with `SELECT` or `WITH` — only read operations allowed
3. Blocked keywords: INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE, PRAGMA, EXEC
4. Dangerous functions blocked: writefile, load_extension, readfile, fileio
5. Auto-appends LIMIT 2000 if missing
6. Read-only SQLite connection (`PRAGMA query_only = ON`)
7. 20+ adversarial tests prove the guardrails hold
