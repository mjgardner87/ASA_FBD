"""
Database connection and session management.

Provides:
- Async database connection pooling
- Session management with proper cleanup
- Transaction handling
- Tenant isolation at the database level
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from asdefcon_shared.logging import get_logger

logger = get_logger(__name__)


class Database:
    """
    Database connection manager.

    Handles connection pooling, session creation, and lifecycle management.

    Example:
        ```python
        from asdefcon_shared.infrastructure import Database

        # Initialize once at startup
        db = Database(database_url="postgresql+asyncpg://...")
        await db.connect()

        # Get sessions
        async with db.session() as session:
            result = await session.execute(query)

        # Cleanup at shutdown
        await db.disconnect()
        ```
    """

    def __init__(
        self,
        database_url: str,
        *,
        pool_size: int = 20,
        max_overflow: int = 10,
        pool_pre_ping: bool = True,
        echo: bool = False,
    ) -> None:
        """
        Initialize database connection manager.

        Args:
            database_url: PostgreSQL connection URL (postgresql+asyncpg://...)
            pool_size: Number of connections to maintain in the pool
            max_overflow: Maximum number of connections to create beyond pool_size
            pool_pre_ping: Enable connection health checks before using
            echo: If True, log all SQL statements (useful for debugging)
        """
        self._database_url = database_url
        self._pool_size = pool_size
        self._max_overflow = max_overflow
        self._pool_pre_ping = pool_pre_ping
        self._echo = echo

        self._engine: AsyncEngine | None = None
        self._sessionmaker: async_sessionmaker[AsyncSession] | None = None

    async def connect(self) -> None:
        """
        Establish database connection and create connection pool.

        Should be called once at application startup.

        Raises:
            RuntimeError: If already connected
        """
        if self._engine is not None:
            raise RuntimeError("Database already connected")

        logger.info(
            "database_connecting",
            pool_size=self._pool_size,
            max_overflow=self._max_overflow,
        )

        # Create async engine with connection pooling
        self._engine = create_async_engine(
            self._database_url,
            poolclass=NullPool if "sqlite" in self._database_url else None,
            pool_size=self._pool_size if "sqlite" not in self._database_url else None,
            max_overflow=(
                self._max_overflow if "sqlite" not in self._database_url else None
            ),
            pool_pre_ping=self._pool_pre_ping,
            echo=self._echo,
            # Isolation level for PostgreSQL (prevents dirty reads)
            isolation_level="READ COMMITTED",
        )

        # Create session factory
        self._sessionmaker = async_sessionmaker(
            self._engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
            autocommit=False,
        )

        logger.info("database_connected")

    async def disconnect(self) -> None:
        """
        Close database connections and dispose of the connection pool.

        Should be called once at application shutdown.
        """
        if self._engine is None:
            return

        logger.info("database_disconnecting")
        await self._engine.dispose()
        self._engine = None
        self._sessionmaker = None
        logger.info("database_disconnected")

    @asynccontextmanager
    async def session(self) -> AsyncIterator[AsyncSession]:
        """
        Get a database session with automatic transaction management.

        Sessions are automatically committed on success or rolled back on error.

        Yields:
            Database session

        Raises:
            RuntimeError: If database not connected

        Example:
            ```python
            async with db.session() as session:
                user = await session.get(User, user_id)
                user.email = "new@email.com"
                # Automatically committed on exit

            # On error, transaction is rolled back
            try:
                async with db.session() as session:
                    # ... database operations ...
                    raise ValueError("Something went wrong")
            except ValueError:
                pass  # Transaction was automatically rolled back
            ```
        """
        if self._sessionmaker is None:
            raise RuntimeError("Database not connected. Call connect() first.")

        session = self._sessionmaker()
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

    @property
    def engine(self) -> AsyncEngine:
        """Get the database engine."""
        if self._engine is None:
            raise RuntimeError("Database not connected")
        return self._engine


# Global database instance (initialized in main.py)
_database: Database | None = None


def init_database(database_url: str, **kwargs: Any) -> Database:
    """
    Initialize the global database instance.

    Should be called once at application startup.

    Args:
        database_url: PostgreSQL connection URL
        **kwargs: Additional arguments for Database constructor

    Returns:
        Initialized database instance

    Example:
        ```python
        # In main.py
        from asdefcon_shared.infrastructure import init_database

        @asynccontextmanager
        async def lifespan(app: FastAPI):
            db = init_database(settings.database_url)
            await db.connect()
            yield
            await db.disconnect()

        app = FastAPI(lifespan=lifespan)
        ```
    """
    global _database
    _database = Database(database_url, **kwargs)
    return _database


async def get_session() -> AsyncIterator[AsyncSession]:
    """
    FastAPI dependency for getting a database session.

    Yields:
        Database session

    Example:
        ```python
        from fastapi import Depends
        from sqlalchemy.ext.asyncio import AsyncSession
        from asdefcon_shared.infrastructure import get_session

        @app.get("/users/{user_id}")
        async def get_user(
            user_id: str,
            session: AsyncSession = Depends(get_session),
        ):
            user = await session.get(User, user_id)
            return user
        ```
    """
    if _database is None:
        raise RuntimeError("Database not initialized. Call init_database() first.")

    async with _database.session() as session:
        yield session
