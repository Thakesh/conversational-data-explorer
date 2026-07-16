from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.database import db

router = APIRouter(prefix="/api", tags=["schema"])


@router.get("/schema")
async def get_schema():
    schema = db.get_schema()
    return JSONResponse(content={"schema": schema})
