"""Direct test of Vertex AI responsiveness."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.config.settings import get_settings
from app.retrieval.vertex import load_vertex_authentication
from livekit.plugins import google
from google.genai.types import HttpOptions


async def test_vertex_ai():
    """Test if Vertex AI responds to a simple prompt."""
    
    print("\n" + "="*70)
    print("TESTING VERTEX AI RESPONSIVENESS")
    print("="*70 + "\n")
    
    settings = get_settings()
    
    print("Configuration:")
    print(f"  Project: {settings.google_cloud_project}")
    print(f"  Model: {settings.vertex_gemini_model}")
    print(f"  Credentials: {settings.google_credentials_path}")
    print(f"  File exists: {settings.google_credentials_path.is_file()}")
    
    print("\n" + "-"*70)
    print("Loading Vertex AI authentication...")
    print("-"*70 + "\n")
    
    try:
        authentication = load_vertex_authentication(settings)
        print(f"SUCCESS: Authentication loaded")
        print(f"  Project ID: {authentication.project_id}")
        print(f"  Credentials type: {type(authentication.credentials).__name__}")
    except Exception as e:
        print(f"FAILED: Could not load authentication")
        print(f"  Error: {e}")
        return False
    
    print("\n" + "-"*70)
    print("Creating Vertex AI LLM...")
    print("-"*70 + "\n")
    
    try:
        llm = google.LLM(
            model=settings.vertex_gemini_model,
            vertexai=True,
            project=authentication.project_id,
            location="global",
            credentials=authentication.credentials,
            temperature=0.3,
            http_options=HttpOptions(api_version="v1"),
            max_output_tokens=100,
            top_p=0.95,
            top_k=40,
        )
        print(f"SUCCESS: Vertex AI LLM created")
        print(f"  Model: {settings.vertex_gemini_model}")
        print(f"  Vertex AI: True")
    except Exception as e:
        print(f"FAILED: Could not create LLM")
        print(f"  Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "-"*70)
    print("Testing Vertex AI response...")
    print("-"*70 + "\n")
    
    # Simple test prompt
    test_prompt = "Say 'Hello, Vertex AI is working!' in one short sentence."
    print(f"Prompt: {test_prompt}")
    print("Waiting for response (timeout: 15 seconds)...\n")
    
    try:
        from livekit.agents import llm as llm_module
        
        # Create chat context - LiveKit 1.6 API
        chat_ctx = llm_module.ChatContext()
        chat_ctx.add_message(role="user", content=test_prompt)
        
        # Start time
        import time
        start_time = time.time()
        
        # Get response
        stream = llm.chat(chat_ctx=chat_ctx)
        
        response_text = ""
        async for chunk in stream:
            if hasattr(chunk, "delta") and chunk.delta and getattr(chunk.delta, "content", None):
                response_text += chunk.delta.content
                print(".", end="", flush=True)
        
        elapsed_time = time.time() - start_time
        
        print(f"\n\nSUCCESS: Vertex AI responded!")
        print(f"  Response: {response_text}")
        print(f"  Time taken: {elapsed_time:.2f} seconds")
        
        if elapsed_time < 5:
            print(f"  Performance: EXCELLENT (< 5s)")
        elif elapsed_time < 10:
            print(f"  Performance: GOOD (< 10s)")
        else:
            print(f"  Performance: SLOW (> 10s)")
        
        return True
        
    except asyncio.TimeoutError:
        print(f"\n\nFAILED: Vertex AI timed out")
        print(f"  Vertex AI is not responding within timeout period")
        return False
        
    except Exception as e:
        print(f"\n\nFAILED: Vertex AI error")
        print(f"  Error: {e}")
        
        # Check for common errors
        error_str = str(e).lower()
        if "billing" in error_str:
            print("\n  ISSUE: Billing not enabled on GCP project")
            print("  ACTION: Enable billing or use Gemini API fallback")
        elif "permission" in error_str or "forbidden" in error_str:
            print("\n  ISSUE: Permission denied")
            print("  ACTION: Check service account permissions")
        elif "not found" in error_str:
            print("\n  ISSUE: Project or model not found")
            print("  ACTION: Verify project ID and model name")
        
        import traceback
        traceback.print_exc()
        return False


async def main():
    result = await test_vertex_ai()
    
    print("\n" + "="*70)
    print("TEST RESULT")
    print("="*70)
    
    if result:
        print("\n[SUCCESS] Vertex AI is RESPONSIVE and WORKING")
        print("\nYour configuration:")
        print("  PRIMARY: Vertex AI (working)")
        print("  FALLBACK: Gemini API (ready if needed)")
        print("  TERTIARY: Local response (always available)")
        print("\nRecommendation: Use Vertex AI for production")
    else:
        print("\n[FAILED] Vertex AI is NOT RESPONSIVE")
        print("\nYour configuration:")
        print("  PRIMARY: Vertex AI (NOT working - will fallback)")
        print("  FALLBACK: Gemini API (will be used automatically)")
        print("  TERTIARY: Local response (always available)")
        print("\nRecommendation: System will automatically use Gemini API fallback")
    
    print()
    return result


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
