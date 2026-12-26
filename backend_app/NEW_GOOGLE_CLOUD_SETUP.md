# 🚀 New Google Cloud Account Setup - Complete Guide

**For**: Vyamit Voice Stream Project  
**Credits**: $300 (₹24,000+) Free for 90 days  
**Date**: December 13, 2026

---

## 📋 Prerequisites

- ✅ Google account (sathswanensh12@gmail.com or new one)
- ✅ Payment method (card/UPI) for verification
- ✅ $300 free credits activated

---

## 🎯 Setup Checklist

### Phase 1: Google Cloud Console Setup

- [ ] Create new project: `vyamit-production`
- [ ] Enable billing (link $300 credits)
- [ ] Enable required APIs
- [ ] Create service account
- [ ] Download service account JSON key
- [ ] Get free Gemini API key (optional backup)

### Phase 2: Backend Configuration

- [ ] Copy service account JSON to `backend_app/`
- [ ] Update `.env` with new credentials
- [ ] Update project ID and region
- [ ] Test connection
- [ ] Verify APIs work

### Phase 3: Verification

- [ ] Backend starts without errors
- [ ] AI features respond
- [ ] Voice agent connects
- [ ] Database works

---

## 🛠️ Detailed Steps

### **Step 1: Create Google Cloud Project**

1. **Go to Google Cloud Console**:
   ```
   https://console.cloud.google.com/
   ```

2. **Click "Select a project" → "NEW PROJECT"**

3. **Enter project details**:
   ```
   Project name: vyamit-production
   Organization: No organization
   Location: No organization
   ```

4. **Click "CREATE"**

5. **Wait for project creation** (30 seconds)

6. **Copy your project ID**:
   ```
   Example: vyamit-production-123456
   Save this - you'll need it!
   ```

---

### **Step 2: Enable Billing**

1. **Go to Billing**:
   ```
   https://console.cloud.google.com/billing
   ```

2. **Click "LINK A BILLING ACCOUNT"**

3. **Select your billing account** (the one with $300 credits)

4. **Verify**:
   ```
   ✅ Free trial: $300.00 remaining
   ✅ Days left: 90
   ```

---

### **Step 3: Enable APIs**

**Method 1: Quick Enable (Recommended)**

Run these commands in your terminal:

```powershell
# Set your project ID
$PROJECT_ID = "vyamit-production"

# Enable all required APIs at once
gcloud services enable aiplatform.googleapis.com `
  texttospeech.googleapis.com `
  speech.googleapis.com `
  generativelanguage.googleapis.com `
  --project=$PROJECT_ID
```

**Method 2: Manual Enable (If gcloud not installed)**

Visit each link (replace `YOUR_PROJECT_ID`):

1. **Vertex AI API**:
   ```
   https://console.cloud.google.com/apis/library/aiplatform.googleapis.com?project=YOUR_PROJECT_ID
   ```
   Click **"ENABLE"**

2. **Text-to-Speech API**:
   ```
   https://console.cloud.google.com/apis/library/texttospeech.googleapis.com?project=YOUR_PROJECT_ID
   ```
   Click **"ENABLE"**

3. **Speech-to-Text API**:
   ```
   https://console.cloud.google.com/apis/library/speech.googleapis.com?project=YOUR_PROJECT_ID
   ```
   Click **"ENABLE"**

4. **Generative Language API** (Gemini):
   ```
   https://console.cloud.google.com/apis/library/generativelanguage.googleapis.com?project=YOUR_PROJECT_ID
   ```
   Click **"ENABLE"**

**Verify APIs are enabled**:
```
https://console.cloud.google.com/apis/dashboard?project=YOUR_PROJECT_ID
```

---

### **Step 4: Create Service Account**

1. **Go to IAM & Service Accounts**:
   ```
   https://console.cloud.google.com/iam-admin/serviceaccounts
   ```

2. **Click "+ CREATE SERVICE ACCOUNT"**

3. **Service account details**:
   ```
   Service account name: vyamit-ai-service
   Service account ID: vyamit-ai-service (auto-generated)
   Description: Service account for Vyamit AI and voice features
   ```

4. **Click "CREATE AND CONTINUE"**

5. **Grant roles** (Step 2 - Important!):
   
   Click "Select a role" and add these **THREE roles**:
   
   ```
   1. Vertex AI User
      - Search: "Vertex AI User"
      - Select: roles/aiplatform.user
   
   2. Cloud Speech Administrator  
      - Search: "Cloud Speech Administrator"
      - Select: roles/speech.admin
   
   3. Service Account Token Creator
      - Search: "Service Account Token Creator"
      - Select: roles/iam.serviceAccountTokenCreator
   ```

