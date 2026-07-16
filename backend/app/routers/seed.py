from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from app.database import db

router = APIRouter(prefix="/api", tags=["seed"])


@router.post("/seed")
async def seed_database():
    seed_path = Path(__file__).parent.parent.parent / "scripts" / "seed_db.py"
    data_dir = Path(__file__).parent.parent.parent / "data"
    db_file = data_dir / "explorer.db"

    if db_file.exists():
        return JSONResponse(content={"status": "already_seeded", "tables": db.table_names()})

    import subprocess
    result = subprocess.run(
        ["python", str(seed_path)],
        capture_output=True, text=True, cwd=str(seed_path.parent.parent)
    )
    if result.returncode != 0:
        raise HTTPException(status_code=500, detail=f"Seed failed: {result.stderr}")

    db.seed_from(str(db_file))
    return JSONResponse(content={"status": "seeded", "tables": db.table_names(), "message": result.stdout.strip()})
