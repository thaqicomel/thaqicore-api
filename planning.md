# thaqicore-api — Planning

## Overview

**thaqicore-api** (Memory-as-a-Service) is a REST API that gives any AI application persistent cognitive memory via simple HTTP endpoints. Developers integrate it with API keys — no need to run the full thaqicore CLI. Think "Pinecone but for cognitive memory."

**Core repo:** [thaqicomel/thaqicore](https://github.com/thaqicomel/thaqicore) — the Go CLI whose cognitive model this API exposes as a service.

## Tech Stack

- **Backend:** FastAPI (Python)
- **Database:** SQLite (aiosqlite)
- **Auth:** API key (SHA256 hashed, `tc_` prefix)
- **Rate Limiting:** Per-key hourly window, tiered by plan
- **No frontend** — API-only service with auto-generated docs at `/docs`

## Architecture

```
Any AI App / Chatbot / Agent Framework
    ↕ REST API (X-API-Key header)
FastAPI Backend (port 8000)
    ↕
SQLite Database
    ├── api_keys (hashed)
    ├── memories (user_id × system × content)
    ├── operations_log (audit trail)
    └── rate_limits (hourly counters)
```

## User Personas

### Persona 1: AI App Developer
- Building a chatbot or AI assistant
- Wants to give their AI persistent memory without building a memory system
- Integrates via Python/Node/Go SDK or raw HTTP
- Cares about simple API, low latency, good docs

### Persona 2: Agent Framework Builder
- Building on LangChain, CrewAI, AutoGen, or custom framework
- Needs structured memory (not just vector embeddings)
- Wants cognitive systems (episodic, semantic, procedural) not just key-value
- Needs consolidation/decay to prevent memory bloat

### Persona 3: Solo Hacker / Prototyper
- Quick weekend project, wants memory in 5 minutes
- Uses curl or SDK, doesn't want to set up infrastructure
- Free tier is enough for prototyping

---

## User Stories

### API Key Management
- [ ] As a developer, I can create an API key by providing my email
- [ ] As a developer, I receive a `tc_` prefixed key that I store securely
- [ ] As a developer, my key is hashed (SHA256) at rest — raw key never stored
- [ ] As a developer, I can see my current plan tier (free/pro/enterprise)
- [ ] (Future) As a developer, I can rotate my API key
- [ ] (Future) As a developer, I can create multiple keys per project

### Storing Memories
- [ ] As a developer, I can store a memory with: user_id, system, content, significance
- [ ] As a developer, I can store to any of the 10 cognitive systems
- [ ] As a developer, significance levels are: critical, high, medium, low
- [ ] As a developer, each memory gets a UUID, timestamp, and initial decay score of 1.0
- [ ] As a developer, I can store metadata (arbitrary JSON) with a memory
- [ ] As a developer, critical memories are protected from decay

### Recalling Memories
- [ ] As a developer, I can recall memories for a user_id
- [ ] As a developer, I can filter recall by cognitive system
- [ ] As a developer, I can filter by significance level
- [ ] As a developer, I can limit number of results returned
- [ ] As a developer, I can sort by recency or relevance
- [ ] As a developer, recall updates the memory's last_accessed timestamp
- [ ] (Future) As a developer, I can do semantic search across memories

### Memory Status
- [ ] As a developer, I can get memory status for a user_id
- [ ] As a developer, status shows count per cognitive system
- [ ] As a developer, status shows total memories and average decay score
- [ ] As a developer, status shows last consolidation time

### Consolidation
- [ ] As a developer, I can trigger consolidation for a user_id
- [ ] As a developer, consolidation applies -0.1 decay to all non-critical memories
- [ ] As a developer, memories with decay score ≤ 0 are pruned (deleted)
- [ ] As a developer, I see a report: how many decayed, how many pruned
- [ ] (Future) As a developer, I can configure decay rate per system
- [ ] (Future) As a developer, consolidation merges similar episodic memories into semantic

### Deleting Memories
- [ ] As a developer, I can delete a specific memory by ID
- [ ] As a developer, I can delete all memories for a user_id
- [ ] As a developer, I can delete memories by system for a user_id

### Usage & Rate Limiting
- [ ] As a developer, I can check my usage (operation counts by type)
- [ ] As a developer, I see my rate limit tier and remaining requests
- [ ] As a developer, I get 429 errors when I exceed my rate limit
- [ ] As a developer, rate limits reset hourly

### Agent Execution (Future)
- [ ] As a developer, I can run an agent against a user's memory context
- [ ] As a developer, the agent receives relevant memories as context
- [ ] As a developer, agent output is returned with memory references

---

## User Flows

### Flow 1: Quick Start (5 minutes)
```
Developer reads docs → POST /auth/api-key with email
    → Receives tc_abc123... key
    → Store first memory:
        POST /memory/store
        X-API-Key: tc_abc123...
        { user_id: "user_1", system: "semantic", content: "Prefers Python" }
    → Recall it:
        POST /memory/recall
        { user_id: "user_1", system: "semantic", limit: 5 }
    → Gets back the memory with ID, timestamp, decay score
    → Integrates into their chatbot's context window
```

### Flow 2: Chatbot Integration
```
User chats with AI bot →
    Bot calls: POST /memory/recall { user_id, system: "semantic" }
    → Gets user preferences → Adds to LLM context
    → Bot responds with personalized answer
    → Bot calls: POST /memory/store { user_id, system: "episodic", content: "discussed X" }
    → Memory persists for next conversation
```

### Flow 3: Periodic Maintenance
```
Cron job runs nightly:
    For each active user:
        POST /memory/consolidate { user_id }
        → Decay scores decrease
        → Low-value memories pruned
        → Memory stays manageable
    Check usage: GET /usage
    → Monitor API call counts
```

### Flow 4: SDK Usage (Python)
```python
from thaqicore import ThaqiCore

tc = ThaqiCore(api_key="tc_your_key")

# In your chatbot handler:
async def handle_message(user_id, message):
    # Recall context
    memories = tc.recall(user_id=user_id, system="semantic", limit=10)
    context = "\n".join(m.content for m in memories)

    # Call LLM with memory context
    response = llm.chat(system=f"User context:\n{context}", user=message)

    # Store new memory from interaction
    tc.store(user_id=user_id, system="episodic", content=f"User asked about: {message}")

    return response
```

### Flow 5: Multi-System Memory
```
Store identity:
    POST /memory/store { system: "identity", content: "I am a helpful coding assistant named Aria" }

Store preference:
    POST /memory/store { system: "semantic", content: "User prefers Go over Python" }

Store procedure:
    POST /memory/store { system: "procedural", content: "When deploying: run tests → build → push → notify" }

Store intention:
    POST /memory/store { system: "prospective", content: "TODO: follow up on user's migration to k8s" }

Recall all systems:
    GET /memory/{user_id}/status → See memory distribution across systems
```

---

## 10 Cognitive Systems

| System | Purpose | Example Memory |
|--------|---------|----------------|
| identity | Sense of self, personality | "I am a friendly coding assistant" |
| working-memory | Session buffer (auto-clears) | "Currently discussing auth refactor" |
| episodic | Timestamped experiences | "On 2024-03-15, user debugged a CORS issue" |
| semantic | Facts and preferences | "User prefers tabs over spaces" |
| procedural | How-to workflows | "Deploy process: test → build → push" |
| prospective | Future intentions | "TODO: check if migration completed" |
| emotional | Sentiment tags | "User was frustrated about slow builds" |
| consolidation | Session digests | "Session summary: discussed auth, fixed 2 bugs" |
| forgetting | Decay tracking | "memory_123 decayed from 0.8 to 0.7" |
| metacognition | Confidence scores | "85% confident user prefers REST over GraphQL" |

---

## API Reference

```
POST   /auth/api-key                    Create API key
POST   /memory/store                    Store a memory
POST   /memory/recall                   Recall memories (with filters)
GET    /memory/{user_id}/status         Memory status per system
DELETE /memory/{memory_id}              Delete specific memory
POST   /memory/consolidate              Run decay + prune
GET    /usage                           Check API usage
GET    /health                          Health check
```

All endpoints (except /auth and /health) require `X-API-Key` header.

---

## Rate Limits

| Plan | Requests/Hour | Price |
|------|--------------|-------|
| Free | 1,000 | $0/mo |
| Pro | 50,000 | $19/mo |
| Enterprise | 500,000 | $99/mo |

---

## Monetization

### Revenue Model
- **Usage-based pricing** with generous free tier
- Upsell on request volume and premium features
- SDK packages drive adoption (pip, npm, go get)

### Premium Features (Pro+)
- Semantic search across memories (vector embeddings)
- Custom decay rates per cognitive system
- Webhooks on memory events
- Memory analytics dashboard
- Bulk import/export
- SLA guarantees

### Enterprise Features
- Dedicated instance
- Custom data retention policies
- SSO/SAML auth
- Audit logs
- Compliance certifications

---

## SDK Roadmap

### Python SDK (`pip install thaqicore`)
- [ ] ThaqiCore client class
- [ ] store(), recall(), consolidate(), status() methods
- [ ] Async support (aiohttp)
- [ ] Error handling with typed exceptions
- [ ] Retry with exponential backoff

### Node SDK (`npm install @thaqicore/sdk`)
- [ ] ThaqiCore class with constructor({ apiKey })
- [ ] store(), recall(), consolidate(), status() methods
- [ ] Promise-based API
- [ ] TypeScript type definitions
- [ ] fetch-based (no axios dependency)

### Go SDK (`go get github.com/thaqicomel/thaqicore-api/sdk/go`)
- [ ] Client struct with New(apiKey)
- [ ] Store(), Recall(), Consolidate(), Status() methods
- [ ] Context support for cancellation
- [ ] Structured error types

---

## Implementation Priority

### Phase 1: Core API (MVP)
1. API key creation and validation
2. Memory store endpoint
3. Memory recall with filters
4. Memory status endpoint
5. Rate limiting (hourly window)
6. Auto-generated OpenAPI docs at /docs

### Phase 2: Intelligence
7. Consolidation with Ebbinghaus decay curve
8. Memory deletion endpoints
9. Usage tracking and reporting
10. Operation audit log

### Phase 3: SDKs
11. Python SDK (publish to PyPI)
12. Node SDK (publish to npm)
13. Go SDK (publish to GitHub)
14. SDK documentation and examples

### Phase 4: Scale & Monetize
15. Billing integration (Stripe)
16. Semantic search (vector embeddings)
17. Webhooks
18. Analytics dashboard
19. PostgreSQL migration for production
20. Redis caching for hot memories
