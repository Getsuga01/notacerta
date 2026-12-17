import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.pool import NullPool
from notacerta.db.models import Base, ValidationReport, RuleVersion, BatchJob

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

async def test():
    # This mimics the test_engine fixture
    engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
    async with engine.begin() as conn:
        print("Creating tables...")
        await conn.run_sync(Base.metadata.create_all)
        print("Tables created")
    
    # This mimics the test_session_maker fixture
    session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    # Now try to use the session
    async with session_maker() as session:
        from sqlalchemy import select
        from notacerta.db.models import ValidationReport
        result = await session.execute(select(ValidationReport))
        print("Query succeeded!")
    
    await engine.dispose()

asyncio.run(test())