import secrets
from fastapi import APIRouter, Depends
import aiosqlite
from database import get_db
from models import ApiKeyCreate, ApiKeyResponse
from middleware.api_key import hash_key

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/api-key", response_model=ApiKeyResponse)
async def create_api_key(data: ApiKeyCreate, db: aiosqlite.Connection = Depends(get_db)):
    raw_key = f"tc_{secrets.token_urlsafe(32)}"
    prefix = raw_key[:10]
    key_hash = hash_key(raw_key)

    await db.execute(
        "INSERT INTO api_keys (key_hash, key_prefix, owner_email, tier) VALUES (?, ?, ?, ?)",
        (key_hash, prefix, data.owner_email, "free"),
    )
    await db.commit()

    return ApiKeyResponse(api_key=raw_key, prefix=prefix, tier="free")
