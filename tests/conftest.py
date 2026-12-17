"""Pytest configuration and fixtures."""

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from notacerta.db.models import Base
from notacerta.db.repository import Repository
from notacerta.main import app, get_repository

# Test database URL (uses in-memory SQLite for tests)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture(scope="function")
async def test_engine() -> create_async_engine:
    """Create test database engine."""
    engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def test_session_maker(test_engine: create_async_engine) -> async_sessionmaker[AsyncSession]:
    """Create test session maker."""
    return async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)


@pytest_asyncio.fixture(scope="function")
async def test_repository(test_session_maker: async_sessionmaker[AsyncSession]) -> Repository:
    """Create test repository."""
    return Repository(test_session_maker)


@pytest_asyncio.fixture(scope="function")
async def async_client(test_session_maker: async_sessionmaker[AsyncSession]) -> AsyncClient:
    """Create async test client with overridden dependencies."""

    # Override the repository dependency
    def override_get_repository() -> Repository:
        return Repository(test_session_maker)

    app.dependency_overrides[get_repository] = override_get_repository

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()
