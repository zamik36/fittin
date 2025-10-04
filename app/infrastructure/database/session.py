"""
Database session management with async support.
Implements dependency injection pattern.
"""
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import settings


class DatabaseSessionManager:
    """
    Manages database connections and sessions.
    Follows Singleton pattern for engine management.
    """
    
    def __init__(self, database_url: str):
        self._engine = create_async_engine(
            database_url,
            echo=settings.debug,
            poolclass=NullPool if settings.environment == "test" else None,
            pool_pre_ping=True,
            pool_size=10,
            max_overflow=20,
        )
        self._session_factory = async_sessionmaker(
            bind=self._engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False,
        )
    
    async def close(self):
        """Close database connection."""
        await self._engine.dispose()
    
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """
        Dependency for getting database session.
        Implements context manager pattern.
        """
        async with self._session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()


session_manager = DatabaseSessionManager(settings.database_url)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for database session."""
    async for session in session_manager.get_session():
        yield session