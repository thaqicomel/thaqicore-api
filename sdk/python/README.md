# thaqicore Python SDK

Coming soon.

```bash
pip install thaqicore
```

```python
from thaqicore import ThaqiCore

tc = ThaqiCore(api_key="tc_your_key")

# Store a memory
tc.store(user_id="user_123", system="semantic", content="Prefers Python")

# Recall memories
memories = tc.recall(user_id="user_123", system="semantic", limit=5)

# Consolidate
result = tc.consolidate(user_id="user_123")
```
