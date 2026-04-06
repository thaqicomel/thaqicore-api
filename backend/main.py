from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from routes import auth, memory, consolidate, agents, usage

app = FastAPI(
    title="thaqicore API",
    description="Memory-as-a-Service — give any AI app persistent cognitive memory",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(memory.router)
app.include_router(consolidate.router)
app.include_router(agents.router)
app.include_router(usage.router)


@app.on_event("startup")
async def startup():
    await init_db()


@app.get("/")
async def root():
    return {
        "service": "thaqicore API",
        "version": "0.1.0",
        "docs": "/docs",
        "description": "Memory-as-a-Service for AI applications",
    }
