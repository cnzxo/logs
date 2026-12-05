from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import SearchResponse, CredentialRow

router = APIRouter(prefix="/api/search", tags=["search"])


@router.get("", response_model=SearchResponse)
async def search(
    host: str = Query(default="", max_length=500),
    username: str = Query(default="", max_length=200),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    conditions = []
    params: dict = {}

    if host.strip():
        conditions.append("host ILIKE :host")
        params["host"] = f"%{host.strip()}%"
    if username.strip():
        conditions.append("username ILIKE :username")
        params["username"] = f"%{username.strip()}%"

    if not conditions:
        return SearchResponse(total=0, page=page, page_size=page_size, rows=[])

    where = " AND ".join(conditions)
    offset = (page - 1) * page_size

    count_result = await db.execute(text(f"SELECT COUNT(*) FROM credentials WHERE {where}"), params)
    total = count_result.scalar() or 0

    data_result = await db.execute(
        text(
            f"SELECT host, username, password FROM credentials "
            f"WHERE {where} ORDER BY host LIMIT :limit OFFSET :offset"
        ),
        {**params, "limit": page_size, "offset": offset},
    )
    rows = [
        CredentialRow(host=r[0], username=r[1], password=r[2])
        for r in data_result.fetchall()
    ]

    return SearchResponse(total=total, page=page, page_size=page_size, rows=rows)