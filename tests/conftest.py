"""Pytest configuration and fixtures."""

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

# Import all models first to register them with Base.metadata
from notacerta.db.models import Base, ValidationReport, RuleVersion, BatchJob
from notacerta.db.repository import Repository, get_repository, get_schema_validator, get_rule_engine, get_report_generator
from notacerta.main import app
from notacerta.validators.schema_validator import SchemaValidator
from notacerta.rules.engine import RuleEngine
from notacerta.report.generator import ReportGenerator

# Test database URL (uses file-based SQLite for tests to persist tables across connections)
import tempfile
import os

# Create a temporary file for the test database
_test_db_fd, _test_db_path = tempfile.mkstemp(suffix='.db', prefix='test_notacerta_')
os.close(_test_db_fd)
TEST_DATABASE_URL = f"sqlite+aiosqlite:///{_test_db_path}"


@pytest_asyncio.fixture(scope="function")
async def test_engine() -> create_async_engine:
    """Create test database engine."""
    # Import models here to ensure they're registered with Base.metadata
    from notacerta.db.models import Base, ValidationReport, RuleVersion, BatchJob
    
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
def test_schema_validator() -> SchemaValidator:
    """Create test schema validator."""
    return SchemaValidator("schemas/nfe_v4.00.xsd")


@pytest_asyncio.fixture(scope="function")
def test_rule_engine() -> RuleEngine:
    """Create test rule engine."""
    return RuleEngine(rule_version="1.60")


@pytest_asyncio.fixture(scope="function")
def test_report_generator() -> ReportGenerator:
    """Create test report generator."""
    return ReportGenerator()


@pytest_asyncio.fixture(scope="function")
async def async_client(
    test_session_maker: async_sessionmaker[AsyncSession],
    test_schema_validator: SchemaValidator,
    test_rule_engine: RuleEngine,
    test_report_generator: ReportGenerator,
) -> AsyncClient:
    """Create async test client with overridden dependencies."""

    # Override the repository dependency
    def override_get_repository() -> Repository:
        return Repository(test_session_maker)

    def override_get_schema_validator() -> SchemaValidator:
        return test_schema_validator

    def override_get_rule_engine() -> RuleEngine:
        return test_rule_engine

    def override_get_report_generator() -> ReportGenerator:
        return test_report_generator

    app.dependency_overrides[get_repository] = override_get_repository
    app.dependency_overrides[get_schema_validator] = override_get_schema_validator
    app.dependency_overrides[get_rule_engine] = override_get_rule_engine
    app.dependency_overrides[get_report_generator] = override_get_report_generator

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()
