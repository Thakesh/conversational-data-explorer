# Conversational Data Explorer — Plan

## Core Principle
Model proposes SQL. Backend decides whether to run it.

## Architecture
Browser → FastAPI (:8000) with 5 API routes + static chat frontend

## Endpoints
- `GET /api/health` — health check
- `GET /api/schema` — introspected database schema (tables, columns, types, FKs)
- `POST /api/ask` — natural language question → SQL → results → answer + chart
- `GET /api/history` — conversation history
- `POST /api/seed` — load the seeded IT help desk database

## /api/ask Flow
1. User sends question
2. Backend fetches live schema
3. Schema + question + history → Gemini → SQL
4. Safety module validates SQL (read-only, single statement, safe functions, LIMIT)
5. SQL executed against SQLite (read-only connection)
6. SQL + results → Gemini → answer + chart hint
7. Backend builds Chart.js data
8. Returns { sql, columns, rows, answer, chart, safe }

## Safety Module Checks
1. Empty query rejection
2. Multi-statement rejection (>1 semicolon)
3. Must start with SELECT or WITH
4. Blocked keywords (INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE, EXEC)
5. Dangerous functions (writefile, load_extension, readfile)
6. Auto-append LIMIT (max 2000 rows)

## Database Schema (IT Help Desk)
- regions (4): North, South, East, West
- technicians (8): IT support staff
- clients (15): companies submitting tickets
- products (12): IT assets and software
- tickets (30): support tickets with categories and priorities
- invoices (20): billing records

## Storage
- SQLite `data/explorer.db` — main read-only database
- SQLite `data/history.db` — conversation history
- Read-only connection for queries (`PRAGMA query_only = ON`)
