"""Test database connectivity and configuration."""
import asyncio
import sys
from pathlib import Path

# Add the backend_app to the path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.config.settings import Settings


async def test_database_connection():
    """Test connection to Supabase database."""
    print("=" * 60)
    print("🔍 TESTING DATABASE CONNECTION")
    print("=" * 60)
    
    settings = Settings()
    
    # Get database URL as string
    db_url = str(settings.database_url)
    if hasattr(settings.database_url, 'get_secret_value'):
        db_url = settings.database_url.get_secret_value()
    
    # Convert to asyncpg format
    if db_url.startswith('postgresql://'):
        db_url = db_url.replace('postgresql://', 'postgresql+asyncpg://', 1)
    
    # Print connection info (without password)
    safe_url = db_url.split('@')[1] if '@' in db_url else 'unknown'
    print(f"\n📍 Database Host: {safe_url.split('/')[0]}")
    print(f"🌍 Environment: {settings.app_env}")
    print(f"🔐 SSL Mode: {'require' if 'sslmode=require' in db_url else 'disabled'}")
    
    # Create engine for testing
    print("\n⏳ Creating database engine...")
    engine = create_async_engine(
        db_url,
        echo=False,
        pool_pre_ping=True,
    )
    
    try:
        # Test 1: Basic connection
        print("\n🔌 Test 1: Basic Connection")
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1 as test"))
            row = result.fetchone()
            if row and row[0] == 1:
                print("   ✅ Connection successful!")
            else:
                print("   ❌ Unexpected result")
                return False
        
        # Test 2: Database version
        print("\n🐘 Test 2: PostgreSQL Version")
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            print(f"   ✅ {version.split(',')[0]}")
        
        # Test 3: Check current database
        print("\n📊 Test 3: Current Database")
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT current_database()"))
            db_name = result.fetchone()[0]
            print(f"   ✅ Connected to database: {db_name}")
        
        # Test 4: Check schemas
        print("\n📁 Test 4: Available Schemas")
        async with engine.connect() as conn:
            result = await conn.execute(text("""
                SELECT schema_name 
                FROM information_schema.schemata 
                WHERE schema_name NOT IN ('information_schema', 'pg_catalog', 'pg_toast')
                ORDER BY schema_name
            """))
            schemas = [row[0] for row in result.fetchall()]
            if schemas:
                print(f"   ✅ Found {len(schemas)} schema(s): {', '.join(schemas)}")
            else:
                print("   ⚠️  No custom schemas found (this is normal for new databases)")
        
        # Test 5: Check tables in public schema
        print("\n📋 Test 5: Tables in Public Schema")
        async with engine.connect() as conn:
            result = await conn.execute(text("""
                SELECT tablename 
                FROM pg_tables 
                WHERE schemaname = 'public'
                ORDER BY tablename
            """))
            tables = [row[0] for row in result.fetchall()]
            if tables:
                print(f"   ✅ Found {len(tables)} table(s):")
                for table in tables[:10]:  # Show first 10
                    print(f"      • {table}")
                if len(tables) > 10:
                    print(f"      ... and {len(tables) - 10} more")
            else:
                print("   ⚠️  No tables found (database might need migrations)")
        
        # Test 6: Connection pool
        print("\n🏊 Test 6: Connection Pool")
        print(f"   ✅ Pool size: {engine.pool.size()}")
        print(f"   ✅ Pool timeout: {engine.pool.timeout()}s")
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED - DATABASE IS REACHABLE!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print("\n" + "=" * 60)
        print("❌ DATABASE CONNECTION FAILED")
        print("=" * 60)
        print(f"\n🔴 Error: {type(e).__name__}")
        print(f"📝 Message: {str(e)}")
        
        # Provide troubleshooting hints
        print("\n💡 Troubleshooting:")
        if "password authentication failed" in str(e).lower():
            print("   • Check DATABASE_URL password in .env file")
        elif "could not connect" in str(e).lower() or "connection refused" in str(e).lower():
            print("   • Check if Supabase project is paused")
            print("   • Visit: https://supabase.com/dashboard/project/dqlxigbpfubinsgefcgz")
            print("   • Click 'Resume' if the project is paused")
        elif "timeout" in str(e).lower():
            print("   • Check your internet connection")
            print("   • Supabase might be experiencing issues")
        else:
            print("   • Check .env file DATABASE_URL configuration")
            print("   • Verify Supabase project is active")
        
        return False
        
    finally:
        await engine.dispose()
        print("\n👋 Connection closed\n")


if __name__ == "__main__":
    try:
        result = asyncio.run(test_database_connection())
        sys.exit(0 if result else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n\n💥 Unexpected error: {e}")
        sys.exit(1)
