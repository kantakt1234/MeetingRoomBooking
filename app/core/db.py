from typing import Any, AsyncGenerator
import asyncio

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
from app.core.config import get_db_url


SQLALCHEMY_DATABASE_URL = get_db_url()

engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_timeout=5,
    connect_args={"timeout": 2}
)

async_session = async_sessionmaker(engine, expire_on_commit=False)


async def get_session() -> AsyncGenerator[AsyncSession, Any]:
    async with async_session() as session:
        yield session


async def check_db() -> bool:
    try:
        async with asyncio.timeout(6):
            async with engine.connect() as conn:
                await conn.execute(select(1))
        return True
    except Exception:
        return False