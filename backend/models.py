from pydantic import BaseModel
from typing import Optional
from enum import Enum


class CognitiveSystem(str, Enum):
    identity = "identity"
    working_memory = "working-memory"
    episodic = "episodic"
    semantic = "semantic"
    procedural = "procedural"
    prospective = "prospective"
    emotional = "emotional"
    consolidation = "consolidation"
    forgetting = "forgetting"
    metacognition = "metacognition"


class Significance(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


# Auth
class ApiKeyCreate(BaseModel):
    owner_email: str

class ApiKeyResponse(BaseModel):
    api_key: str
    prefix: str
    tier: str
    message: str = "Save this key — it won't be shown again"


# Memory
class MemoryStore(BaseModel):
    user_id: str
    system: CognitiveSystem
    content: str
    significance: Significance = Significance.medium
    metadata: Optional[dict] = None

class MemoryRecall(BaseModel):
    user_id: str
    system: Optional[CognitiveSystem] = None
    significance: Optional[Significance] = None
    limit: int = 10
    recency_days: Optional[int] = None

class MemoryResponse(BaseModel):
    id: int
    user_id: str
    system: str
    content: str
    significance: str
    decay_score: float
    metadata: Optional[dict] = None
    created_at: str
    updated_at: str

class MemoryStatusSystem(BaseModel):
    system: str
    count: int
    avg_decay: Optional[float] = None

class MemoryStatus(BaseModel):
    user_id: str
    total_memories: int
    systems: list[MemoryStatusSystem]


# Consolidation
class ConsolidateRequest(BaseModel):
    user_id: str

class ConsolidateResponse(BaseModel):
    user_id: str
    decayed: int
    removed: int
    total_remaining: int


# Agents
class AgentRun(BaseModel):
    user_id: str
    agent_definition: str
    systems: Optional[list[CognitiveSystem]] = None

class AgentRunResponse(BaseModel):
    user_id: str
    memory_context: dict


# Usage
class UsageResponse(BaseModel):
    tier: str
    total_operations: int
    limit_per_hour: int
    breakdown: dict
