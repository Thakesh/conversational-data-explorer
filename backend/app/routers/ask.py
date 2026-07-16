from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.database import db
from app.safety import SafetyError, validate_query
from app.services.gemini_service import generate_sql, generate_answer
from app.services.chart_service import build_chart_data
from app.services.history_service import history_service

router = APIRouter(prefix="/api", tags=["ask"])


class AskRequest(BaseModel):
    question: str


@router.post("/ask")
async def ask_question(req: AskRequest):
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    schema = db.get_schema()
    history = history_service.get_history(limit=10)

    try:
        sql = await generate_sql(question, schema, history)
        sql = validate_query(sql)
    except SafetyError as e:
        history_service.add_entry(question, "", str(e), [], [], None, safe=False)
        return JSONResponse(
            content={"error": str(e), "sql": "", "columns": [], "rows": [], "answer": "", "chart": None, "safe": False}
        )

    try:
        columns, rows = db.execute_read_query(sql)
    except Exception as e:
        history_service.add_entry(question, sql, f"Query error: {e}", [], [], None, safe=False)
        return JSONResponse(
            content={"error": f"Query error: {e}", "sql": sql, "columns": [], "rows": [], "answer": "", "chart": None, "safe": True}
        )

    answer_data = await generate_answer(question, sql, columns, rows)
    answer = answer_data.get("answer", "")
    chart_type = answer_data.get("chart_type", None)
    chart = build_chart_data(columns, rows, chart_type) if chart_type else None

    history_service.add_entry(question, sql, answer, columns, rows, chart, safe=True)

    return JSONResponse(content={
        "sql": sql,
        "columns": columns,
        "rows": rows[:100],
        "answer": answer,
        "chart": chart,
        "safe": True,
    })
