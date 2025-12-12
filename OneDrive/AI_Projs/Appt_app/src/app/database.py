from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from .config import get_settings
from .models.base import Base


def get_engine() -> AsyncEngine:
    settings = get_settings()
    database_url = settings.DATABASE_URL
    return create_async_engine(database_url, echo=settings.DEBUG)


engine: AsyncEngine = get_engine()

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    class_=AsyncSession,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that yields an AsyncSession.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            # session context manager will handle close
            pass


async def create_tables() -> None:
    """
    Create all tables for the current metadata.

    For now this will just ensure the DB file exists and tables are created
    once you define models.
    """
    # Import models so they are registered on Base.metadata
    from . import models  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
