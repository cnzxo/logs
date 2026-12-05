import asyncio
import os
import glob
import traceback
from datetime import datetime, timezone

from sqlalchemy import text

from app.database import async_session, engine

BATCH_SIZE = 10000


async def run_import(log_id: int) -> None:
    data_dir = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "data",
    )
    files = sorted(glob.glob(os.path.join(data_dir, "*.txt")))

    async with async_session() as session:
        # Mark log as running
        await session.execute(
            text("UPDATE import_logs SET status = 'running', started_at = :now WHERE id = :id"),
            {"now": datetime.now(timezone.utc), "id": log_id},
        )
        await session.commit()

        total_inserted = 0
        total_files = len(files)

        try:
            for filepath in files:
                basename = os.path.basename(filepath)
                rows = _parse_file(filepath)

                if not rows:
                    continue

                # Insert in batches
                for i in range(0, len(rows), BATCH_SIZE):
                    batch = rows[i : i + BATCH_SIZE]
                    vals = []
                    params = {}
                    for j, r in enumerate(batch):
                        idx = len(params)
                        vals.append(
                            f"(:h{idx}, :u{idx}, :p{idx}, :s{idx})"
                        )
                        params[f"h{idx}"] = r["host"]
                        params[f"u{idx}"] = r["username"]
                        params[f"p{idx}"] = r["password"]
                        params[f"s{idx}"] = basename

                    sql = (
                        "INSERT INTO credentials (host, username, password, source_file) "
                        "VALUES " + ", ".join(vals)
                    )
                    await session.execute(text(sql), params)
                    total_inserted += len(batch)
                    await session.commit()

                await asyncio.sleep(0)  # Yield to event loop

            # Mark success
            await session.execute(
                text(
                    "UPDATE import_logs SET status = 'success', total_rows = :total, "
                    "inserted_rows = :ins, finished_at = :now WHERE id = :id"
                ),
                {
                    "total": total_files,
                    "ins": total_inserted,
                    "now": datetime.now(timezone.utc),
                    "id": log_id,
                },
            )
            await session.commit()

        except Exception as e:
            await session.execute(
                text(
                    "UPDATE import_logs SET status = 'failed', error_message = :err, "
                    "finished_at = :now WHERE id = :id"
                ),
                {"err": traceback.format_exc(), "now": datetime.now(timezone.utc), "id": log_id},
            )
            await session.commit()


def _parse_file(filepath: str) -> list[dict]:
    rows = []
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            if len(parts) < 3:
                continue
            rows.append(
                {
                    "host": parts[0].strip(),
                    "username": parts[1].strip(),
                    "password": parts[2].strip(),
                }
            )
    return rows