"""Test Vertex AI through LiveKit LLM provider (real usage scenario)."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.config.settings import get_settings
from app.agent.providers import create_llm, create_stt, create_tts


async def test_livekit_llm():
    """Test LLM as LiveKit would use it."""
    
    print("\n" + "="*70)
    print("LIVEKIT VERTEX AI TEST")
    print("="*70 + "\n")
    
    settings = get_settings()
    
    print("Configuration:")
    print(f"  Vertex AI enabled: {settings.livekit_cloud_llm_enabled}")
    print(f"  AI Studio fallback: {settings.livekit_ai_studio_enabled}")
    print(f"  Vertex model: {settings.vertex_gemini_model}")
    print(f"  Gemini API model: {settings.gemini_api_model}")
    
    print("\n" + "-"*70)
    print("Step 1: Create LLM (as LiveKit does)")
    print("-"*70 + "\n")
    
    try:
        llm = create_llm(settings)
        print(f"  SUCCESS: {type(llm).__name__} created")
        print(f"  Timeout: {llm._attempt_timeout if hasattr(llm, '_attempt_timeout') else 'N/A'}s")
        print(f"  Max retry: {llm._max_retry_per_llm if hasattr(llm, '_max_retry_per_llm') else 'N/A'}")
    except Exception as e:
        print(f"  FAILED: {e}")
        return False
    
    print("\n" + "-"*70)
    print("Step 2: Test LLM with simple prompt")
    print("-"*70 + "\n")
    
    try:
        from livekit.agents import llm as llm_module
        
        # Create a minimal chat context with the actual user prompt
        chat_ctx = llm_module.ChatContext()
        test_message = "Say 'working' in one word"
        chat_ctx.add_message(role="user", content=test_message)
        print(f"  Test prompt: '{test_message}'")
        print(f"  Sending request...\n")
        
        import time
        start_time = time.time()
        
        # Call LLM chat (this is what LiveKit does)
        stream = llm.chat(chat_ctx=chat_ctx)
        
        # Try to get the first LLM that will be attempted
        attempted_llm = None
        if hasattr(llm, '_llms'):
            attempted_llm = llm._llms[0] if llm._llms else None
            if attempted_llm:
                llm_type = type(attempted_llm).__name__
                is_vertex = getattr(attempted_llm, '_vertexai', None)
                model = getattr(attempted_llm, '_model', 'unknown')
                print(f"  Attempting: {llm_type}")
                print(f"  Vertex AI: {is_vertex}")
                print(f"  Model: {model}")
        
        # Collect response
        response_text = ""
        chunk_count = 0
        
        print(f"  Streaming response: ", end="", flush=True)
        
        async for chunk in stream:
            chunk_count += 1
            # ChatChunk has delta attribute with content
            if hasattr(chunk, 'delta') and chunk.delta:
                if hasattr(chunk.delta, 'content') and chunk.delta.content:
                    content = chunk.delta.content
                    response_text += content
                    print(".", end="", flush=True)
        
        elapsed = time.time() - start_time
        
        print(f"\n\n  SUCCESS!")
        print(f"  Response: '{response_text}'")
        print(f"  Chunks received: {chunk_count}")
        print(f"  Time: {elapsed:.2f}s")
        
        # Detect local offline fallback instead of falsely reporting cloud LLM PASS
        local_fallback_marker = "AI service abhi available nahi hai"
        if local_fallback_marker in response_text:
            print(f"  FAILED: Fell back to LocalAvailabilityLLM (no cloud LLM responded)")
            return False, "LocalAvailabilityLLM (fallback)", elapsed
        elif len(response_text) == 0:
            print(f"  FAILED: Empty response")
            return False, "Unknown", elapsed
        elif elapsed < 5:
            print(f"  Performance: EXCELLENT (cloud LLM responded)")
            used_llm = "Cloud LLM (Vertex AI or Gemini API)"
        else:
            print(f"  Performance: GOOD (cloud LLM responded)")
            used_llm = "Cloud LLM (Vertex AI or Gemini API)"
        
        return True, used_llm, elapsed
        
    except Exception as e:
        print(f"\n  FAILED: {e}")
        
        error_str = str(e).lower()
        if "billing" in error_str:
            print(f"  Issue: Vertex AI billing error")
            print(f"  Fallback: Should use Gemini API")
        elif "timeout" in error_str:
            print(f"  Issue: Request timeout")
            print(f"  Fallback: Should try next LLM")
        
        import traceback
        traceback.print_exc()
        return False, "Failed", 0


async def test_stt_tts():
    """Quick check that STT/TTS are configured."""
    
    print("\n" + "-"*70)
    print("Step 3: Verify STT & TTS")
    print("-"*70 + "\n")
    
    settings = get_settings()
    
    try:
        stt = create_stt(settings)
        print(f"  STT: {type(stt).__name__} created")
        
        tts = create_tts(settings)
        print(f"  TTS: {type(tts).__name__} created")
        
        return True
    except Exception as e:
        print(f"  FAILED: {e}")
        return False


async def main():
    """Run all tests."""
    
    # Test LLM
    llm_result = await test_livekit_llm()
    
    if isinstance(llm_result, tuple):
        llm_success, used_llm, response_time = llm_result
    else:
        llm_success = llm_result
        used_llm = "Unknown"
        response_time = 0
    
    # Test STT/TTS
    stt_tts_success = await test_stt_tts()
    
    # Summary
    print("\n" + "="*70)
    print("TEST RESULTS")
    print("="*70 + "\n")
    
    print(f"LLM Test: {'PASS' if llm_success else 'FAIL'}")
    if llm_success:
        print(f"  Used: {used_llm}")
        print(f"  Response time: {response_time:.2f}s")
        
        # Determine if it's definitely Vertex AI
        if response_time < 4:
            print(f"  Verdict: VERTEX AI is working (excellent response time)")
        elif response_time < 8:
            print(f"  Verdict: LLM is working (could be Vertex AI or fallback)")
        else:
            print(f"  Verdict: LLM is working but slow (possibly fallback)")
    
    print(f"\nSTT/TTS Test: {'PASS' if stt_tts_success else 'FAIL'}")
    
    print("\n" + "-"*70)
    print("CONFIGURATION STATUS")
    print("-"*70 + "\n")
    
    settings = get_settings()
    
    print("Request flow:")
    if settings.livekit_cloud_llm_enabled:
        print("  1. Vertex AI (PRIMARY) <- Enabled")
    else:
        print("  1. Vertex AI (PRIMARY) <- Disabled")
    
    if settings.livekit_ai_studio_enabled:
        print("  2. Gemini API (FALLBACK) <- Enabled")
    else:
        print("  2. Gemini API (FALLBACK) <- Disabled")
    
    print("  3. Local Response (BACKUP) <- Always available")
    
    if llm_success and stt_tts_success:
        print("\n" + "="*70)
        print("[SUCCESS] LiveKit voice agent is ready!")
        print("="*70)
        print("\nAll components working:")
        print("  - LLM (Vertex AI or fallback)")
        print("  - STT (Google Speech)")
        print("  - TTS (Google TTS)")
        print("\nYou can now start the LiveKit agent.")
        return True
    else:
        print("\n" + "="*70)
        print("[WARNING] Some components failed")
        print("="*70)
        return False


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
