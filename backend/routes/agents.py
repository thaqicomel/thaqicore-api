import json
from fastapi import APIRouter, Depends
import aiosqlite
from database import get_db
from models import AgentRun, AgentRunResponse
from middleware.rate_limit import check_rate_limit
from config import COGNITIVE_SYSTEMS

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("/run", response_model=AgentRunResponse)
async def run_agent(
    data: AgentRun,
    api_key: dict = Depends(check_rate_limit),
    db: aiosqlite.Connection = Depends(get_db),
):
    """Assemble memory context for an agent. Does not call an LLM — returns
    the relevant memories so the caller can inject them into their own LLM call."""

    systems_to_query = [s.value for s in data.systems] if data.systems else COGNITIVE_SYSTEMS

    memory_context = {}
    for system in systems_to_query:
        cursor = await db.execute(
            """SELECT content, significance, decay_score FROM memories
               WHERE api_key_id = ? AND user_id = ? AND system = ? AND decay_score > 0.2
               ORDER BY decay_score DESC LIMIT 20""",
            (api_key["id"], data.user_id, system),
        )
        rows = await cursor.fetchall()
        if rows:
            memory_context[system] = [
                {"content": r["content"], "significance": r["significance"], "decay_score": r["decay_score"]}
                for r in rows
            ]

    await db.execute(
        "INSERT INTO operations_log (api_key_id, operation) VALUES (?, ?)",
        (api_key["id"], "agent_run"),
    )
    await db.commit()

    return AgentRunResponse(user_id=data.user_id, memory_context=memory_context)