6. **Click "CONTINUE"** then **"DONE"**

7. **Create and download JSON key**:
   
   - Find your service account in the list
   - Click on **"vyamit-ai-service@..."**
   - Go to **"KEYS"** tab
   - Click **"ADD KEY"** → **"Create new key"**
   - Choose **"JSON"**
   - Click **"CREATE"**
   - **JSON file will download automatically**
   - Save it securely

---

### **Step 5: Move Service Account Key to Project**

1. **Rename the downloaded file**:
   ```powershell
   # It downloads as something like:
   # vyamit-production-123456-a1b2c3d4e5f6.json
   
   # Rename to:
   vyamit-service-account.json
   ```

2. **Move to backend directory**:
   ```powershell
   # Copy to your project
   Move-Item -Path "C:\Users\LOQ\Downloads\vyamit-production-*.json" -Destination "d:\manthan_hack\backend_app\vyamit-service-account.json"
   ```

3. **Verify file exists**:
   ```powershell
   Test-Path "d:\manthan_hack\backend_app\vyamit-service-account.json"
   # Should return: True
   ```

---

### **Step 6: Get Free Gemini API Key (Backup)**

This is **optional** but recommended as a backup:

1. **Go to Google AI Studio**:
   ```
   https://aistudio.google.com/app/apikey
   ```

2. **Click "Create API key"**

3. **Select**: "Create API key in existing project"
   - Choose: `vyamit-production`

4. **Copy the API key**:
   ```
   It looks like: AIzaSyC...
   ```

