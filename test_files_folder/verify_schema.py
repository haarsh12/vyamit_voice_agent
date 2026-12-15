#!/usr/bin/env python3
"""Verify database schema after migrations."""

import asyncio
from app.db.session import get_session_factory
from sqlalchemy import text


async def verify_schema():
    """Verify tables, extensions, and indexes."""
    factory = get_session_factory()
    if factory is None:
        print("❌ Database not configured")
        return False
    
    try:
        async with factory() as session:
            # Check tables
            result = await session.execute(text("""
                SELECT tablename FROM pg_tables 
                WHERE schemaname = 'public' 
                ORDER BY tablename
            """))
            tables = [row[0] for row in result]
            
            print(f"\n📊 Total tables created: {len(tables)}")
            print("\n✅ Tables:")
            for table in tables:
                print(f"   • {table}")
            
            # Check pgvector extension
            vector_check = await session.execute(text("""
                SELECT EXISTS (
                    SELECT 1 FROM pg_extension WHERE extname = 'vector'
                )
            """))
            has_vector = vector_check.scalar()
            
            print(f"\n🔧 pgvector extension: {'✅ Enabled' if has_vector else '❌ Not enabled'}")
            
            # Check HNSW index
            index_check = await session.execute(text("""
                SELECT EXISTS (
                    SELECT 1 FROM pg_indexes 
                    WHERE schemaname = 'public' 
                    AND indexname LIKE '%embedding%'
                )
            """))
            has_index = index_check.scalar()
            
            print(f"🔍 Vector index: {'✅ Created' if has_index else '❌ Not found'}")
            
            # Check alembic version
            version_check = await session.execute(text("""
                SELECT version_num FROM alembic_version
            """))
            version = version_check.scalar()
            
            print(f"\n📌 Current migration: {version}")
            
            # Count rows in key tables
            print("\n📈 Table Statistics:")
            for table in ['users', 'items', 'customers', 'bills']:
                if table in tables:
                    count_result = await session.execute(text(f"SELECT COUNT(*) FROM {table}"))
                    count = count_result.scalar()
                    print(f"   • {table}: {count} rows")
            
            return True
            
    except Exception as e:
        print(f"❌ Verification failed: {e}")
        return False


if __name__ == "__main__":
    success = asyncio.run(verify_schema())
    exit(0 if success else 1)
