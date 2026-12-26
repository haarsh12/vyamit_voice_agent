"""Quick test to verify Gemini API configuration and connectivity."""

import asyncio
import sys
from pathlib import Path

# Add the app directory to the path
sys.path.insert(0, str(Path(__file__).parent))

from app.config.settings import get_settings
from app.agent.providers import create_llm, create_stt, create_tts


def test_settings():
    """Test that settings are loaded correctly."""
    print("=" * 60)
    print("TESTING SETTINGS CONFIGURATION")
    print("=" * 60)
    
    settings = get_settings()
    
    print(f"✓ App Environment: {settings.app_env}")
    print(f"✓ Google Cloud Project: {settings.google_cloud_project}")
    print(f"✓ Google Cloud Location: {settings.google_cloud_location}")
    print(f"✓ Google Credentials File: {settings.google_application_credentials}")
    
    # Check if credentials file exists
    if settings.google_credentials_path.is_file():
        print(f"✓ Credentials file EXISTS at: {settings.google_credentials_path}")
    else:
        print(f"✗ Credentials file NOT FOUND at: {settings.google_credentials_path}")
    
    # Check API key
    if settings.google_api_key:
        api_key = settings.google_api_key.get_secret_value()
        print(f"✓ Google API Key configured: {api_key[:20]}... (length: {len(api_key)})")
    else:
        print("✗ Google API Key NOT configured")
    
    # Check LLM settings
    print(f"\n--- LLM Configuration ---")
    print(f"✓ Vertex Gemini Model: {settings.vertex_gemini_model}")
    print(f"✓ Gemini API Model: {settings.gemini_api_model}")
    print(f"✓ LiveKit Cloud LLM Enabled: {settings.livekit_cloud_llm_enabled}")
    print(f"✓ LiveKit AI Studio Enabled: {settings.livekit_ai_studio_enabled}")
    print(f"✓ Token Saver Cloud LLM Enabled: {settings.token_saver_cloud_llm_enabled}")
    print(f"✓ Token Saver AI Studio Enabled: {settings.token_saver_ai_studio_enabled}")
    
    # Check STT/TTS settings
    print(f"\n--- STT/TTS Configuration ---")
    print(f"✓ Google STT Model: {settings.google_stt_model}")
    print(f"✓ Google STT Languages: {settings.stt_languages}")
    print(f"✓ Google TTS Language: {settings.google_tts_language}")
    print(f"✓ Google TTS Model: {settings.google_tts_model}")
    
    # Check LiveKit settings
    print(f"\n--- LiveKit Configuration ---")
    print(f"✓ LiveKit URL: {settings.livekit_url}")
    print(f"✓ LiveKit Agent Name: {settings.livekit_agent_name}")
    if settings.livekit_api_key:
        print(f"✓ LiveKit API Key: {settings.livekit_api_key.get_secret_value()[:10]}...")
    if settings.livekit_api_secret:
        print(f"✓ LiveKit API Secret: {settings.livekit_api_secret.get_secret_value()[:10]}...")
    
    return settings


def test_providers():
    """Test that providers can be instantiated."""
    print("\n" + "=" * 60)
    print("TESTING PROVIDER CREATION")
    print("=" * 60)
    
    settings = get_settings()
    
    try:
        # Test STT
        print("\n--- Testing STT Provider ---")
        stt = create_stt(settings)
        print(f"✓ STT Provider created: {type(stt).__name__}")
        print(f"  Type: {type(stt)}")
        
        # Test TTS
        print("\n--- Testing TTS Provider ---")
        tts = create_tts(settings)
        print(f"✓ TTS Provider created: {type(tts).__name__}")
        print(f"  Type: {type(tts)}")
        
        # Test LLM
        print("\n--- Testing LLM Provider ---")
        llm = create_llm(settings)
        print(f"✓ LLM Provider created: {type(llm).__name__}")
        print(f"  Type: {type(llm)}")
        
        # Check if it's a FallbackAdapter
        if hasattr(llm, 'llm'):
            print(f"  Fallback LLMs configured: {len(llm.llm)} models")
            for idx, model in enumerate(llm.llm):
                print(f"    {idx + 1}. {type(model).__name__}")
        
        return True
        
    except Exception as e:
        print(f"\n✗ ERROR creating providers: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_gemini_api():
    """Test Gemini API connectivity with a simple request."""
    print("\n" + "=" * 60)
    print("TESTING GEMINI API CONNECTIVITY")
    print("=" * 60)
    
    settings = get_settings()
    
    if not settings.google_api_key:
        print("✗ Cannot test API - GOOGLE_API_KEY not configured")
        return False
    
    try:
        from google import genai
        from google.genai.types import GenerateContentConfig

        api_key = settings.google_api_key.get_secret_value()
        client = genai.Client(api_key=api_key, vertexai=False)

        print(f"\n--- Testing with model: {settings.gemini_api_model} ---")

        # Test with a simple prompt
        print("Sending test prompt: 'Hello, please respond with a short greeting.'")
        response = client.models.generate_content(
            model=settings.gemini_api_model,
            contents="Hello, please respond with a short greeting.",
            config=GenerateContentConfig(
                temperature=settings.gemini_temperature,
                max_output_tokens=256,
            ),
        )

        print(f"\n✓ API Response received:")
        print(f"  Response text: {(response.text or '')[:100]}...")
        print(f"\n✓ Gemini API is WORKING correctly!")

        return True
        
    except Exception as e:
        print(f"\n✗ ERROR testing Gemini API: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\n")
    print("=" * 60)
    print("VYAMIT GEMINI AI & LLM CONFIGURATION TEST")
    print("=" * 60)
    print("\n")
    
    # Test 1: Settings
    try:
        settings = test_settings()
    except Exception as e:
        print(f"\n✗ FATAL ERROR loading settings: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 2: Providers
    providers_ok = test_providers()
    
    # Test 3: API Connectivity
    api_ok = asyncio.run(test_gemini_api())
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Settings Configuration: ✓ PASS")
    print(f"Provider Creation: {'✓ PASS' if providers_ok else '✗ FAIL'}")
    print(f"Gemini API Connectivity: {'✓ PASS' if api_ok else '✗ FAIL'}")
    
    if providers_ok and api_ok:
        print("\n✓✓✓ ALL TESTS PASSED! ✓✓✓")
        print("The Gemini AI and LLM are properly configured and working.")
        return True
    else:
        print("\n✗✗✗ SOME TESTS FAILED ✗✗✗")
        print("Please check the error messages above.")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
