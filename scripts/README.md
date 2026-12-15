# Starter Scripts

This folder contains PowerShell scripts to quickly start different components of the Vyamit system.

## 🚀 Available Scripts

### Backend Scripts
- **start_backend.ps1** - Start the FastAPI backend server
- **start_embedding_worker.ps1** - Start the background embedding worker
- **setup_new_database.ps1** - Set up a new Supabase database
- **setup_new_google_cloud.ps1** - Configure Google Cloud credentials

### Frontend Scripts
- **start_frontend.ps1** - Start the Flutter mobile app development server

## ▶️ How to Use

### Start Backend
```powershell
cd d:\manthan_hack\scripts
.\start_backend.ps1
```

The backend will start at: http://192.168.79.207:8000

### Start Frontend
```powershell
cd d:\manthan_hack\scripts
.\start_frontend.ps1
```

### Start Embedding Worker
```powershell
cd d:\manthan_hack\scripts
.\start_embedding_worker.ps1
```

## 📋 Manual Start Commands

If you prefer manual control:

### Backend
```powershell
cd d:\manthan_hack\backend_app
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Voice Agent
```powershell
cd d:\manthan_hack\backend_app
.\venv\Scripts\Activate.ps1
python -m app.agent.runner dev
```

### Flutter App
```powershell
cd d:\manthan_hack\frontend_mobileapp
flutter run
```

## 🔗 Important URLs

- **Backend API**: http://192.168.79.207:8000
- **API Docs**: http://192.168.79.207:8000/docs
- **LiveKit**: wss://vyamit-ai-ms31j4dy.livekit.cloud

## 🔐 Credentials

All credentials are stored in:
- Backend: `d:\manthan_hack\backend_app\.env`
- Frontend: `d:\manthan_hack\frontend_mobileapp\lib\core\config.dart`

Never commit `.env` files to Git!
