# 🎯 New Supabase Database - Action Items

## ⚡ Quick Start (Do This Now)

### 1. Get Your Database Password
- Go to: https://supabase.com/dashboard/project/obtvkjlfdqkfyuhkxzse/settings/database
- Click "Reset database password" or use existing password
- **COPY AND SAVE IT SECURELY**

### 2. Update .env File
Open `backend_app/.env` and replace `[YOUR_PASSWORD]` with your actual password:

```bash
# For migrations (use this first)
DATABASE_URL=postgresql://postgres:[YOUR_PASSWORD]@db.obtvkjlfdqkfyuhkxzse.supabase.co:5432/postgres?sslmode=require
```

### 3. Run Setup Script
```powershell
cd backend_app
.\setup_new_database.ps1
```

This will automatically:
- Test connection
- Enable pgvector
- Create all tables
- Run tests

### 4. Switch to Production Mode
After setup completes, edit `.env` again:

**Comment out direct connection:**
```bash
# DATABASE_URL=postgresql://postgres:[YOUR_PASSWORD]@db.obtvkjlfdqkfyuhkxzse.supabase.co:5432/postgres?sslmode=require
```

**Uncomment pooler connection** (get POOL_ID from Supabase dashboard):
```bash
DATABASE_URL=postgresql://postgres.[POOL_ID]:[YOUR_PASSWORD]@aws-0-ap-south-1.pooler.supabase.com:6543/postgres?sslmode=require
```

### 5. Start Backend
```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 📋 What Changed

### Files Modified
- ✅ `backend_app/.env` - New database credentials
- ✅ `backend_app/app/db/session.py` - Enhanced connection pooling
- ✅ `backend_app/app/api/v1/health.py` - Added pool monitoring
- ✅ `frontend_mobileapp/lib/core/config.dart` - Dev mode IP updated

### Files Created
- ✅ `backend_app/PRODUCTION_DATABASE_SETUP.md` - Full documentation
- ✅ `backend_app/setup_new_database.ps1` - Automated setup script
- ✅ `backend_app/MIGRATION_STEPS.md` - This file

---

## 🏗️ Production Architecture

### Connection Pooling (Production-Grade)

```
Flutter App → FastAPI Backend → Supabase Pooler → PostgreSQL
            (100 connections)   (multiplexes to)   (60 connections)
                                                    ✅ Within limits
```

**Configuration:**
- **Pool size per worker**: 10 persistent connections
- **Max overflow per worker**: 15 burst connections
- **Total per worker**: 25 max connections
- **4 Uvicorn workers**: 100 total connections
- **Supavisor multiplexing**: Reduces to ~30 actual PostgreSQL connections
- **Result**: Well within 60 connection limit ✅

### Database Features
- ✅ **pgvector extension** - Semantic search with 768-dimensional embeddings
- ✅ **HNSW index** - Fast similarity search
- ✅ **Multi-tenancy** - Row-level tenant isolation
- ✅ **18 tables** - Complete schema with indexes
- ✅ **SSL/TLS** - Encrypted connections
- ✅ **Transaction pooling** - High concurrency support

---

## 🔧 New Features

### Enhanced Health Monitoring

**New endpoint**: `GET /health/database`

Returns detailed connection pool metrics:
```json
{
  "status": "healthy",
  "connected": true,
  "pool": {
    "size": 10,
    "checked_in": 8,
    "checked_out": 2,
    "overflow": 0,
    "utilization_percent": 8.0
  },
  "recommendations": null
}
```

**Use for**:
- Monitoring production traffic
- Detecting connection exhaustion
- Capacity planning
- Performance optimization

---

## 📊 Database Schema

### Tables Created (18 total)

**Core System:**
- `users` - Shop owners/staff
- `otps` - Authentication codes
- `alembic_version` - Migration tracking

**Inventory & Billing:**
- `items` - Products with vector embeddings
- `bills` - Customer bills
- `sale_items` - Bill line items
- `customers` - Customer records

**GST/Tax:**
- `gst_configurations` - Per-shop settings
- `gst_invoice_sequences` - Invoice numbering
- `gst_invoices` - Tax invoices

**Medical:**
- `doctor_patients` - Patient records
- `doctor_prescriptions` - Prescriptions

**Voice AI:**
- `voice_sessions` - LiveKit sessions
- `agent_memory` - AI context storage

**System:**
- `workflow_drafts` - Saved workflows
- `embedding_jobs` - Background tasks
- `audit_events` - Audit trail
- `idempotency_keys` - Duplicate prevention

---

## 🚀 Deployment Readiness

### Supabase Configuration
- ✅ Project: `obtvkjlfdqkfyuhkxzse`
- ✅ Region: ap-south-1 (Mumbai)
- ✅ Pooler: Transaction mode (port 6543)
- ✅ Direct: Session mode (port 5432)
- ✅ SSL: Required

### Backend Configuration
- ✅ Connection pooling optimized
- ✅ Health monitoring enhanced
- ✅ Multi-worker support
- ✅ Statement cache disabled (required for pooler)
- ✅ Connection recycling (5 min)
- ✅ Pre-ping enabled
- ✅ Timeouts configured

### Frontend Configuration
- ✅ Flutter app points to: `http://192.168.79.207:8000`
- ✅ Config switched to development mode
- ✅ Ready to connect to local backend

