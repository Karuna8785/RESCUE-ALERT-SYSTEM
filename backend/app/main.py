import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.core.rate_limit import InMemoryRateLimiter, RateLimitMiddleware
from app.db.base import Base
from app.db.init_db import seed_database
from app.db.session import SessionLocal, engine
import app.models  # noqa: F401
from app.services.emergency_service import process_expired_verifications

settings = get_settings()
rate_limiter = InMemoryRateLimiter(
    max_requests=settings.RATE_LIMIT_REQUESTS,
    window_seconds=settings.RATE_LIMIT_WINDOW_SECONDS,
)


async def _escalation_watchdog(stop_event: asyncio.Event) -> None:
    """Background loop ensuring unresponsive countdowns escalate automatically."""
    while not stop_event.is_set():
        try:
            db = SessionLocal()
            try:
                process_expired_verifications(db)
            finally:
                db.close()
        except Exception:
            pass
        try:
            await asyncio.wait_for(stop_event.wait(), timeout=3.0)
        except asyncio.TimeoutError:
            continue


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()

    stop_event = asyncio.Event()
    watchdog_task = asyncio.create_task(_escalation_watchdog(stop_event))
    try:
        yield
    finally:
        stop_event.set()
        await watchdog_task


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-Based Automatic Emergency Detection and Smart Rescue Alert System",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RateLimitMiddleware, limiter=rate_limiter)

app.include_router(api_router, prefix="/api")


@app.get("/health")
@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }
