import os

DB_PATH = os.getenv("DB_PATH", "thaqicore_api.db")
API_KEY_SECRET = os.getenv("API_KEY_SECRET", "thaqicore-api-secret-change-me")

RATE_LIMITS = {
    "free": 1000,       # operations per hour
    "pro": 50000,
    "enterprise": 500000,
}

COGNITIVE_SYSTEMS = [
    "identity", "working-memory", "episodic", "semantic",
    "procedural", "prospective", "emotional",
    "consolidation", "forgetting", "metacognition",
]
