"""Async PostgreSQL session management with explicit readiness checks."""

from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from functools import lru_cache

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from sqlalchemy.sql import text

from app.config.settings import Settings, get_settings


class DatabaseUnavailableError(RuntimeError):
    """Raised when a protected operation is attempted without a configured database."""


@lru_cache
def get_engine() -> AsyncEngine | None:
    settings = get_settings()
    database_url = settings.async_database_url
    if database_url is None:
        return None
    
    # Production-grade connection pool configuration
    # Optimized for Supabase Supavisor pooler (transaction mode)
    pool_config = {
        # Pre-ping ensures connections are alive before use
        "pool_pre_ping": True,
        
        # Recycle connections every 5 minutes to avoid stale connections
        # Supabase pooler has a 10-minute idle timeout
        "pool_recycle": 300,
        
        # Core pool size: number of connections kept open
        # For Supabase free tier: max 60 concurrent connections
        # Reserve 10 for admin/migrations, 50 for API pool
        "pool_size": 10,  # Persistent connections per worker
        
        # Max overflow: additional connections under load
        # Total max = pool_size + max_overflow per worker process
        "max_overflow": 15,  # Burst capacity
        
        # Connection timeout: wait time before giving up
        "pool_timeout": 30,
        
        # Supabase-specific connection arguments
        "connect_args": {
            # Command timeout for long-running queries
            "command_timeout": 60,
            
            # Disable statement cache for Supabase Supavisor
            # Required for transaction pooling mode
            "statement_cache_size": 0,
            
            # Connection timeout at driver level
            "timeout": 30,
            
            # Server settings for better performance
            "server_settings": {
                # Set timezone to UTC for consistency
                "timezone": "UTC",
                
                # JIT can slow down first query, disable for predictable latency
                "jit": "off",
            },
        },
        
        # Echo SQL for debugging (disable in production)
        "echo": False,
        
        # Pool checkout/return messages are extremely noisy on mobile screens
        # that refresh inventory and GST together. Keep them off by default so
        # actual API and voice failures remain visible in the local console.
        "echo_pool": False,
    }
    
    return create_async_engine(database_url, **pool_config)


@lru_cache
def get_session_factory() -> async_sessionmaker[AsyncSession] | None:
    engine = get_engine()
    if engine is None:
        return None
    return async_sessionmaker(engine, expire_on_commit=False, autoflush=False)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for routes that require PostgreSQL."""

    session_factory = get_session_factory()
    if session_factory is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not configured.",
        )
    async with session_factory() as session:
        yield session


@asynccontextmanager
async def get_agent_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Create an event-loop-local database session for an AgentServer job.

    LiveKit starts each dispatched job in its own asyncio event loop. asyncpg
    connections from the API's cached pool are bound to their original loop,
    so sharing that pool makes a job crash before its agent session starts.
    NullPool deliberately creates no reusable cross-loop connections.
    """

    database_url = get_settings().require_database()
    engine = create_async_engine(
        database_url,
        poolclass=NullPool,
        pool_reset_on_return=None,
        connect_args={"command_timeout": 30, "statement_cache_size": 0},
    )
    factory = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)
    session = factory()
    try:
        yield session
    finally:
        try:
            await session.close()
        except Exception:
            pass
        try:
            await engine.dispose()
        except Exception:
            pass


async def database_is_ready(settings: Settings | None = None) -> bool:
    """Perform a small connection check without exposing connection details."""

    _ = settings
    session_factory = get_session_factory()
    if session_factory is None:
        return False
    try:
        async with session_factory() as session:
            await session.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
