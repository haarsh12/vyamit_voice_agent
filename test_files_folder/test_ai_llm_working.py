"""Test script to verify AI LLM (Gemini) is working properly."""

import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend_app"))

from app.config.settings import Settings
from app.integrations.vertex_gemini import create_vertex_gemini_client


async def test_gemini_llm():
    """Test Gemini LLM with a simple question."""
    
    print("🧪 Testing Gemini LLM Configuration...")
    print("=" * 60)
    
    settings = Settings()
    
    print(f"✓ Model: {settings.vertex_gemini_model}")
    print(f"✓ Project: {settings.google_cloud_project}")
    print(f"✓ Credentials: {settings.google_credentials_path}")
    print(f"✓ API Key set: {'Yes' if settings.google_api_key else 'No'}")
    print()
    
    # Test Vertex AI client
    print("🔧 Testing Vertex AI Client...")
    try:
        vertex_client = create_vertex_gemini_client(settings)
        print("✓ Vertex AI client created successfully")
        
        # Try a simple generation
        response = vertex_client.models.generate_content(
            model=settings.vertex_gemini_model,
            contents="Say 'Hello from Gemini!' in one sentence."
        )
        
        if response and response.text:
            print(f"✓ Vertex AI Response: {response.text.strip()}")
            return True
        else:
            print("✗ Vertex AI returned empty response")
            
    except Exception as e:
        print(f"✗ Vertex AI Error: {str(e)[:200]}")
        
        # Try with API key fallback
        if settings.google_api_key:
            print("\n🔧 Testing Free Gemini API (fallback)...")
            try:
                from google.genai import Client
                api_client = Client()
                
                response = api_client.models.generate_content(
                    model=settings.vertex_gemini_model,
                    contents="Say 'Hello from Gemini API!' in one sentence."
                )
                
                if response and response.text:
                    print(f"✓ Free API Response: {response.text.strip()}")
                    print("\n✅ AI LLM is working via FREE Gemini API!")
                    return True
                    
            except Exception as api_err:
                print(f"✗ Free API Error: {str(api_err)[:200]}")
        
        print("\n❌ AI LLM is NOT working properly")
        return False
    
    print("\n✅ AI LLM is working via Vertex AI!")
    return True


async def test_voice_agent_config():
    """Test voice agent provider configuration."""
    
    print("\n🎙️ Testing Voice Agent Configuration...")
    print("=" * 60)
    
    settings = Settings()
    
    try:
        from app.agent.providers import create_llm, create_stt, create_tts
        
        # Test LLM provider
        print("🔧 Creating LLM provider...")
        llm = create_llm(settings)
        print(f"✓ LLM Provider: {type(llm).__name__}")
        
        # Test STT provider
        print("🔧 Creating STT provider...")
        stt = create_stt(settings)
        print(f"✓ STT Provider: {type(stt).__name__}")
        
        # Test TTS provider
        print("🔧 Creating TTS provider...")
        tts = create_tts(settings)
        print(f"✓ TTS Provider: {type(tts).__name__}")
        
        print("\n✅ All voice agent providers initialized successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ Voice agent provider error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run all tests."""
    
    print("\n" + "=" * 60)
    print("🚀 COMPREHENSIVE AI LLM & SERVICES TEST")
    print("=" * 60 + "\n")
    
    llm_ok = await test_gemini_llm()
    voice_ok = await test_voice_agent_config()
    
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 60)
    print(f"{'✅' if llm_ok else '❌'} Gemini LLM: {'WORKING' if llm_ok else 'FAILED'}")
    print(f"{'✅' if voice_ok else '❌'} Voice Agent: {'WORKING' if voice_ok else 'FAILED'}")
    print("=" * 60)
    
    if llm_ok and voice_ok:
        print("\n🎉 ALL SERVICES ARE WORKING PROPERLY!")
        return 0
    else:
        print("\n⚠️ SOME SERVICES NEED ATTENTION")
        
        if not llm_ok:
            print("\n💡 Fix for Gemini LLM:")
            print("   1. Get FREE API key: https://aistudio.google.com/app/apikey")
            print("   2. Add to .env: GOOGLE_API_KEY=your-key-here")
            print("   3. Restart backend services")
        
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
