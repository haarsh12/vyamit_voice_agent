"""Direct Vertex AI test using google-genai SDK."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.config.settings import get_settings
from app.retrieval.vertex import load_vertex_authentication


def test_vertex_ai():
    """Test Vertex AI directly."""
    
    print("\n" + "="*70)
    print("VERTEX AI RESPONSIVENESS TEST (Direct API)")
    print("="*70 + "\n")
    
    settings = get_settings()
    
    print("Step 1: Configuration")
    print(f"  Project: {settings.google_cloud_project}")
    print(f"  Model: {settings.vertex_gemini_model}")
    print(f"  Credentials file: {settings.google_credentials_path}")
    print(f"  File exists: {settings.google_credentials_path.is_file()}\n")
    
    print("Step 2: Load Authentication")
    try:
        auth = load_vertex_authentication(settings)
        print(f"  SUCCESS - Project: {auth.project_id}\n")
    except Exception as e:
        print(f"  FAILED - Error: {e}\n")
        return False
    
    print("Step 3: Test Vertex AI API")
    try:
        import google.genai as genai
        from google.genai.types import GenerateContentConfig, GoogleSearch
        
        # Initialize client with Vertex AI
        client = genai.Client(
            vertexai=True,
            project=auth.project_id,
            location="global",
            credentials=auth.credentials
        )
        
        print(f"  Client created for Vertex AI")
        print(f"  Sending test prompt...\n")
        
        # Simple test
        import time
        start = time.time()
        
        response = client.models.generate_content(
            model=settings.vertex_gemini_model,
            contents="Say 'Vertex AI working' in 3 words",
            config=GenerateContentConfig(
                temperature=0.3,
                max_output_tokens=20,
            )
        )
        
        elapsed = time.time() - start
        
        print(f"  SUCCESS!")
        print(f"  Response: {response.text}")
        print(f"  Time: {elapsed:.2f}s")
        print(f"  Performance: {'EXCELLENT' if elapsed < 3 else 'GOOD' if elapsed < 7 else 'SLOW'}\n")
        
        return True
        
    except Exception as e:
        print(f"  FAILED!")
        print(f"  Error: {e}\n")
        
        error_str = str(e).lower()
        if "billing" in error_str or "403" in error_str:
            print("  >> ISSUE: Billing not enabled")
            print("  >> Your fallback (Gemini API) will be used automatically\n")
        elif "permission" in error_str or "denied" in error_str:
            print("  >> ISSUE: Permission denied")
            print("  >> Check service account permissions\n")
        elif "404" in error_str or "not found" in error_str:
            print("  >> ISSUE: Model or project not found")
            print("  >> Verify project ID and model name\n")
        
        import traceback
        traceback.print_exc()
        return False


def main():
    result = test_vertex_ai()
    
    print("="*70)
    print("RESULT")
    print("="*70 + "\n")
    
    if result:
        print("Status: Vertex AI is WORKING")
        print("\nRequest flow:")
        print("  1. Vertex AI (PRIMARY) <- ACTIVE")
        print("  2. Gemini API (FALLBACK) <- Ready if needed")
        print("  3. Local response (BACKUP) <- Last resort")
        print("\nRecommendation: Continue with current setup")
    else:
        print("Status: Vertex AI is NOT WORKING")
        print("\nRequest flow:")
        print("  1. Vertex AI (PRIMARY) <- Will fail")
        print("  2. Gemini API (FALLBACK) <- Will be used automatically")
        print("  3. Local response (BACKUP) <- Last resort")
        print("\nRecommendation: System will auto-fallback to Gemini API")
        print("                No action needed, users won't notice")
    
    print()
    return result


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
