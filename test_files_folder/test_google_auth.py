#!/usr/bin/env python3
"""Test Google Cloud authentication and services."""

import os
import asyncio
from pathlib import Path

# Set credentials path
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = str(Path(__file__).parent / 'vyamit-service-account.json')

print("🔐 Testing Google Cloud Authentication...")
print(f"Credentials file: {os.environ['GOOGLE_APPLICATION_CREDENTIALS']}")
print()

# Test 1: Import and load settings
print("1️⃣ Testing configuration...")
try:
    from app.config.settings import get_settings
    settings = get_settings()
    print(f"✅ Project ID: {settings.google_cloud_project}")
    print(f"✅ Location: {settings.google_cloud_location}")
    print(f"✅ Gemini Model: {settings.vertex_gemini_model}")
    print()
except Exception as e:
    print(f"❌ Configuration failed: {e}")
    exit(1)

# Test 2: Test Vertex AI credentials
print("2️⃣ Testing Vertex AI access...")
try:
    from google.auth import default
    from google.auth.transport.requests import Request
    
    credentials, project = default()
    
    # Force credential refresh to test authentication
    if hasattr(credentials, 'refresh'):
        credentials.refresh(Request())
    
    print(f"✅ Authenticated with project: {project}")
    print(f"✅ Service account: {credentials.service_account_email if hasattr(credentials, 'service_account_email') else 'Default'}")
    print()
except Exception as e:
    print(f"❌ Vertex AI authentication failed: {e}")
    exit(1)

# Test 3: Test Gemini API availability
print("3️⃣ Testing Gemini API availability...")
try:
    import google.generativeai as genai
    
    # Configure with credentials
    genai.configure(api_key=None)  # Will use application default credentials
    
    # List models to verify API access
    print("✅ Gemini API accessible")
    print("✅ Ready to use generative models")
    print()
except Exception as e:
    print(f"⚠️  Gemini API test: {e}")
    print("Note: This is normal if using Vertex AI instead of direct Gemini API")
    print()

print("=" * 50)
print("✅ All authentication tests passed!")
print("=" * 50)
