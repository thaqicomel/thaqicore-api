from fastapi import APIRouter, Depends
import aiosqlite
from database import get_db
from models import UsageResponse
from middleware.api_key import verify_api_key
from config import RATE_LIMITS

router = APIRouter(tags=["usage"])


@router.get("/usage", response_model=UsageResponse)
async def get_usage(
    api_key: dict = Depends(verify_api_key),
    db: aiosqlite.Connection = Depends(get_db),
):
    cursor = await db.execute(
        "SELECT operation, COUNT(*) as cnt FROM operations_log WHERE api_key_id = ? GROUP BY operation",
        (api_key["id"],),
    )
    rows = await cursor.fetchall()
    breakdown = {r["operation"]: r["cnt"] for r in rows}
    total = sum(breakdown.values())

    return UsageResponse(
        tier=api_key["tier"],
        total_operations=total,
        limit_per_hour=RATE_LIMITS.get(api_key["tier"], 1000),
        breakdown=breakdown,
    )
