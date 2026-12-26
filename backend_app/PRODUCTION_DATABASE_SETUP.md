# 🚀 Production-Grade Database Setup Guide

**Project:** Vyamit Voice Stream  
**Database:** Supabase PostgreSQL with pgvector  
**Last Updated:** 2026-12-13

---

## 📋 Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Supabase Configuration](#supabase-configuration)
3. [Connection Pooling Strategy](#connection-pooling-strategy)
4. [Environment Setup](#environment-setup)
5. [Database Migrations](#database-migrations)
6. [Production Deployment](#production-deployment)
7. [Monitoring & Optimization](#monitoring--optimization)
8. [Troubleshooting](#troubleshooting)

---

## 🏗️ Architecture Overview

### System Design

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Flutter App    │────▶│  FastAPI Backend │────▶│  Supabase       │
│  (Mobile)       │     │  (Uvicorn)       │     │  Supavisor Pool │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                                │                          │
                                │                          ▼
                                │                  ┌─────────────────┐
                                │                  │  PostgreSQL     │
                                │                  │  + pgvector     │
                                │                  └─────────────────┘
                                │
                                ▼
                        ┌──────────────────┐
                        │  LiveKit Agent   │
                        │  (Voice AI)      │
                        └──────────────────┘
```

### Key Components

1. **Application Layer**: FastAPI with async SQLAlchemy
2. **Connection Pool**: Supabase Supavisor (Transaction Mode)
3. **Database**: PostgreSQL 15+ with pgvector extension
4. **Multi-tenancy**: Row-level tenant isolation
5. **Vector Search**: HNSW index for semantic search

---

## 🔧 Supabase Configuration

### New Project Details

```
Project URL:    https://obtvkjlfdqkfyuhkxzse.supabase.co
Project Ref:    obtvkjlfdqkfyuhkxzse
Region:         ap-south-1 (Mumbai)
Database Host:  db.obtvkjlfdqkfyuhkxzse.supabase.co
Pooler Host:    aws-0-ap-south-1.pooler.supabase.com
```

### Connection Types

Supabase provides **two connection modes**:

#### 1. Direct Connection (Port 5432) - Session Mode
- **Use for**: Migrations, admin tasks, pgAdmin
- **Connection String**:
  ```
  postgresql://postgres:[PASSWORD]@db.obtvkjlfdqkfyuhkxzse.supabase.co:5432/postgres?sslmode=require
  ```
- **Pros**: Full PostgreSQL features, prepared statements
- **Cons**: Limited connections (~60 total), slower connection setup
- **When**: Alembic migrations, database backups, one-off admin queries

#### 2. Supavisor Pooler (Port 6543) - Transaction Mode ✅ RECOMMENDED
- **Use for**: Production API, high concurrency workloads
- **Connection String**:
  ```
  postgresql://postgres.[POOL_ID]:[PASSWORD]@aws-0-ap-south-1.pooler.supabase.com:6543/postgres?sslmode=require
  ```
- **Pros**: 10,000+ concurrent clients, instant connection
- **Cons**: No prepared statements (requires `statement_cache_size=0`)
- **When**: FastAPI backend, LiveKit agents, production deployment

### Supabase Dashboard Setup

1. **Enable pgvector Extension**:
   ```sql
   -- Run in SQL Editor
   CREATE EXTENSION IF NOT EXISTS vector;
   ```

2. **Configure Pooler**:
   - Go to: Project Settings → Database → Connection Pooling
   - Mode: **Transaction** (default)
   - Pool Size: Use defaults (auto-scales)

3. **Set Connection Limits** (Optional):
   ```sql
   -- Increase max connections if needed (default: 60 on free tier)
   ALTER SYSTEM SET max_connections = 100;
   -- Requires database restart via dashboard
   ```

---

## 🏊 Connection Pooling Strategy

### Production Pool Configuration

Our setup uses **three-tier pooling**:

```
┌────────────────────────────────────────────────────────────┐
│  Tier 1: Application Connection Pool (SQLAlchemy)          │
│  - pool_size: 10 persistent connections per worker         │
│  - max_overflow: 15 burst connections per worker           │
│  - Total per worker: 25 max connections                    │
├────────────────────────────────────────────────────────────┤
│  Tier 2: Supabase Supavisor Pooler                        │
│  - Mode: Transaction pooling                               │
│  - Scales to 10,000+ clients                               │
│  - Connection multiplexing                                 │
├────────────────────────────────────────────────────────────┤
│  Tier 3: PostgreSQL Backend                                │
│  - max_connections: 60 (free tier) / 100+ (paid)          │
│  - Shared across all application instances                 │
└────────────────────────────────────────────────────────────┘
```

### Scaling Math

**Scenario**: 4 Uvicorn workers on Render.com

```
Per Worker:
  - pool_size: 10 (always open)
  - max_overflow: 15 (under load)
  - Max: 25 connections

Total Backend:
  - 4 workers × 25 max = 100 connections
  - Supavisor multiplexes these to ~20-30 actual PostgreSQL connections
  - Well within 60 connection limit ✅
```

**Scenario**: Horizontal scaling to 3 backend instances

```
Per Instance: 100 connections (4 workers × 25)
Total: 300 connections → Supavisor → ~60-80 PostgreSQL connections

Recommendation for 3+ instances:
  - Upgrade to Supabase Pro ($25/month)
  - Increase max_connections to 200
  - Or reduce pool_size to 5 per worker
```

### Pool Settings Explained

```python
# app/db/session.py

pool_pre_ping=True
  # Health check before reusing connection
  # Prevents "connection already closed" errors
  # Slight overhead (~1ms) but essential for reliability

pool_recycle=300
  # Close and recreate connections after 5 minutes
  # Supabase pooler idle timeout: 10 minutes
  # Prevents stale connections from network issues

pool_size=10
  # Persistent connections kept open
  # Trade-off: more connections = less connection overhead
  # But consumes database connection slots

max_overflow=15
  # Additional connections during traffic spikes
  # Total max = pool_size + max_overflow
  # Released after request completes

pool_timeout=30
  # Wait 30 seconds for connection before failing
  # Prevents infinite waits during outages
  # Users get 503 instead of hanging

statement_cache_size=0
  # REQUIRED for Supabase transaction pooler
  # Transaction mode doesn't support prepared statements
  # Session mode (port 5432) can use caching
```

---

## 🔐 Environment Setup

### Step 1: Get Your Database Password

1. Go to: Supabase Dashboard → Project Settings → Database
2. Click **Reset Database Password** (or use existing)
3. **Copy and save securely** (you won't see it again!)

### Step 2: Update `.env` File

**Location**: `backend_app/.env`

```bash
# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================

# OPTION 1: Supabase Pooler (RECOMMENDED for Production)
# Use this for FastAPI backend, high concurrency
DATABASE_URL=postgresql://postgres.[POOL_ID]:[YOUR_PASSWORD]@aws-0-ap-south-1.pooler.supabase.com:6543/postgres?sslmode=require

# OPTION 2: Direct Connection (Use for Migrations)
# Uncomment this when running: alembic upgrade head
# DATABASE_URL=postgresql://postgres:[YOUR_PASSWORD]@db.obtvkjlfdqkfyuhkxzse.supabase.co:5432/postgres?sslmode=require

# Supabase Project Configuration
SUPABASE_URL=https://obtvkjlfdqkfyuhkxzse.supabase.co
SUPABASE_PUBLISHABLE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im9idHZramxmZHFrZnl1aGt4enNlIiwicm9sZSI6ImFub24iLCJpYXQiOjE3MzQwODA4MDEsImV4cCI6MjA0OTY1NjgwMX0.ICU1mGsUClsv43m5WiQm8w_bHWYiz

# ============================================================================
# SECURITY
# ============================================================================

# Generate with: openssl rand -hex 32
JWT_SECRET_KEY=your-secure-256-bit-secret-key-change-this-in-production

# ============================================================================
# LIVEKIT (Voice Agent)
# ============================================================================

LIVEKIT_URL=wss://ssvyamit-wloxmep2.livekit.cloud
LIVEKIT_API_KEY=APIXwcgyyVYkqCJ
LIVEKIT_API_SECRET=4sSjrp7H4EVPaUmrwiw8xy8VdsxL7HRaRwmbWsdxBvB
LIVEKIT_AGENT_NAME=vyamit-voice

# ============================================================================
# GOOGLE CLOUD (Vertex AI & Speech)
# ============================================================================

GOOGLE_APPLICATION_CREDENTIALS=project-d8fe05cb-90bb-4815-aca-c79b84dcbad5.json
GOOGLE_CLOUD_PROJECT=project-d8fe05cb-90bb-4815-aca
GOOGLE_CLOUD_LOCATION=global
VERTEX_GEMINI_MODEL=gemini-2.5-flash

# TTS Configuration
GOOGLE_TTS_LANGUAGE=hi-IN
GOOGLE_TTS_MODEL=chirp_3
GOOGLE_TTS_VOICE_NAME=hi-IN-Chirp3-HD-Achernar

# ============================================================================
# DEVELOPMENT
# ============================================================================

APP_ENV=development
OTP_DEMO_MODE=true
```

### Step 3: Verify Configuration

```bash
cd backend_app

# Test connection (without starting server)
python -c "from app.config.settings import get_settings; s = get_settings(); print(f'Database URL configured: {s.async_database_url is not None}')"

# Should output: Database URL configured: True
```

---

## 🗄️ Database Migrations

### Initial Setup

```bash
cd backend_app

# Activate virtual environment
.\venv\Scripts\Activate.ps1  # Windows
# source venv/bin/activate    # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### Run Migrations

```bash
# IMPORTANT: Use direct connection (port 5432) for migrations
# Edit .env and uncomment the direct DATABASE_URL

# Check current migration status
alembic current

# Run all migrations
alembic upgrade head

# Verify tables created
python -c "
import asyncio
from app.db.session import get_session_factory
from sqlalchemy import text

async def check():
    factory = get_session_factory()
    async with factory() as session:
        result = await session.execute(text('SELECT tablename FROM pg_tables WHERE schemaname = \'public\' ORDER BY tablename'))
        tables = [row[0] for row in result]
        print(f'Tables created: {len(tables)}')
        for table in tables:
            print(f'  - {table}')

asyncio.run(check())
"
```

### Expected Tables

After migration, you should have:

```
✅ users                    - User accounts
✅ otps                     - OTP codes for authentication
✅ items                    - Inventory items (with vector embeddings)
✅ bills                    - Customer bills
✅ sale_items               - Line items in bills
✅ customers                - Customer records
✅ gst_configurations       - GST settings per shop
✅ gst_invoice_sequences    - Invoice number tracking
✅ gst_invoices             - Tax invoices
✅ doctor_patients          - Patient records
✅ doctor_prescriptions     - Medical prescriptions
✅ voice_sessions           - Voice call sessions
✅ workflow_drafts          - Saved workflows
✅ embedding_jobs           - Background embedding tasks
✅ agent_memory             - AI agent context
✅ audit_events             - Audit trail
✅ idempotency_keys         - Duplicate prevention
✅ alembic_version          - Migration tracking
```

### Post-Migration: Switch Back to Pooler

```bash
# Edit .env
# Comment out direct connection
# Uncomment pooler connection

# Restart backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 🚀 Production Deployment

### Pre-Deployment Checklist

- [ ] Database migrations applied
- [ ] pgvector extension enabled
- [ ] Environment variables set (Render/Fly.io/Railway)
- [ ] JWT_SECRET_KEY generated (256-bit random)
- [ ] OTP_DEMO_MODE=false in production
- [ ] CORS_ORIGINS set to production domains
- [ ] Connection pooler configured
- [ ] Monitoring/logging configured

### Render.com Deployment

**File**: `render.yaml` (create in root)

```yaml
services:
  - type: web
    name: vyamit-backend
    env: python
    region: singapore
    plan: starter  # $7/month, 2 vCPU, 2GB RAM
    buildCommand: |
      cd backend_app
      pip install -r requirements.txt
    startCommand: |
      cd backend_app
      gunicorn app.main:app \
        --workers 4 \
        --worker-class uvicorn.workers.UvicornWorker \
        --bind 0.0.0.0:$PORT \
        --timeout 120 \
        --keep-alive 5 \
        --max-requests 1000 \
        --max-requests-jitter 50
    envVars:
      - key: APP_ENV
        value: production
      - key: DATABASE_URL
        sync: false  # Set manually in Render dashboard
      - key: JWT_SECRET_KEY
        generateValue: true
      - key: OTP_DEMO_MODE
        value: false
      - key: CORS_ORIGINS
        value: https://vyamit.com,https://app.vyamit.com
```

### Environment Variables (Render Dashboard)

```
DATABASE_URL=postgresql://postgres.[POOL_ID]:[PASSWORD]@aws-0-ap-south-1.pooler.supabase.com:6543/postgres?sslmode=require
JWT_SECRET_KEY=[Generate with: openssl rand -hex 32]
LIVEKIT_URL=wss://ssvyamit-wloxmep2.livekit.cloud
LIVEKIT_API_KEY=APIXwcgyyVYkqCJ
LIVEKIT_API_SECRET=[From LiveKit dashboard]
GOOGLE_APPLICATION_CREDENTIALS=[Upload service account JSON]
VERTEX_GEMINI_MODEL=gemini-2.5-flash
```

### Uvicorn vs Gunicorn

**Development**:
```bash
uvicorn app.main:app --reload
```

**Production** (Multi-worker):
```bash
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

**Worker Calculation**:
```
Optimal workers = (2 × CPU cores) + 1
Example: 2 vCPU → 4-5 workers
```

---

## 📊 Monitoring & Optimization

### Connection Pool Metrics

Add to `app/api/v1/health.py`:

```python
from sqlalchemy import inspect

@router.get("/health/database")
async def database_health():
    engine = get_engine()
    if engine is None:
        return {"status": "unavailable"}
    
    pool = engine.pool
    return {
        "status": "healthy",
        "pool": {
            "size": pool.size(),
            "checked_in": pool.checkedin(),
            "checked_out": pool.checkedout(),
            "overflow": pool.overflow(),
            "max": pool.size() + pool.max_overflow,
        }
    }
```

### Query Performance

**Add logging** to slow queries:

```python
# app/config/settings.py
class Settings(BaseSettings):
    database_query_log_threshold_ms: int = 1000  # Log queries > 1s
```

```python
# app/db/session.py
import time
from sqlalchemy import event

@event.listens_for(AsyncEngine, "before_cursor_execute")
def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    context._query_start_time = time.time()

@event.listens_for(AsyncEngine, "after_cursor_execute")
def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    duration = (time.time() - context._query_start_time) * 1000
    if duration > 1000:
        logger.warning(f"Slow query ({duration:.0f}ms): {statement[:200]}")
```

### Supabase Dashboard Metrics

Monitor in dashboard:
- **Database → Performance**: Query performance, connections
- **Logs → Postgres Logs**: Connection errors, slow queries
- **API → Usage**: API request volume

### Optimization Checklist

- [ ] Add indexes on foreign keys
- [ ] Add indexes on `tenant_id` columns
- [ ] Enable HNSW index for vector search
- [ ] Analyze query plans with `EXPLAIN ANALYZE`
- [ ] Use `SELECT` specific columns (not `SELECT *`)
- [ ] Batch inserts/updates when possible
- [ ] Use `bulk_insert_mappings` for large batches
- [ ] Enable read replicas for heavy read workloads (Supabase Pro)

---

## 🔍 Troubleshooting

### "tenant/user not found"

**Symptom**: `InternalServerError: tenant/user postgres.xxx not found`

**Causes**:
1. Database password incorrect
2. Project deleted/paused
3. Using old project credentials

**Fix**:
```bash
# Verify credentials in Supabase dashboard
# Copy fresh connection string
# Update .env with new DATABASE_URL
```

### "too many connections"

**Symptom**: `FATAL: remaining connection slots are reserved`

**Causes**:
1. Too many workers/instances
2. Connection leaks (not closing sessions)
3. Exceeding Supabase connection limit

**Fix**:
```python
# Reduce pool size per worker
pool_size=5  # down from 10
max_overflow=10  # down from 15

# Or upgrade Supabase plan
# Or add connection cleanup middleware
```

### "prepared statement already exists"

**Symptom**: `DuplicatePreparedStatementError`

**Cause**: Using transaction pooler with statement caching

**Fix**:
```python
# Ensure this is set:
connect_args={"statement_cache_size": 0}
```

### Slow query performance

**Symptom**: API responses > 1 second

**Debug**:
```sql
-- Enable pg_stat_statements
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

-- Find slow queries
SELECT 
  mean_exec_time,
  calls,
  query
FROM pg_stat_statements
ORDER BY mean_exec_time DESC
LIMIT 10;
```

**Fix**:
1. Add indexes
2. Optimize query (use EXPLAIN ANALYZE)
3. Add connection pooling
4. Consider read replicas

### Connection timeouts

**Symptom**: `asyncio.TimeoutError` or `pool timeout`

**Causes**:
1. Network latency
2. Database under load
3. Pool exhausted

**Fix**:
```python
# Increase timeouts
pool_timeout=60  # up from 30
command_timeout=120  # up from 60

# Or add retry logic with exponential backoff
```

---

## 📚 Additional Resources

### Supabase Documentation
- [Connection Pooling Guide](https://supabase.com/docs/guides/database/connecting-to-postgres#connection-pooler)
- [Performance Tuning](https://supabase.com/docs/guides/database/postgres-performance)
- [Pgvector Guide](https://supabase.com/docs/guides/ai/vector-columns)

### SQLAlchemy Documentation
- [Async Engine](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [Connection Pooling](https://docs.sqlalchemy.org/en/20/core/pooling.html)

### Best Practices
- [12-Factor App](https://12factor.net/) - Configuration management
- [PostgreSQL Performance](https://wiki.postgresql.org/wiki/Performance_Optimization)

---

## 🎯 Quick Reference Commands

```bash
# Start backend (development)
cd backend_app
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Run migrations
alembic upgrade head

# Test database connection
pytest tests/test_supabase_integration.py -v

# Check pool status
curl http://localhost:8000/health/database

# Monitor logs
tail -f logs/app.log
```

---

**Last Updated**: 2026-12-13  
**Version**: 1.0.0  
**Maintainer**: Vyamit Dev Team
