#!/usr/bin/env python3
"""Enable pgvector extension in Supabase."""

import asyncio
from app.db.session import get_session_factory
from sqlalchemy import text


async def enable_pgvector():
    """Enable the vector extension for semantic search."""
    factory = get_session_factory()
    if factory is None:
        print("❌ Database not configured")
        return False
    
    try:
        async with factory() as session:
            await session.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            await session.commit()
            print("✅ pgvector extension enabled successfully")
            return True
    except Exception as e:
        print(f"❌ Failed to enable pgvector: {e}")
        return False


if __name__ == "__main__":
    success = asyncio.run(enable_pgvector())
    exit(0 if success else 1)
