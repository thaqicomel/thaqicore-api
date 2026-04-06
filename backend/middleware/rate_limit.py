from datetime import datetime, timedelta
from fastapi import HTTPException, Depends
import aiosqlite
from database import get_db
from middleware.api_key import verify_api_key
from config import RATE_LIMITS


async def check_rate_limit(
    api_key: dict = Depends(verify_api_key),
    db: aiosqlite.Connection = Depends(get_db),
):
    key_id = api_key["id"]
    tier = api_key["tier"]
    limit = RATE_LIMITS.get(tier, RATE_LIMITS["free"])
    now = datetime.utcnow()
    one_hour_ago = now - timedelta(hours=1)

    cursor = await db.execute(
        "SELECT operations_count, window_start FROM rate_limits WHERE api_key_id = ?",
        (key_id,),
    )
    row = await cursor.fetchone()

    if row is None:
        await db.execute(
            "INSERT INTO rate_limits (api_key_id, operations_count, window_start) VALUES (?, 1, ?)",
            (key_id, now.isoformat()),
        )
        await db.commit()
        return api_key

    window_start = datetime.fromisoformat(row["window_start"])
    if window_start < one_hour_ago:
        await db.execute(
            "UPDATE rate_limits SET operations_count = 1, window_start = ? WHERE api_key_id = ?",
            (now.isoformat(), key_id),
        )
        await db.commit()
        return api_key

    if row["operations_count"] >= limit:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. {tier} tier allows {limit} operations/hour.",
        )

    await db.execute(
        "UPDATE rate_limits SET operations_count = operations_count + 1 WHERE api_key_id = ?",
        (key_id,),
    )
    await db.commit()
    return api_key
