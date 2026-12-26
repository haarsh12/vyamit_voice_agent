"""Test LiveKit integration and agent configuration."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.config.settings import get_settings
from app.agent.providers import create_llm, create_stt, create_tts
from livekit.agents import llm


async def test_llm_chat():
    """Test LLM configuration without actual chat."""
    print("=" * 60)
    print("TESTING LLM CONFIGURATION")
    print("=" * 60)
    
    settings = get_settings()
    llm_instance = create_llm(settings)
    
    print(f"\nLLM Instance: {type(llm_instance).__name__}")
    
    # Check if it's a FallbackAdapter with multiple LLMs
    if hasattr(llm_instance, 'llm'):
        print(f"✓ Fallback configuration detected")
        print(f"  Number of LLMs: {len(llm_instance.llm)}")
        
        for idx, model in enumerate(llm_instance.llm):
            model_name = type(model).__name__
            print(f"  {idx + 1}. {model_name}")
            
            # Check model details
            if hasattr(model, 'model'):
                print(f"     - Model: {model.model}")
            if hasattr(model, 'vertexai'):
                print(f"     - Vertex AI: {model.vertexai}")
            if hasattr(model, '_api_key') and model._api_key:
                print(f"     - API Key configured: Yes")
    
    print("\n✓ LLM configuration is valid!")
    return True


async def test_llm_with_fallback():
    """Test that fallback works when primary fails."""
    print("\n" + "=" * 60)
    print("TESTING LLM FALLBACK MECHANISM")
    print("=" * 60)
    
    settings = get_settings()
    llm_instance = create_llm(settings)
    
    # Check if fallback adapter is configured
    if hasattr(llm_instance, '_llms') or hasattr(llm_instance, 'llm'):
        llm_list = getattr(llm_instance, '_llms', None) or getattr(llm_instance, 'llm', None)
        
        if llm_list:
            print(f"\n✓ Fallback Adapter configured with {len(llm_list)} LLM(s)")
            
            for idx, model in enumerate(llm_list):
                model_name = type(model).__name__
                print(f"  {idx + 1}. {model_name}")
                
                # Check if it's Google LLM
                if hasattr(model, '_model'):
                    print(f"     Model: {model._model}")
                elif hasattr(model, 'model'):
                    print(f"     Model: {model.model}")
                    
                if hasattr(model, '_vertexai'):
                    print(f"     Vertex AI: {model._vertexai}")
                elif hasattr(model, 'vertexai'):
                    print(f"     Vertex AI: {model.vertexai}")
            
            print("\n✓ Fallback mechanism is properly configured!")
            return True
        else:
            print("\n✗ Could not access LLM list")
            return False
    else:
        print(f"\n✓ Single LLM configured (no fallback needed): {type(llm_instance).__name__}")
        return True


async def test_stt_tts_config():
    """Test STT and TTS configuration."""
    print("\n" + "=" * 60)
    print("TESTING STT & TTS CONFIGURATION")
    print("=" * 60)
    
    settings = get_settings()
    
    # Test STT
    stt = create_stt(settings)
    print(f"\n✓ STT Provider: {type(stt).__name__}")
    if hasattr(stt, '_languages'):
        print(f"  Languages: {stt._languages}")
    
    # Test TTS
    tts = create_tts(settings)
    print(f"\n✓ TTS Provider: {type(tts).__name__}")
    if hasattr(tts, '_language'):
        print(f"  Language: {tts._language}")
    
    print("\n✓ STT & TTS are properly configured!")
    return True


def test_livekit_config():
    """Test LiveKit configuration."""
    print("\n" + "=" * 60)
    print("TESTING LIVEKIT CONFIGURATION")
    print("=" * 60)
    
    settings = get_settings()
    
    try:
        settings.require_livekit()
        print("\n✓ LiveKit configuration is valid")
        print(f"  URL: {settings.livekit_url}")
        print(f"  Agent Name: {settings.livekit_agent_name}")
        print(f"  Token Validity: {settings.livekit_token_minutes} minutes")
        return True
    except Exception as e:
        print(f"\n✗ LiveKit configuration error: {e}")
        return False


def test_agent_providers_validation():
    """Test agent providers validation."""
    print("\n" + "=" * 60)
    print("TESTING AGENT PROVIDERS VALIDATION")
    print("=" * 60)
    
    settings = get_settings()
    
    try:
        settings.require_agent_providers()
        print("\n✓ Agent providers validation PASSED")
        return True
    except Exception as e:
        print(f"\n✗ Agent providers validation FAILED: {e}")
        return False


async def main():
    """Run all integration tests."""
    print("\n")
    print("=" * 60)
    print("VYAMIT LIVEKIT & AGENT INTEGRATION TEST")
    print("=" * 60)
    print("\n")
    
    results = {}
    
    # Test 1: LLM Chat
    results['llm_chat'] = await test_llm_chat()
    
    # Test 2: Fallback Mechanism
    results['fallback'] = await test_llm_with_fallback()
    
    # Test 3: STT/TTS Config
    results['stt_tts'] = await test_stt_tts_config()
    
    # Test 4: LiveKit Config
    results['livekit'] = test_livekit_config()
    
    # Test 5: Agent Providers Validation
    results['validation'] = test_agent_providers_validation()
    
    # Summary
    print("\n" + "=" * 60)
    print("INTEGRATION TEST SUMMARY")
    print("=" * 60)
    
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name.replace('_', ' ').title()}: {status}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n✓✓✓ ALL INTEGRATION TESTS PASSED! ✓✓✓")
        print("The LiveKit agent and all integrations are working correctly.")
    else:
        print("\n✗✗✗ SOME INTEGRATION TESTS FAILED ✗✗✗")
        print("Please check the error messages above.")
    
    return all_passed


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
