# Test Files

This folder contains all test and verification scripts for the Vyamit backend.

## 🧪 Test Scripts

### Production Verification
- **test_production_services.py** - Complete production readiness test (Database, Google Cloud, LiveKit, Voice Providers, Embeddings)
- **verify_all_services.py** - Service health checks

### Individual Component Tests
- **test_db_connection.py** - Database connectivity test
- **test_google_auth.py** - Google Cloud authentication
- **test_live_api_calls.py** - Live Google Cloud API calls (TTS, Gemini, Embeddings)
- **test_all_services.py** - Comprehensive service verification
- **test_voice_integration.py** - Voice agent integration tests
- **test_complete_voice_flow.py** - End-to-end voice flow testing
- **test_search_debug.py** - Search functionality debugging
- **test_network.py** - Network connectivity tests

### Database Tools
- **verify_schema.py** - Verify database schema and migrations
- **create_test_user.py** - Create test user in database

## ▶️ How to Run Tests

```bash
# Navigate to backend
cd d:\manthan_hack\backend_app

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run production verification (recommended)
python ..\test_files_folder\test_production_services.py

# Run specific test
python ..\test_files_folder\test_db_connection.py
```

## ✅ Expected Results

All production services should pass:
- ✅ Database (Supabase PostgreSQL + pgvector)
- ✅ Google Cloud Text-to-Speech
- ✅ LiveKit Voice Agent Platform
- ✅ Voice Providers (STT, TTS, LLM)
- ✅ Text Embeddings (Vertex AI)

## 📝 Test User Credentials

For testing the mobile app:
- **Phone**: +919876543210
- **OTP**: 112233 (demo mode)
