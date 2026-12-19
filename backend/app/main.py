import os

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.api.events import router as events_router
from app.api.rules import router as rules_router

app = FastAPI(
    title="PulseOps API",
    version="0.1.0",
    description="Real-Time Operations & Fleet Monitoring Platform",
)

app.include_router(events_router)
app.include_router(rules_router)


@app.get("/health", tags=["ops"])
async def health() -> dict[str, str]:
    """Liveness probe."""
    return {"status": "ok"}


@app.get("/ready", tags=["ops"])
async def ready() -> JSONResponse:
    """Readiness probe (checks configuration/dependencies)."""
    db_url = os.getenv("DATABASE_URL")
    redis_url = os.getenv("REDIS_URL")
    return JSONResponse(
        status_code=200,
        content={
            "status": "ready",
            "database_configured": bool(db_url),
            "redis_configured": bool(redis_url),
        },
    )
