import json
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
import aiosqlite
from database import get_db
from models import MemoryStore, MemoryRecall, MemoryResponse, MemoryStatus, MemoryStatusSystem
from middleware.rate_limit import check_rate_limit

router = APIRouter(prefix="/memory", tags=["memory"])


async def log_operation(db, api_key_id: int, operation: str):
    await db.execute(
        "INSERT INTO operations_log (api_key_id, operation) VALUES (?, ?)",
        (api_key_id, operation),
    )


@router.post("/store", response_model=MemoryResponse)
async def store_memory(
    data: MemoryStore,
    api_key: dict = Depends(check_rate_limit),
    db: aiosqlite.Connection = Depends(get_db),
):
    now = datetime.utcnow().isoformat()
    metadata = json.dumps(data.metadata or {})

    cursor = await db.execute(
        """INSERT INTO memories (api_key_id, user_id, system, content, metadata_json, significance, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (api_key["id"], data.user_id, data.system.value, data.content, metadata, data.significance.value, now, now),
    )
    memory_id = cursor.lastrowid
    await log_operation(db, api_key["id"], "store")
    await db.commit()

    return MemoryResponse(
        id=memory_id, user_id=data.user_id, system=data.system.value,
        content=data.content, significance=data.significance.value,
        decay_score=1.0, metadata=data.metadata, created_at=now, updated_at=now,
    )


@router.post("/recall", response_model=list[MemoryResponse])
async def recall_memories(
    data: MemoryRecall,
    api_key: dict = Depends(check_rate_limit),
    db: aiosqlite.Connection = Depends(get_db),
):
    query = "SELECT * FROM memories WHERE api_key_id = ? AND user_id = ?"
    params: list = [api_key["id"], data.user_id]

    if data.system:
        query += " AND system = ?"
        params.append(data.system.value)
    if data.significance:
        query += " AND significance = ?"
        params.append(data.significance.value)
    if data.recency_days:
        cutoff = (datetime.utcnow() - timedelta(days=data.recency_days)).isoformat()
        query += " AND created_at >= ?"
        params.append(cutoff)

    query += " ORDER BY decay_score DESC, updated_at DESC LIMIT ?"
    params.append(data.limit)

    cursor = await db.execute(query, params)
    rows = await cursor.fetchall()
    await log_operation(db, api_key["id"], "recall")
    await db.commit()

    return [
        MemoryResponse(
            id=r["id"], user_id=r["user_id"], system=r["system"],
            content=r["content"], significance=r["significance"],
            decay_score=r["decay_score"],
            metadata=json.loads(r["metadata_json"]) if r["metadata_json"] else None,
            created_at=r["created_at"], updated_at=r["updated_at"],
        )
        for r in rows
    ]


@router.get("/{user_id}/status", response_model=MemoryStatus)
async def memory_status(
    user_id: str,
    api_key: dict = Depends(check_rate_limit),
    db: aiosqlite.Connection = Depends(get_db),
):
    cursor = await db.execute(
        """SELECT system, COUNT(*) as count, AVG(decay_score) as avg_decay
           FROM memories WHERE api_key_id = ? AND user_id = ?
           GROUP BY system""",
        (api_key["id"], user_id),
    )
    rows = await cursor.fetchall()

    systems = [MemoryStatusSystem(system=r["system"], count=r["count"], avg_decay=r["avg_decay"]) for r in rows]
    total = sum(s.count for s in systems)

    return MemoryStatus(user_id=user_id, total_memories=total, systems=systems)


@router.delete("/{user_id}/{memory_id}")
async def delete_memory(
    user_id: str, memory_id: int,
    api_key: dict = Depends(check_rate_limit),
    db: aiosqlite.Connection = Depends(get_db),
):
    cursor = await db.execute(
        "DELETE FROM memories WHERE id = ? AND api_key_id = ? AND user_id = ?",
        (memory_id, api_key["id"], user_id),
    )
    await db.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Memory not found")
    return {"deleted": memory_id}
