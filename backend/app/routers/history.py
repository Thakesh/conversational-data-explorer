from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.services.history_service import history_service

router = APIRouter(prefix="/api", tags=["history"])


@router.get("/history")
async def get_history():
    history = history_service.get_history()
    return JSONResponse(content={"history": history})


@router.delete("/history")
async def clear_history():
    history_service.clear_history()
    return JSONResponse(content={"status": "cleared"})
