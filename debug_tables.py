import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool
from sqlalchemy import text
from notacerta.db.models import Base

async def test():
    TEST_DATABASE_URL = 'sqlite+aiosqlite:///:memory:'
    engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        result = await conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))
        tables = result.fetchall()
        print('Tables after create_all:', tables)
    await engine.dispose()

asyncio.run(test())