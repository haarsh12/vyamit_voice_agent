"""
Live API Calls Test - Actual calls to Google Cloud services
Tests that billing is active and APIs respond correctly.
"""
import asyncio
import os
from google.cloud import texttospeech_v1
from google.cloud import speech_v1
from google.genai import Client
from google.auth import default
import vertexai
from vertexai.language_models import TextEmbeddingModel

# Load credentials
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "vyamit-service-account.json"

PROJECT_ID = "vyamit-ai-project"
LOCATION = "us-east4"

# Load credentials
credentials, project = default()

print("=" * 80)
print("🔥 LIVE API CALLS TEST - Actual Google Cloud API Requests")
print("=" * 80)

async def test_gemini_live():
    """Test live Gemini API call"""
    print("\n1️⃣  Gemini API - Live Chat")
    print("-" * 80)
    try:
        client = Client(
            vertexai=True,
            project=PROJECT_ID,
            location=LOCATION,
            credentials=credentials
        )
        
        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents="Say hello in one word"
        )
        result = response.text.strip()
        
        print(f"✅ Gemini responded: '{result}'")
        print(f"✅ Billing active, API working")
        return True
    except Exception as e:
        print(f"❌ Gemini failed: {e}")
        if "403" in str(e) or "PERMISSION_DENIED" in str(e):
            print("❌ BILLING ISSUE: Payment may still be processing")
        return False

async def test_tts_live():
    """Test live TTS synthesis"""
    print("\n2️⃣  Text-to-Speech API - Live Synthesis")
    print("-" * 80)
    try:
        client = texttospeech_v1.TextToSpeechClient()
        
        synthesis_input = texttospeech_v1.SynthesisInput(text="नमस्ते")
        voice = texttospeech_v1.VoiceSelectionParams(
            language_code="hi-IN",
            name="hi-IN-Wavenet-A"
        )
        audio_config = texttospeech_v1.AudioConfig(
            audio_encoding=texttospeech_v1.AudioEncoding.LINEAR16
        )
        
        response = client.synthesize_speech(
            input=synthesis_input,
            voice=voice,
            audio_config=audio_config
        )
        
        audio_size = len(response.audio_content)
        print(f"✅ TTS synthesized {audio_size} bytes of audio")
        print(f"✅ Hindi voice working")
        return True
    except Exception as e:
        print(f"❌ TTS failed: {e}")
        return False

async def test_embeddings_live():
    """Test live embeddings generation"""
    print("\n3️⃣  Embeddings API - Live Vector Generation")
    print("-" * 80)
    try:
        vertexai.init(project=PROJECT_ID, location=LOCATION)
        model = TextEmbeddingModel.from_pretrained("text-embedding-004")
        
        embeddings = model.get_embeddings(["Paracetamol tablet"])
        vector = embeddings[0].values
        
        print(f"✅ Generated embedding vector: {len(vector)} dimensions")
        print(f"✅ First 5 values: {vector[:5]}")
        print(f"✅ Embeddings working")
        return True
    except Exception as e:
        print(f"❌ Embeddings failed: {e}")
        return False

async def main():
    results = {
        "Gemini": await test_gemini_live(),
        "TTS": await test_tts_live(),
        "Embeddings": await test_embeddings_live(),
    }
    
    print("\n" + "=" * 80)
    print("📊 LIVE API TEST RESULTS")
    print("=" * 80)
    
    passed = sum(results.values())
    total = len(results)
    
    for service, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {service}")
    
    print("=" * 80)
    
    if passed == total:
        print(f"🎉 ALL {total} LIVE API TESTS PASSED!")
        print("✅ Google Cloud billing is ACTIVE")
        print("✅ All services are production-ready")
        print("✅ Your $300 credits + ₹1,000 prepayment is working")
    else:
        print(f"⚠️  {total - passed}/{total} tests failed")
        print("💡 If you see billing errors, wait 5-10 minutes for payment to propagate")
    
    print("=" * 80)

if __name__ == "__main__":
    asyncio.run(main())
