import hashlib
from fastapi import Header, HTTPException, Depends
import aiosqlite
from database import get_db


def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


async def verify_api_key(
    x_api_key: str = Header(..., alias="X-API-Key"),
    db: aiosqlite.Connection = Depends(get_db),
):
    key_hash = hash_key(x_api_key)
    cursor = await db.execute(
        "SELECT id, tier FROM api_keys WHERE key_hash = ?", (key_hash,)
    )
    row = await cursor.fetchone()
    if not row:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return {"id": row["id"], "tier": row["tier"]}