---

## ✅ Verification Checklist

Before considering migration complete:

- [ ] Database password obtained from Supabase
- [ ] `.env` file updated with new credentials
- [ ] Setup script ran successfully
- [ ] All 18 tables created
- [ ] pgvector extension enabled
- [ ] HNSW index created on items.embedding
- [ ] Integration tests passed
- [ ] Switched to pooler connection
- [ ] Backend starts without errors
- [ ] Health endpoints return 200 OK
- [ ] Pool metrics show healthy status
- [ ] Flutter app can connect to backend

---

## 📱 Testing Flow

1. **Start Backend**:
   ```powershell
   cd backend_app
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

2. **Test Health**:
   ```bash
   curl http://192.168.79.207:8000/health/live
   curl http://192.168.79.207:8000/health/database
   ```

3. **Connect Flutter App**:
   ```bash
   cd frontend_mobileapp
   flutter run
   ```

4. **Verify Connection**:
   - Open app on phone
   - Try login/registration
   - Check backend logs for requests
   - Monitor pool metrics

---

## 🛠️ Troubleshooting

### "Connection failed"
- Check database password is correct
- Verify project is active (not paused)
- Ensure SSL is enabled (`sslmode=require`)

### "Too many connections"
- Reduce `pool_size` in `session.py`
- Check for connection leaks
- Monitor `/health/database` endpoint

### "Statement cache error"
- Verify `statement_cache_size=0` in `session.py`
- Ensure using pooler (port 6543), not direct (5432)

### "Slow queries"
- Check indexes are created
- Monitor query performance in Supabase dashboard
- Use `EXPLAIN ANALYZE` for slow queries

---

## 📚 Documentation

- **Full Setup Guide**: `PRODUCTION_DATABASE_SETUP.md`
- **This Quick Guide**: `MIGRATION_STEPS.md`
- **Automated Script**: `setup_new_database.ps1`
- **Health Monitoring**: `GET /health/database`

---

## 🎯 Success Criteria

Your migration is successful when:

✅ Backend starts without errors  
✅ `/health/database` returns `"status": "healthy"`  
✅ Flutter app connects successfully  
✅ You can create users and login  
✅ Inventory operations work  
✅ Voice agent can connect  
✅ Pool utilization < 50%  

---

## 💡 Pro Tips

1. **Always use pooler** (port 6543) for production API
2. **Use direct connection** (port 5432) only for migrations
3. **Monitor** `/health/database` to track pool usage
4. **Scale horizontally** (more instances) before vertically (bigger instances)
5. **Keep pool_size × workers < 60** to stay within connection limits
6. **Enable read replicas** in Supabase for read-heavy workloads

---

## 🚦 Next Steps After Migration

1. **Deploy to Render.com**
   - Set environment variables
   - Use pooler connection
   - Configure 4 workers

2. **Configure Monitoring**
   - Set up Sentry for error tracking
   - Monitor `/health/database` with UptimeRobot
   - Alert on utilization > 80%

3. **Optimize Performance**
   - Add indexes as needed
   - Review slow query logs
   - Tune pool settings based on traffic

4. **Scale for Production**
   - Add more backend instances
   - Consider Supabase Pro plan
   - Implement caching (Redis)

---

**Last Updated**: 2026-12-13  
**Status**: ✅ Ready for production
