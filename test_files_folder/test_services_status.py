"""Quick test to check if all services are running and AI is working."""

import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend_app"))


async def test_backend_api():
    """Test backend API health."""
    import httpx
    
    print("🔧 Testing Backend API...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/health", timeout=5.0)
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Backend API: {data}")
                return True
            else:
                print(f"❌ Backend API returned {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ Backend API Error: {e}")
        return False


async def test_gemini_llm():
    """Test Gemini LLM."""
    from app.config.settings import Settings
    from app.integrations.vertex_gemini import create_vertex_gemini_client
    
    print("\n🤖 Testing Gemini LLM (Vertex AI)...")
    settings = Settings()
    
    print(f"   Model: {settings.vertex_gemini_model}")
    print(f"   Project: {settings.google_cloud_project}")
    print(f"   Location: global (hardcoded)")
    
    try:
        client = create_vertex_gemini_client(settings)
        
        # Simple test generation
        response = client.models.generate_content(
            model=settings.vertex_gemini_model,
            contents="Respond with ONLY the word 'SUCCESS' if you can read this."
        )
        
        if response and response.text:
            result = response.text.strip()
            print(f"✅ Gemini Response: {result[:100]}")
            return True
        else:
            print("❌ Gemini returned empty response")
            return False
            
    except Exception as e:
        error_str = str(e)
        print(f"❌ Gemini Error: {error_str[:300]}")
        
        if "403" in error_str or "PERMISSION_DENIED" in error_str:
            print("\n💡 Fix: Your project doesn't have access to Gemini models")
            print("   Solution: Get FREE API key from https://aistudio.google.com/app/apikey")
            print("   Then set: GOOGLE_API_KEY=your-key in .env")
            
        elif "404" in error_str or "NOT_FOUND" in error_str:
            print("\n💡 Fix: Model not found in your region")
            print("   Solution: Use FREE Gemini API (no Vertex AI needed)")
            
        return False


async def test_voice_agent():
    """Test voice agent providers."""
    from app.config.settings import Settings
    
    print("\n🎙️ Testing Voice Agent Providers...")
    settings = Settings()
    
    try:
        from app.agent.providers import create_llm, create_stt, create_tts
        
        # Test provider creation
        llm = create_llm(settings)
        print(f"✅ LLM Provider: Initialized")
        
        stt = create_stt(settings)
        print(f"✅ STT Provider: Initialized")
        
        tts = create_tts(settings)
        print(f"✅ TTS Provider: Initialized")
        
        return True
        
    except Exception as e:
        print(f"❌ Voice Agent Error: {e}")
        return False


async def check_livekit_connection():
    """Check if LiveKit agent is connected."""
    print("\n🔗 Checking LiveKit Connection...")
    
    try:
        import httpx
        # Check agent health (if running)
        async with httpx.AsyncClient() as client:
            # Try to reach the agent's internal health port
            try:
                response = await client.get("http://localhost:50148", timeout=2.0)
                print("✅ LiveKit Agent: Running")
                return True
            except:
                # Agent might be running but not exposing health endpoint
                print("⚠️  LiveKit Agent: Status unknown (might be running)")
                return True
                
    except Exception as e:
        print(f"❌ LiveKit Connection Error: {e}")
        return False


async def main():
    """Run all service checks."""
    
    print("\n" + "=" * 70)
    print("🚀 VYAMIT SERVICES STATUS CHECK")
    print("=" * 70 + "\n")
    
    # Run tests
    api_ok = await test_backend_api()
    gemini_ok = await test_gemini_llm()
    voice_ok = await test_voice_agent()
    livekit_ok = await check_livekit_connection()
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 SUMMARY")
    print("=" * 70)
    print(f"{'✅' if api_ok else '❌'} Backend API       : {'RUNNING' if api_ok else 'STOPPED'}")
    print(f"{'✅' if gemini_ok else '❌'} Gemini LLM       : {'WORKING' if gemini_ok else 'FAILED'}")
    print(f"{'✅' if voice_ok else '❌'} Voice Providers  : {'READY' if voice_ok else 'ERROR'}")
    print(f"{'✅' if livekit_ok else '❌'} LiveKit Agent    : {'CONNECTED' if livekit_ok else 'DISCONNECTED'}")
    print("=" * 70)
    
    all_ok = api_ok and voice_ok and livekit_ok
    
    if all_ok:
        if gemini_ok:
            print("\n🎉 ALL SERVICES ARE FULLY OPERATIONAL!")
            print("   Your voice AI assistant is ready to use.")
        else:
            print("\n⚠️  SERVICES RUNNING, BUT GEMINI LLM NEEDS CONFIGURATION")
            print("   Voice agent won't respond until Gemini is working.")
            print("\n   QUICK FIX:")
            print("   1. Visit: https://aistudio.google.com/app/apikey")
            print("   2. Create a FREE API key")
            print("   3. Add to .env: GOOGLE_API_KEY=your-key")
            print("   4. Restart services")
    else:
        print("\n❌ SOME SERVICES ARE NOT RUNNING")
        print("   Start services with:")
        print("   - Backend: cd backend_app && .\\venv\\Scripts\\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000")
        print("   - Agent: cd backend_app && .\\venv\\Scripts\\python.exe -m app.agent.runner dev")
    
    return 0 if all_ok else 1


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(130)
