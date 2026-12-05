import asyncio
import os
import glob
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import StatsResponse, ImportLog, ImportResponse
from app.services.import_service import run_import

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/stats", response_model=StatsResponse)
async def stats(db: AsyncSession = Depends(get_db)):
    total_row = await db.execute(text("SELECT COUNT(*) FROM credentials"))
    total = total_row.scalar() or 0

    size_row = await db.execute(
        text("SELECT pg_size_pretty(pg_total_relation_size('credentials'))")
    )
    size = size_row.scalar() or "0 bytes"

    data_dir = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "data",
    )
    file_count = len(glob.glob(os.path.join(data_dir, "*.txt")))

    return StatsResponse(total_records=total, total_size=size, file_count=file_count)


@router.post("/import", response_model=ImportResponse)
async def start_import(db: AsyncSession = Depends(get_db)):
    now = datetime.now(timezone.utc)
    result = await db.execute(
        text(
            "INSERT INTO import_logs (filename, status, started_at) "
            "VALUES ('all_files', 'pending', :now) RETURNING id"
        ),
        {"now": now},
    )
    log_id = result.scalar_one()
    await db.commit()

    # Run import in background
    asyncio.create_task(run_import(log_id))

    return ImportResponse(message="导入任务已启动", log_id=log_id)


@router.get("/import-logs")
async def import_logs(
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
):
    offset = (page - 1) * page_size

    total_row = await db.execute(text("SELECT COUNT(*) FROM import_logs"))
    total = total_row.scalar() or 0

    rows = await db.execute(
        text(
            "SELECT id, filename, status, total_rows, inserted_rows, "
            "error_message, started_at, finished_at "
            "FROM import_logs ORDER BY id DESC LIMIT :limit OFFSET :offset"
        ),
        {"limit": page_size, "offset": offset},
    )

    logs = []
    for r in rows.fetchall():
        logs.append(
            {
                "id": r[0],
                "filename": r[1],
                "status": r[2],
                "total_rows": r[3],
                "inserted_rows": r[4],
                "error_message": r[5],
                "started_at": r[6].isoformat() if r[6] else None,
                "finished_at": r[7].isoformat() if r[7] else None,
            }
        )

    return {"total": total, "page": page, "page_size": page_size, "logs": logs}


@router.get("/import-logs/{log_id}")
async def import_log_detail(log_id: int, db: AsyncSession = Depends(get_db)):
    row = await db.execute(
        text(
            "SELECT id, filename, status, total_rows, inserted_rows, "
            "error_message, started_at, finished_at "
            "FROM import_logs WHERE id = :id"
        ),
        {"id": log_id},
    )
    r = row.fetchone()
    if not r:
        return {"detail": "not found"}

    return {
        "id": r[0],
        "filename": r[1],
        "status": r[2],
        "total_rows": r[3],
        "inserted_rows": r[4],
        "error_message": r[5],
        "started_at": r[6].isoformat() if r[6] else None,
        "finished_at": r[7].isoformat() if r[7] else None,
    }