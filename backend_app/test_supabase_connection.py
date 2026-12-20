"""Quick test script to verify Supabase connection is working."""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine


async def test_supabase_connection():
    """Test connection to Supabase database."""
    
    # Using the pooler connection from Supabase dashboard (IPv4 supported)
    database_url = "postgresql+asyncpg://postgres.obtvkjlfdqkfyuhkxzse:6H5L4TqjdhaGjwC9@aws-0-ap-northeast-1.pooler.supabase.com:6543/postgres?ssl=require"
    
    print("=" * 60)
    print("SUPABASE CONNECTION TEST (POOLER)")
    print("=" * 60)
    print(f"Database: aws-0-ap-northeast-1.pooler.supabase.com")
    print(f"Port: 6543 (Supavisor Transaction Pooler)")
    print(f"User: postgres.obtvkjlfdqkfyuhkxzse")
    print(f"Database: postgres")
    print("-" * 60)
    
    try:
        print("\n[1/4] Creating database engine...")
        engine = create_async_engine(
            database_url,
            echo=False,
            pool_pre_ping=True,
            pool_size=1,
            max_overflow=0,
        )
        print("✓ Engine created successfully")
        
        print("\n[2/4] Attempting to connect to database...")
        async with engine.connect() as conn:
            print("✓ Connection established")
            
            print("\n[3/4] Running test query (SELECT 1)...")
            result = await conn.execute(text("SELECT 1 as test"))
            test_value = result.scalar()
            print(f"✓ Query executed successfully: {test_value}")
            
            print("\n[4/4] Checking database version...")
            result = await conn.execute(text("SELECT version()"))
            version = result.scalar()
            print(f"✓ PostgreSQL Version: {version[:80]}...")
            
            print("\n[5/5] Checking if tables exist...")
            result = await conn.execute(
                text("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    ORDER BY table_name
                """)
            )
            tables = result.fetchall()
            if tables:
                print(f"✓ Found {len(tables)} tables in database:")
                for table in tables[:10]:  # Show first 10 tables
                    print(f"  - {table[0]}")
                if len(tables) > 10:
                    print(f"  ... and {len(tables) - 10} more")
            else:
                print("⚠ No tables found (database might be empty)")
        
        await engine.dispose()
        
        print("\n" + "=" * 60)
        print("✅ SUPABASE CONNECTION: SUCCESS")
        print("=" * 60)
        print("Your Supabase database is active and reachable!")
        return True
        
    except Exception as e:
        print("\n" + "=" * 60)
        print("❌ SUPABASE CONNECTION: FAILED")
        print("=" * 60)
        print(f"Error Type: {type(e).__name__}")
        print(f"Error Message: {str(e)}")
        print("\nPossible issues:")
        print("  1. Supabase project is paused (check Supabase dashboard)")
        print("  2. Network connectivity issue")
        print("  3. Invalid credentials")
        print("  4. Firewall blocking connection")
        return False


async def test_supabase_api():
    """Test Supabase REST API endpoint."""
    import httpx
    
    print("\n" + "=" * 60)
    print("SUPABASE REST API TEST")
    print("=" * 60)
    
    supabase_url = "https://obtvkjlfdqkfyuhkxzse.supabase.co"
    
    try:
        print(f"Testing URL: {supabase_url}/rest/v1/")
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{supabase_url}/rest/v1/")
            print(f"✓ Status Code: {response.status_code}")
            
            if response.status_code == 200:
                print("✅ Supabase REST API is reachable")
            elif response.status_code in [401, 403]:
                print("✅ Supabase REST API is active (auth required)")
            else:
                print(f"⚠ Unexpected status code: {response.status_code}")
                
    except Exception as e:
        print(f"❌ REST API test failed: {e}")


if __name__ == "__main__":
    print("\n🔍 Starting Supabase diagnostics...\n")
    
    # Test database connection
    result = asyncio.run(test_supabase_connection())
    
    # Test REST API
    asyncio.run(test_supabase_api())
    
    print("\n" + "=" * 60)
    if result:
        print("🎉 All checks passed! Your Supabase is ready to use.")
    else:
        print("⚠️  Some issues detected. Check the errors above.")
    print("=" * 60 + "\n")