5. **Save it** (you'll add to `.env` later)

---

### **Step 7: Update Backend `.env` File**

Open `d:\manthan_hack\backend_app\.env` and update:

```bash
# ============================================================================
# GOOGLE CLOUD CONFIGURATION (NEW ACCOUNT)
# ============================================================================

# Service Account JSON file (downloaded in Step 4)
GOOGLE_APPLICATION_CREDENTIALS=vyamit-service-account.json

# Your new project ID (from Step 1)
GOOGLE_CLOUD_PROJECT=vyamit-production

# Region (us-central1 has best Gemini availability)
GOOGLE_CLOUD_LOCATION=us-central1

# Optional: Free Gemini API Key (from Step 6)
# Uncomment if you want to use this instead of service account
# GOOGLE_API_KEY=AIzaSyC...your-key-here

# Vertex AI Models
VERTEX_GEMINI_MODEL=gemini-2.0-flash-exp
VERTEX_EMBEDDING_MODEL=text-embedding-004
VERTEX_EMBEDDING_DIMENSION=768

# Google Cloud Speech (for voice agent)
GOOGLE_TTS_LANGUAGE=hi-IN
GOOGLE_TTS_MODEL=chirp_3
GOOGLE_TTS_VOICE_NAME=hi-IN-Chirp3-HD-Achernar
```

**Important**:
- Replace `vyamit-production` with YOUR actual project ID
- Keep the filename `vyamit-service-account.json` as is
- Use `chirp_3` with a Chirp 3 HD voice for the LiveKit agent: Gemini TTS
  models do not support its streaming synthesis path.

---

### **Step 8: Test the Configuration**

1. **Test service account authentication**:
   ```powershell
   cd d:\manthan_hack\backend_app
   .\venv\Scripts\Activate.ps1
   
   python -c "from app.config.settings import get_settings; s = get_settings(); s.require_agent_providers(); print('✅ Configuration valid!')"
   ```

2. **Expected output**:
   ```
   ✅ Configuration valid!
   ```

3. **If you get errors**:
   - Check file path: `vyamit-service-account.json` exists
   - Verify project ID in `.env` matches Google Cloud
   - Ensure APIs are enabled

---

### **Step 9: Start Backend and Verify**

1. **Start the backend**:
   ```powershell
   cd d:\manthan_hack\backend_app
   .\venv\Scripts\Activate.ps1
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

2. **Check for success messages**:
   ```
   INFO:     Application startup complete.
   INFO:     Uvicorn running on http://0.0.0.0:8000
   ```

3. **Test AI endpoint**:
   ```powershell
   # In a new terminal
   curl http://localhost:8000/health/live
   curl http://localhost:8000/health/database
   ```

4. **Expected**: Both return `200 OK`

---

### **Step 10: Test AI Features**

1. **Test Gemini API** (if using free API key):
   ```powershell
   python -c "
   import os
   os.environ['GOOGLE_API_KEY'] = 'your-api-key'
   import google.generativeai as genai
   genai.configure(api_key=os.environ['GOOGLE_API_KEY'])
   model = genai.GenerativeModel('gemini-2.0-flash-exp')
   response = model.generate_content('Hello')
   print(response.text)
   "
   ```

2. **Test Vertex AI** (if using service account):
   ```powershell
   python test_vertex.py
   ```

3. **Create `test_vertex.py`**:
   ```python
   import asyncio
   from app.integrations.vertex_gemini import generate_response
   
   async def test():
       response = await generate_response("Hello, test!")
       print(f"✅ Vertex AI Response: {response}")
   
   asyncio.run(test())
   ```

---

## 📊 Configuration Summary

### **What You'll Have**:

| Item | Old Account | New Account |
|------|------------|-------------|
| **Project** | `project-d8fe05cb...` | `vyamit-production` |
| **Billing** | Disabled | ✅ $300 credits |
| **APIs** | Blocked | ✅ Enabled |
| **Service Account** | Old/blocked | ✅ New with roles |
| **Status** | ❌ Not working | ✅ Fully working |

---

## 🎯 Final Verification Checklist

Before considering setup complete:

- [ ] Google Cloud project created
- [ ] Billing enabled ($300 credits visible)
- [ ] 4 APIs enabled (Vertex AI, TTS, STT, Generative Language)
- [ ] Service account created with 3 roles
- [ ] JSON key downloaded and placed in `backend_app/`
- [ ] `.env` updated with new project ID
- [ ] Backend starts without errors
- [ ] No "403 PERMISSION_DENIED" errors in logs
- [ ] Health endpoints return 200 OK
- [ ] AI test completes successfully

---

## 🆘 Troubleshooting

### **Error: "BILLING_DISABLED"**

**Cause**: Billing not properly linked

**Fix**:
```
1. Go to: https://console.cloud.google.com/billing
2. Ensure billing account is linked to vyamit-production
3. Verify $300 credits are active
4. Restart backend
```

### **Error: "API not enabled"**

**Cause**: Required API not activated

**Fix**:
```
1. Go to: https://console.cloud.google.com/apis/dashboard
2. Click "ENABLE APIS AND SERVICES"
3. Search for the missing API
4. Click "ENABLE"
5. Wait 1-2 minutes
6. Restart backend
```

### **Error: "Could not load credentials"**

**Cause**: Service account JSON file not found

**Fix**:
```powershell
# Verify file exists
Test-Path "d:\manthan_hack\backend_app\vyamit-service-account.json"

# Check .env has correct filename
Get-Content "d:\manthan_hack\backend_app\.env" | Select-String "GOOGLE_APPLICATION_CREDENTIALS"
```

### **Error: "Permission denied"**

**Cause**: Service account missing required roles

**Fix**:
```
1. Go to: https://console.cloud.google.com/iam-admin/serviceaccounts
2. Click on vyamit-ai-service
3. Go to "PERMISSIONS" tab
4. Verify roles:
   - Vertex AI User
   - Cloud Speech Administrator
   - Service Account Token Creator
5. If missing, go to IAM and add roles
```

---

## 💰 Cost Management

### **Monitor Your $300 Credits**

1. **View usage**:
   ```
   https://console.cloud.google.com/billing
   ```

2. **Set up budget alerts**:
   ```
   https://console.cloud.google.com/billing/budgets
   
   Recommended thresholds:
   - 25% ($75) → Email alert
   - 50% ($150) → Email alert
   - 75% ($225) → Email alert  
   - 90% ($270) → Email + SMS alert
   ```

3. **Estimated costs for Vyamit**:
   ```
   Vertex AI Gemini: $0.000125 per 1K characters
   Embeddings: $0.025 per 1M tokens
   TTS: $4 per 1M characters
   STT: $0.006 per 15 seconds
   
   For hackathon/demo: $5-20
   For production (1000 users/month): $100-200
   ```

**Your $300 is MORE than enough for development + 2-3 months of production!**

---

## 🎊 Success!

If all steps completed:

✅ **You have a fully working Google Cloud setup**  
✅ **$300 in credits ready to use**  
✅ **All AI features enabled**  
✅ **Service account configured**  
✅ **Backend connected and working**

**You're ready to build! 🚀**

---

## 📞 Support

If you encounter issues:

1. **Check logs**:
   ```powershell
   # Backend logs will show specific errors
   uvicorn app.main:app --reload
   ```

2. **Google Cloud Support**:
   ```
   https://console.cloud.google.com/support
   ```

3. **Gemini API Forum**:
   ```
   https://discuss.ai.google.dev/
   ```

---

**Last Updated**: December 13, 2026  
**Setup Time**: ~20 minutes  
**Credits Available**: $300 (₹24,000+)  
**Status**: ✅ Ready for production
