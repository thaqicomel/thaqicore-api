# thaqicore API

Memory-as-a-Service — give any AI app persistent cognitive memory via REST endpoints.

## Quick Start

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://localhost:8000/docs for interactive API docs.

## API Endpoints

### Create an API key
```bash
curl -X POST http://localhost:8000/auth/api-key \
  -H "Content-Type: application/json" \
  -d '{"owner_email": "you@example.com"}'
```

### Store a memory
```bash
curl -X POST http://localhost:8000/memory/store \
  -H "X-API-Key: tc_your_key_here" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_123",
    "system": "semantic",
    "content": "User prefers Python over JavaScript",
    "significance": "high"
  }'
```

### Recall memories
```bash
curl -X POST http://localhost:8000/memory/recall \
  -H "X-API-Key: tc_your_key_here" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_123",
    "system": "semantic",
    "limit": 5
  }'
```

### Get memory status
```bash
curl http://localhost:8000/memory/user_123/status \
  -H "X-API-Key: tc_your_key_here"
```

### Consolidate (decay + prune)
```bash
curl -X POST http://localhost:8000/memory/consolidate \
  -H "X-API-Key: tc_your_key_here" \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user_123"}'
```

### Check usage
```bash
curl http://localhost:8000/usage \
  -H "X-API-Key: tc_your_key_here"
```

## Cognitive Systems

| System | Purpose |
|--------|---------|
| identity | Sense of self, personality |
| working-memory | Session buffer (limited capacity) |
| episodic | Timestamped experiences |
| semantic | Facts and preferences |
| procedural | How-to workflows |
| prospective | Future intentions |
| emotional | Sentiment tags |
| consolidation | Session digests |
| forgetting | Decay tracking |
| metacognition | Confidence scores |

## License

MIT
