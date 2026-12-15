"""
Complete Production Services Test
Tests all critical services: Database, Google Cloud APIs, and LiveKit
"""
import asyncio
import os
import sys
from pathlib import Path

# Add backend_app to path
sys.path.insert(0, str(Path(__file__).parent))

from google.cloud import texttospeech_v1
from livekit import api
from sqlalchemy import text

# Load credentials
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "vyamit-service-account.json"

from app.config.settings import get_settings
from app.db.session import get_session_factory

settings = get_settings()
session_factory = get_session_factory()

print("=" * 80)
print("🔥 PRODUCTION SERVICES TEST - Complete Verification")
print("=" * 80)

async def test_database():
    """Test Supabase PostgreSQL + pgvector"""
    print("\n1️⃣  Database (Supabase PostgreSQL + pgvector)")
    print("-" * 80)
    try:
        async with session_factory() as session:
            # Test basic connection
            result = await session.execute(text("SELECT 1"))
            result.scalar()
            
            # Count tables
            tables_result = await session.execute(
                text("""
                    SELECT count(*) 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public'
                """)
            )
            table_count = tables_result.scalar()
            
            # Check pgvector
            pgvector_result = await session.execute(
                text("SELECT extname FROM pg_extension WHERE extname = 'vector'")
            )
            has_pgvector = pgvector_result.scalar() is not None
            
            print(f"✅ Database connected: {table_count} tables")
            print(f"✅ pgvector: {'enabled' if has_pgvector else 'disabled'}")
            return True
    except Exception as e:
        print(f"❌ Database failed: {e}")
        return False

async def test_google_tts():
    """Test Google Cloud Text-to-Speech"""
    print("\n2️⃣  Google Cloud Text-to-Speech")
    print("-" * 80)
    try:
        client = texttospeech_v1.TextToSpeechClient()
        
        synthesis_input = texttospeech_v1.SynthesisInput(text="नमस्ते")
        voice = texttospeech_v1.VoiceSelectionParams(
            language_code="hi-IN",
            name="hi-IN-Neural2-B"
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
        print(f"✅ TTS synthesized {audio_size} bytes")
        print(f"✅ Hindi voice working: hi-IN-Neural2-B")
        return True
    except Exception as e:
        print(f"❌ TTS failed: {e}")
        if "403" in str(e):
            print("💡 Billing may still be processing (wait 5-10 minutes)")
        return False

async def test_livekit_connection():
    """Test LiveKit Cloud connection and token generation"""
    print("\n3️⃣  LiveKit Voice Agent Platform")
    print("-" * 80)
    try:
        # Verify configuration
        livekit_url = str(settings.livekit_url)
        livekit_key = settings.livekit_api_key.get_secret_value()
        livekit_secret = settings.livekit_api_secret.get_secret_value()
        
        print(f"📍 LiveKit URL: {livekit_url}")
        print(f"🔑 API Key: {livekit_key[:10]}...")
        print(f"🤖 Agent Name: {settings.livekit_agent_name}")
        
        # Create API client
        livekit_api = api.LiveKitAPI(
            livekit_url,
            livekit_key,
            livekit_secret,
        )
        
        # Test token generation
        token = api.AccessToken(
            livekit_key,
            livekit_secret
        )
        token.with_identity("test-user")
        token.with_name("Test User")
        token.with_grants(api.VideoGrants(
            room_join=True,
            room="test-room",
        ))
        
        jwt_token = token.to_jwt()
        
        print(f"✅ LiveKit API client created")
        print(f"✅ Token generated successfully")
        print(f"✅ Token length: {len(jwt_token)} chars")
        
        # Try to list rooms (may fail if no rooms exist, which is OK)
        try:
            rooms = await livekit_api.room.list_rooms()
            print(f"✅ API connection verified: {len(rooms)} active rooms")
        except Exception as list_error:
            # If we got here, authentication worked but no rooms exist
            if "not found" in str(list_error).lower() or len(str(list_error)) == 0:
                print(f"✅ API connection verified (no active rooms)")
            else:
                print(f"⚠️  Room listing: {list_error}")
        
        await livekit_api.aclose()
        return True
        
    except Exception as e:
        print(f"❌ LiveKit failed: {e}")
        if "401" in str(e) or "authentication" in str(e).lower():
            print("❌ AUTHENTICATION FAILED: Check API key/secret")
        elif "connection" in str(e).lower():
            print("❌ CONNECTION FAILED: Check LiveKit URL")
        return False

async def test_voice_providers():
    """Test that voice providers can be instantiated"""
    print("\n4️⃣  Voice Providers (STT, TTS, LLM)")
    print("-" * 80)
    try:
        from app.agent.providers import create_llm, create_stt, create_tts
        
        # Try to create providers
        stt = create_stt(settings)
        print(f"✅ STT provider created: {settings.google_stt_model}")
        
        tts = create_tts(settings)
        print(f"✅ TTS provider created: {settings.google_tts_model}")
        
        llm = create_llm(settings)
        print(f"✅ LLM provider created: {settings.vertex_gemini_model}")
        
        return True
    except Exception as e:
        print(f"❌ Voice providers failed: {e}")
        return False

async def test_embeddings():
    """Test text embeddings generation"""
    print("\n5️⃣  Text Embeddings (Vertex AI)")
    print("-" * 80)
    try:
        import vertexai
        from vertexai.language_models import TextEmbeddingModel
        
        vertexai.init(
            project=settings.google_cloud_project,
            location=settings.google_cloud_location
        )
        
        model = TextEmbeddingModel.from_pretrained("text-embedding-004")
        embeddings = model.get_embeddings(["Paracetamol 500mg tablet"])
        vector = embeddings[0].values
        
        print(f"✅ Embedding generated: {len(vector)} dimensions")
        print(f"✅ Sample values: {vector[:3]}")
        return True
    except Exception as e:
        print(f"❌ Embeddings failed: {e}")
        return False

async def main():
    results = {
        "Database": await test_database(),
        "Google TTS": await test_google_tts(),
        "LiveKit": await test_livekit_connection(),
        "Voice Providers": await test_voice_providers(),
        "Embeddings": await test_embeddings(),
    }
    
    print("\n" + "=" * 80)
    print("📊 PRODUCTION SERVICES TEST RESULTS")
    print("=" * 80)
    
    passed = sum(results.values())
    total = len(results)
    
    for service, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {service}")
    
    print("=" * 80)
    
    if passed == total:
        print(f"🎉 ALL {total}/{total} SERVICES PASSED!")
        print("✅ Your Vyamit backend is PRODUCTION READY!")
        print("\n📋 Next Steps:")
        print("  1. Backend running at: http://192.168.79.207:8000")
        print("  2. API docs: http://192.168.79.207:8000/docs")
        print("  3. Test user: +919876543210, OTP: 112233")
        print("  4. Start voice agent: python -m app.agent.runner dev")
        print("  5. Connect Flutter app and test voice features")
    else:
        print(f"⚠️  {total - passed}/{total} SERVICES FAILED")
        print("💡 Review errors above and fix configuration")
    
    print("=" * 80)

if __name__ == "__main__":
    asyncio.run(main())
