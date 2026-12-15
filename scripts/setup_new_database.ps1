# Vyamit Backend - New Supabase Database Setup Script
# This script helps you set up the new Supabase database with all tables and extensions

Write-Host "🚀 Vyamit Backend - New Database Setup" -ForegroundColor Cyan
Write-Host "=======================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (-not (Test-Path ".\venv")) {
    Write-Host "❌ Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run: python -m venv venv" -ForegroundColor Yellow
    exit 1
}

# Activate virtual environment
Write-Host "🔄 Activating virtual environment..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1

# Check if .env exists
if (-not (Test-Path ".\.env")) {
    Write-Host "❌ .env file not found!" -ForegroundColor Red
    Write-Host "Please copy .env.example to .env and configure your database credentials" -ForegroundColor Yellow
    exit 1
}

# Step 1: Verify dependencies
Write-Host ""
Write-Host "📦 Step 1: Checking dependencies..." -ForegroundColor Green
pip install -q -r requirements.txt

# Step 2: Test database connection
Write-Host ""
Write-Host "🔌 Step 2: Testing database connection..." -ForegroundColor Green

$testConnection = @"
import asyncio
from app.db.session import database_is_ready

async def test():
    is_ready = await database_is_ready()
    return is_ready

result = asyncio.run(test())
print('CONNECTION_OK' if result else 'CONNECTION_FAILED')
"@

$connectionResult = python -c $testConnection

if ($connectionResult -eq "CONNECTION_OK") {
    Write-Host "✅ Database connection successful!" -ForegroundColor Green
} else {
    Write-Host "❌ Database connection failed!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please check:" -ForegroundColor Yellow
    Write-Host "  1. DATABASE_URL in .env is correct" -ForegroundColor Yellow
    Write-Host "  2. Database password is correct" -ForegroundColor Yellow
    Write-Host "  3. Using DIRECT connection (port 5432) for migrations" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Example:" -ForegroundColor Cyan
    Write-Host "DATABASE_URL=postgresql://postgres:[PASSWORD]@db.obtvkjlfdqkfyuhkxzse.supabase.co:5432/postgres?sslmode=require" -ForegroundColor Cyan
    exit 1
}

# Step 3: Check Alembic status
Write-Host ""
Write-Host "🗄️ Step 3: Checking migration status..." -ForegroundColor Green
alembic current

# Step 4: Enable pgvector extension
Write-Host ""
Write-Host "🔧 Step 4: Enabling pgvector extension..." -ForegroundColor Green

$enableVector = @"
import asyncio
from app.db.session import get_session_factory
from sqlalchemy import text

async def enable_vector():
    factory = get_session_factory()
    async with factory() as session:
        try:
            await session.execute(text('CREATE EXTENSION IF NOT EXISTS vector'))
            await session.commit()
            print('✅ pgvector extension enabled')
        except Exception as e:
            print(f'❌ Failed to enable pgvector: {e}')

asyncio.run(enable_vector())
"@

python -c $enableVector

# Step 5: Run migrations
Write-Host ""
Write-Host "⬆️ Step 5: Running database migrations..." -ForegroundColor Green
Write-Host "This will create all tables, indexes, and constraints..." -ForegroundColor Yellow
Write-Host ""

$continue = Read-Host "Continue with migrations? (Y/N)"
if ($continue -ne "Y" -and $continue -ne "y") {
    Write-Host "❌ Migration cancelled by user" -ForegroundColor Red
    exit 0
}

alembic upgrade head

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ Migrations completed successfully!" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "❌ Migrations failed!" -ForegroundColor Red
    exit 1
}

# Step 6: Verify tables created
Write-Host ""
Write-Host "🔍 Step 6: Verifying database schema..." -ForegroundColor Green

$verifyTables = @"
import asyncio
from app.db.session import get_session_factory
from sqlalchemy import text

async def verify():
    factory = get_session_factory()
    async with factory() as session:
        # Check tables
        result = await session.execute(text('''
            SELECT tablename FROM pg_tables 
            WHERE schemaname = 'public' 
            ORDER BY tablename
        '''))
        tables = [row[0] for row in result]
        
        print(f'\n📊 Total tables created: {len(tables)}')
        print('\nTables:')
        for table in tables:
            print(f'  ✅ {table}')
        
        # Check pgvector
        vector_check = await session.execute(text('''
            SELECT EXISTS (
                SELECT 1 FROM pg_extension WHERE extname = 'vector'
            )
        '''))
        has_vector = vector_check.scalar()
        
        print(f'\n🔧 pgvector extension: {'✅ Enabled' if has_vector else '❌ Not enabled'}')
        
        # Check HNSW index
        index_check = await session.execute(text('''
            SELECT EXISTS (
                SELECT 1 FROM pg_indexes 
                WHERE schemaname = 'public' 
                AND indexname = 'ix_items_embedding_hnsw'
            )
        '''))
        has_index = index_check.scalar()
        
        print(f'🔍 HNSW vector index: {'✅ Created' if has_index else '❌ Not found'}')

asyncio.run(verify())
"@

python -c $verifyTables

# Step 7: Run tests
Write-Host ""
Write-Host "🧪 Step 7: Running integration tests..." -ForegroundColor Green
Write-Host ""

$env:RUN_SUPABASE_INTEGRATION = "true"
pytest tests/test_supabase_integration.py -v

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ All tests passed!" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "⚠️ Some tests failed, but database is set up" -ForegroundColor Yellow
}

# Step 8: Final instructions
Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "🎉 Database Setup Complete!" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Update .env to use POOLER connection for production:" -ForegroundColor White
Write-Host "   DATABASE_URL=postgresql://postgres.[POOL_ID]:[PASSWORD]@aws-0-ap-south-1.pooler.supabase.com:6543/postgres?sslmode=require" -ForegroundColor Cyan
Write-Host ""
Write-Host "2. Start the backend server:" -ForegroundColor White
Write-Host "   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload" -ForegroundColor Cyan
Write-Host ""
Write-Host "3. Test the API:" -ForegroundColor White
Write-Host "   curl http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "4. Connect Flutter app to backend at:" -ForegroundColor White
Write-Host "   http://192.168.79.207:8000" -ForegroundColor Cyan
Write-Host ""
Write-Host "📚 See PRODUCTION_DATABASE_SETUP.md for detailed documentation" -ForegroundColor Yellow
Write-Host ""
