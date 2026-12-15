"""
Test Gemini 3.x models on global endpoint
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend_app"))

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(Path(__file__).parent.parent / "backend_app" / "vyamit-service-account.json")

from google.genai import Client
from google.genai.types import GenerateContentConfig

print("🧪 Testing Gemini 3.x on Global Endpoint\n")
print("=" * 80)

# Test configuration
PROJECT_ID = "vyamit-ai-project"
MODELS_TO_TEST = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.8-flash",
]

try:
    # Create client with global location
    client = Client(
        vertexai=True,
        project=PROJECT_ID,
        location="global",  # Key change: using global endpoint
    )
    
    print(f"✅ Client created successfully")
    print(f"📍 Project: {PROJECT_ID}")
    print(f"🌍 Location: global (Gemini 3.x endpoint)\n")
    
    # Test each model
    for model_name in MODELS_TO_TEST:
        print(f"Testing model: {model_name}")
        print("-" * 80)
        
        try:
            response = client.models.generate_content(
                model=model_name,
                contents="Say hello in one word",
                config=GenerateContentConfig(
                    temperature=0.1,
                    max_output_tokens=10,
                ),
            )
            
            if response and response.text:
                print(f"✅ SUCCESS: {model_name}")
                print(f"   Response: {response.text.strip()}")
                print()
                break  # Found working model, stop testing
            else:
                print(f"⚠️  Empty response from {model_name}")
                print()
                
        except Exception as e:
            error_str = str(e)
            if "404" in error_str:
                print(f"❌ Model not found: {model_name}")
            elif "403" in error_str:
                print(f"❌ Permission denied: {model_name}")
            else:
                print(f"❌ Error: {error_str[:100]}")
            print()
            continue
    
    print("=" * 80)
    print("✅ Test complete! If you see SUCCESS above, Gemini is working.")
    
except Exception as e:
    print(f"❌ Client creation failed: {e}")
    print("\n💡 Make sure:")
    print("  1. Google Cloud Agent Platform API is enabled")
    print("  2. Service account has 'Agent Platform Administrator' role")
    print("  3. vyamit-service-account.json file exists")
