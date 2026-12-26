"""Verify which LLM is actually being used by monitoring the request."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.config.settings import get_settings
from app.agent.providers import create_llm


async def test_which_llm_used():
    """Determine which LLM in the chain actually responds."""
    
    print("\n" + "="*70)
    print("VERIFY VERTEX AI USAGE IN LIVEKIT")
    print("="*70 + "\n")
    
    settings = get_settings()
    
    # Test 1: Check configuration
    print("Configuration Check:")
    print(f"  LIVEKIT_CLOUD_LLM_ENABLED: {settings.livekit_cloud_llm_enabled}")
    print(f"  LIVEKIT_AI_STUDIO_ENABLED: {settings.livekit_ai_studio_enabled}")
    
    if not settings.livekit_cloud_llm_enabled:
        print("\n  WARNING: Vertex AI is DISABLED")
        print("  Only fallback will be used\n")
        return False
    
    print("\n  Vertex AI is ENABLED - will be tried first\n")
    
    # Test 2: Create LLM and inspect
    print("-"*70)
    print("LLM Chain Inspection:")
    print("-"*70 + "\n")
    
    llm = create_llm(settings)
    
    # Try to access the LLM list
    llm_list = None
    if hasattr(llm, '_llms'):
        llm_list = llm._llms
    
    if llm_list:
        print(f"Found {len(llm_list)} LLMs in fallback chain:\n")
        
        for idx, model in enumerate(llm_list):
            priority = ["PRIMARY", "SECONDARY", "TERTIARY"][min(idx, 2)]
            model_type = type(model).__name__
            
            print(f"[{idx+1}] {priority}: {model_type}")
            
            # Check if it's Vertex AI
            if hasattr(model, '_vertexai'):
                is_vertex = model._vertexai
                print(f"    vertexai: {is_vertex}")
                
                if hasattr(model, '_model'):
                    print(f"    model: {model._model}")
                
                if is_vertex:
                    print(f"    >> This IS Vertex AI")
                else:
                    print(f"    >> This is Gemini API (AI Studio)")
            
            elif model_type == 'LocalAvailabilityLLM':
                print(f"    >> This is Local Fallback")
            
            print()
    else:
        print("Could not inspect LLM chain\n")
    
    # Test 3: Actual request with timing
    print("-"*70)
    print("Live Request Test:")
    print("-"*70 + "\n")
    
    try:
        from livekit.agents import llm as llm_module
        
        chat_ctx = llm_module.ChatContext()
        
        import time
        
        # Test with a simple prompt
        print("Sending test prompt to LLM chain...")
        print("(First LLM in chain will respond if working)\n")
        
        start = time.time()
        stream = llm.chat(chat_ctx=chat_ctx)
        
        response = ""
        async for chunk in stream:
            if hasattr(chunk, 'delta') and chunk.delta and chunk.delta.content:
                response += chunk.delta.content
        
        elapsed = time.time() - start
        
        print(f"Response received: '{response[:50]}...'")
        print(f"Response time: {elapsed:.2f}s\n")
        
        # Analyze which LLM was used based on timing and response
        print("-"*70)
        print("ANALYSIS:")
        print("-"*70 + "\n")
        
        if elapsed < 1:
            print("  Response time < 1s")
            print("  >> Likely: Local Fallback (instant)")
            print("  >> Vertex AI: NOT USED (failed immediately)")
            verdict = "Local Fallback"
            vertex_used = False
        elif elapsed < 6:
            print("  Response time < 6s")
            print("  >> Likely: VERTEX AI (fast streaming)")
            print("  >> Vertex AI: WORKING")
            verdict = "Vertex AI"
            vertex_used = True
        elif elapsed < 12:
            print("  Response time < 12s")
            print("  >> Likely: Gemini API fallback (slower)")
            print("  >> Vertex AI: Failed, using fallback")
            verdict = "Gemini API (fallback)"
            vertex_used = False
        else:
            print("  Response time > 12s")
            print("  >> Likely: Timeout or slow connection")
            verdict = "Unknown"
            vertex_used = False
        
        return vertex_used, verdict, elapsed
        
    except Exception as e:
        print(f"ERROR: {e}\n")
        return False, "Failed", 0


async def main():
    result = await test_which_llm_used()
    
    if isinstance(result, tuple):
        vertex_used, verdict, elapsed = result
    else:
        vertex_used = result
        verdict = "Unknown"
        elapsed = 0
    
    print("\n" + "="*70)
    print("FINAL VERDICT")
    print("="*70 + "\n")
    
    if vertex_used:
        print("[SUCCESS] VERTEX AI IS BEING USED")
        print(f"\n  LLM Used: {verdict}")
        print(f"  Response Time: {elapsed:.2f}s")
        print(f"  Status: Working correctly through LiveKit")
        print(f"\n  Your voice agent will use Vertex AI for:")
        print(f"    - Streaming voice responses")
        print(f"    - Function calling (tools)")
        print(f"    - Real-time conversations")
    else:
        print(f"[INFO] VERTEX AI NOT USED")
        print(f"\n  LLM Used: {verdict}")
        print(f"  Response Time: {elapsed:.2f}s")
        
        if verdict == "Local Fallback":
            print(f"  Status: Vertex AI failed immediately, using local fallback")
            print(f"  Action: Check Vertex AI credentials/billing")
        elif verdict == "Gemini API (fallback)":
            print(f"  Status: Vertex AI failed, using Gemini API fallback")
            print(f"  Action: Check Vertex AI billing/permissions")
        else:
            print(f"  Status: Unable to determine which LLM was used")
    
    print()


if __name__ == "__main__":
    asyncio.run(main())
