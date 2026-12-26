"""Simple configuration checker after git reset."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.config.settings import get_settings
from app.agent.providers import create_llm

def main():
    print("\n" + "="*60)
    print("CONFIGURATION CHECK AFTER GIT RESET")
    print("="*60 + "\n")
    
    settings = get_settings()
    
    # Check key settings
    print("1. Environment Variables:")
    print(f"   - GOOGLE_API_KEY: {'SET' if settings.google_api_key else 'NOT SET'}")
    if settings.google_api_key:
        key = settings.google_api_key.get_secret_value()
        print(f"     Key: {key[:20]}... (length: {len(key)})")
    
    print(f"   - GOOGLE_CLOUD_PROJECT: {settings.google_cloud_project}")
    print(f"   - GOOGLE_CREDENTIALS: {settings.google_application_credentials}")
    print(f"   - Credentials file exists: {settings.google_credentials_path.is_file()}")
    
    print("\n2. LLM Configuration:")
    print(f"   - livekit_cloud_llm_enabled: {settings.livekit_cloud_llm_enabled}")
    print(f"   - vertex_gemini_model: {settings.vertex_gemini_model}")
    
    # Check for AI Studio settings (might not exist after reset)
    if hasattr(settings, 'livekit_ai_studio_enabled'):
        print(f"   - livekit_ai_studio_enabled: {settings.livekit_ai_studio_enabled}")
        print(f"   - gemini_api_model: {settings.gemini_api_model}")
    else:
        print("   - livekit_ai_studio_enabled: NOT DEFINED (removed in git reset)")
    
    print("\n3. Provider Creation Test:")
    try:
        llm = create_llm(settings)
        print(f"   - LLM created: {type(llm).__name__}")
        
        # Check what's in the fallback adapter
        if hasattr(llm, '_llms'):
            models = llm._llms
            print(f"   - Number of models in adapter: {len(models)}")
            for idx, model in enumerate(models):
                print(f"     {idx+1}. {type(model).__name__}")
                if hasattr(model, '_model'):
                    print(f"        Model: {model._model}")
                if hasattr(model, '_vertexai'):
                    print(f"        Vertex AI: {model._vertexai}")
        
    except Exception as e:
        print(f"   - ERROR creating LLM: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*60)
    print("ANALYSIS")
    print("="*60)
    
    if not settings.livekit_cloud_llm_enabled:
        print("\nCurrent behavior:")
        print("- livekit_cloud_llm_enabled = False")
        print("- Requests will go to: LocalAvailabilityLLM ONLY")
        print("- NO external API calls (Vertex AI or Gemini API)")
        print("- Returns Hindi offline message")
        print("\nYour Gemini API key is NOT being used!")
    else:
        print("\nCurrent behavior:")
        print("- livekit_cloud_llm_enabled = True")
        print("- Requests will go to: Vertex AI")
        print("- Fallback: LocalAvailabilityLLM")
        print("- Gemini API key is NOT used (Vertex AI uses service account)")
    
    print("\n" + "="*60)
    print("RECOMMENDATION")
    print("="*60)
    
    if not hasattr(settings, 'livekit_ai_studio_enabled'):
        print("\nThe AI Studio code was removed in git reset.")
        print("Your options:")
        print("\n1. Keep current (Local only - NO API calls):")
        print("   - Pros: No billing, works offline")
        print("   - Cons: No real AI responses")
        print("\n2. Enable Vertex AI:")
        print("   - Set LIVEKIT_CLOUD_LLM_ENABLED=true in .env")
        print("   - Pros: Full AI features")
        print("   - Cons: May have billing issues")
        print("\n3. Restore AI Studio code (RECOMMENDED):")
        print("   - Restore the AI Studio integration from previous version")
        print("   - Uses your free Gemini API key")
        print("   - No billing issues")
    
    print()

if __name__ == "__main__":
    main()
