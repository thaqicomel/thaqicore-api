from fastapi import APIRouter, Depends
import aiosqlite
from database import get_db
from models import ConsolidateRequest, ConsolidateResponse
from middleware.rate_limit import check_rate_limit

router = APIRouter(prefix="/memory", tags=["consolidation"])


@router.post("/consolidate", response_model=ConsolidateResponse)
async def consolidate(
    data: ConsolidateRequest,
    api_key: dict = Depends(check_rate_limit),
    db: aiosqlite.Connection = Depends(get_db),
):
    key_id = api_key["id"]

    # Apply decay: -0.1 to all non-critical memories
    await db.execute(
        """UPDATE memories SET decay_score = MAX(0, decay_score - 0.1), updated_at = CURRENT_TIMESTAMP
           WHERE api_key_id = ? AND user_id = ? AND significance != 'critical'""",
        (key_id, data.user_id),
    )

    # Count decayed (score decreased but still alive)
    cursor = await db.execute(
        "SELECT COUNT(*) as cnt FROM memories WHERE api_key_id = ? AND user_id = ? AND decay_score > 0 AND decay_score < 1.0",
        (key_id, data.user_id),
    )
    decayed = (await cursor.fetchone())["cnt"]

    # Remove memories with decay_score <= 0
    cursor = await db.execute(
        "DELETE FROM memories WHERE api_key_id = ? AND user_id = ? AND decay_score <= 0",
        (key_id, data.user_id),
    )
    removed = cursor.rowcount

    # Count remaining
    cursor = await db.execute(
        "SELECT COUNT(*) as cnt FROM memories WHERE api_key_id = ? AND user_id = ?",
        (key_id, data.user_id),
    )
    remaining = (await cursor.fetchone())["cnt"]

    # Log operation
    await db.execute(
        "INSERT INTO operations_log (api_key_id, operation) VALUES (?, ?)",
        (key_id, "consolidate"),
    )
    await db.commit()

    return ConsolidateResponse(
        user_id=data.user_id, decayed=decayed, removed=removed, total_remaining=remaining,
    )
