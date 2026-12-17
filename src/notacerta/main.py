"""NotaCerta NF-e Validator - FastAPI Application."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from dataclasses import dataclass

import redis.asyncio as redis
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from notacerta.api.routes import router
from notacerta.config import settings
from notacerta.db.repository import Repository


@dataclass
class AppState:
    """Application state container."""

    engine: AsyncEngine | None = None
    async_session_maker: async_sessionmaker[AsyncSession] | None = None
    redis_client: redis.Redis | None = None
    repository: Repository | None = None


app_state = AppState()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan - startup and shutdown."""
    # Startup
    engine = create_async_engine(settings.database_url, echo=settings.debug, pool_pre_ping=True)
    app_state.engine = engine
    app_state.async_session_maker = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    app_state.redis_client = redis.from_url(
        settings.redis_url, encoding="utf-8", decode_responses=True
    )
    app_state.repository = Repository(app_state.async_session_maker)

    # Test connections
    async with engine.begin() as conn:
        await conn.run_sync(lambda _: None)
    await app_state.redis_client.ping()

    yield

    # Shutdown
    if app_state.redis_client:
        await app_state.redis_client.close()
    if app_state.engine:
        await app_state.engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/ready")
async def readiness_check() -> dict[str, str]:
    """Readiness check - verifies DB and Redis connectivity."""
    try:
        assert app_state.engine is not None
        assert app_state.redis_client is not None
        async with app_state.engine.begin() as conn:
            await conn.run_sync(lambda _: None)
        await app_state.redis_client.ping()
    except Exception as e:
        return {"status": "not ready", "error": str(e)}
    else:
        return {"status": "ready", "database": "connected", "redis": "connected"}


def get_repository() -> Repository:
    """Dependency to get repository instance."""
    assert app_state.repository is not None
    return app_state.repository


def get_redis() -> redis.Redis:
    """Dependency to get redis client."""
    assert app_state.redis_client is not None
    return app_state.redis_client
