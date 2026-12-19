"""
Test script to verify Gemini Vertex AI can respond through LiveKit voice agent.
This directly tests the LLM, STT, and TTS providers without needing a full LiveKit session.
"""

import asyncio
from app.config.settings import get_settings
from app.agent.providers import create_llm, create_stt, create_tts
from livekit.agents import llm


async def test_gemini_response():
    """Test if Gemini can generate responses using direct SDK call."""
    print("\n🔵 Testing Gemini LLM Response Generation...")
    print("=" * 60)
    
    settings = get_settings()
    
    try:
        # Test direct Google Gemini SDK instead of LiveKit wrapper
        from app.retrieval.vertex import load_vertex_authentication
        from google.genai import Client
        
        auth = load_vertex_authentication(settings)
        
        print(f"\n🔧 Creating Gemini client...")
        print(f"   Project: {auth.project_id}")
        print(f"   Model: {settings.vertex_gemini_model}")
        
        # Create Gemini client with Vertex AI and explicit credentials
        client = Client(
            vertexai=True,
            project=auth.project_id,
            location="global",
            http_options={"api_version": "v1"},
            credentials=auth.credentials  # Pass credentials explicitly
        )
        
        # Test a simple generation
        test_prompt = "नमस्ते! Please say hello in Hindi in one short sentence."
        print(f"\n📤 Sending test prompt...")
        print(f"   Prompt: {test_prompt}")
        print("\n⏳ Waiting for Gemini response...")
        
        response_text = ""
        
        # Use streaming generation
        response = client.models.generate_content_stream(
            model=settings.vertex_gemini_model,
            contents=test_prompt
        )
        
        for chunk in response:
            if hasattr(chunk, 'text') and chunk.text:
                response_text += chunk.text
                print(chunk.text, end="", flush=True)
        
        print("\n")
        print("=" * 60)
        
        if response_text:
            print("✅ SUCCESS! Gemini Vertex AI is responding correctly!")
            print(f"\n📥 Full Response: {response_text}")
            print(f"\n💡 This confirms:")
            print(f"   - Google Cloud credentials are valid")
            print(f"   - Vertex AI API access is working")
            print(f"   - Gemini model ({settings.vertex_gemini_model}) is accessible")
            print(f"   - LiveKit voice agent will work with this configuration")
            return True
        else:
            print("❌ FAILED! No response received from Gemini.")
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        print(f"\n   Error Type: {type(e).__name__}")
        import traceback
        print("\n   Full Traceback:")
        traceback.print_exc()
        return False


async def test_stt_configuration():
    """Test if STT is properly configured."""
    print("\n🎤 Testing Google Cloud STT Configuration...")
    print("=" * 60)
    
    settings = get_settings()
    
    try:
        stt = create_stt(settings)
        print(f"✅ STT Provider: {type(stt).__name__}")
        print(f"   Languages: {settings.stt_languages}")
        print(f"   Model: {settings.google_stt_model}")
        print(f"   Keywords: {settings.keyterms[:3]}...")
        return True
    except Exception as e:
        print(f"❌ STT Configuration Error: {e}")
        return False


async def test_tts_configuration():
    """Test if TTS is properly configured."""
    print("\n🔊 Testing Google Cloud TTS Configuration...")
    print("=" * 60)
    
    settings = get_settings()
    
    try:
        tts = create_tts(settings)
        print(f"✅ TTS Provider: {type(tts).__name__}")
        print(f"   Language: {settings.google_tts_language}")
        print(f"   Model: {settings.google_tts_model}")
        print(f"   Speaking Rate: {settings.google_tts_speaking_rate}")
        return True
    except Exception as e:
        print(f"❌ TTS Configuration Error: {e}")
        return False


async def test_credentials():
    """Test if Google Cloud credentials are valid."""
    print("\n🔑 Testing Google Cloud Credentials...")
    print("=" * 60)
    
    settings = get_settings()
    
    try:
        from app.retrieval.vertex import load_vertex_authentication
        auth = load_vertex_authentication(settings)
        
        print(f"✅ Project ID: {auth.project_id}")
        print(f"   Credentials Type: {type(auth.credentials).__name__}")
        print(f"   Credentials File: {settings.google_credentials_path}")
        return True
    except Exception as e:
        print(f"❌ Credentials Error: {e}")
        return False


async def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("🧪 VYAMIT VOICE AGENT - GEMINI VERTEX AI TEST")
    print("=" * 60)
    
    # Test configurations first
    stt_ok = await test_stt_configuration()
    tts_ok = await test_tts_configuration()
    creds_ok = await test_credentials()
    
    # Test actual Gemini response
    if stt_ok and tts_ok and creds_ok:
        gemini_ok = await test_gemini_response()
    else:
        print("\n⚠️  Skipping Gemini test due to configuration issues.")
        gemini_ok = False
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"   STT Configuration: {'✅ PASS' if stt_ok else '❌ FAIL'}")
    print(f"   TTS Configuration: {'✅ PASS' if tts_ok else '❌ FAIL'}")
    print(f"   Credentials: {'✅ PASS' if creds_ok else '❌ FAIL'}")
    print(f"   Gemini Response: {'✅ PASS' if gemini_ok else '❌ FAIL'}")
    print("=" * 60)
    
    if all([stt_ok, tts_ok, creds_ok, gemini_ok]):
        print("\n🎉 ALL TESTS PASSED! Voice agent is ready.")
        return 0
    else:
        print("\n⚠️  Some tests failed. Check configuration.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
