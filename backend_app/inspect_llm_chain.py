"""Inspect the actual LLM chain configuration."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.config.settings import get_settings
from app.agent.providers import create_llm


def main():
    print("\n" + "="*70)
    print("LLM CHAIN INSPECTION")
    print("="*70 + "\n")
    
    settings = get_settings()
    llm_instance = create_llm(settings)
    
    print(f"LLM Instance Type: {type(llm_instance).__name__}\n")
    
    # Try to access the internal LLM list
    llm_list = None
    if hasattr(llm_instance, '_llms'):
        llm_list = llm_instance._llms
    elif hasattr(llm_instance, 'llm'):
        llm_list = llm_instance.llm
    
    if llm_list:
        print(f"Found {len(llm_list)} LLMs in fallback chain:\n")
        
        for idx, model in enumerate(llm_list):
            priority = ["PRIMARY", "SECONDARY", "TERTIARY"][min(idx, 2)]
            print(f"[{idx + 1}] {priority}")
            print(f"    Class: {type(model).__module__}.{type(model).__name__}")
            
            # Try to extract detailed info
            attrs_to_check = [
                '_model', 'model',
                '_vertexai', 'vertexai',
                '_api_key',
                '_project', 'project',
                '_temperature', 'temperature',
                '_max_output_tokens', 'max_output_tokens',
            ]
            
            details = {}
            for attr in attrs_to_check:
                if hasattr(model, attr):
                    value = getattr(model, attr)
                    # Hide API key
                    if 'api_key' in attr.lower() and value:
                        value = f"{str(value)[:20]}..." if len(str(value)) > 20 else "[SET]"
                    details[attr] = value
            
            if details:
                print("    Configuration:")
                for key, value in details.items():
                    print(f"      {key}: {value}")
            
            # Determine the type
            if hasattr(model, '_vertexai') and model._vertexai:
                print("    >> VERTEX AI - Streaming optimized")
            elif hasattr(model, '_api_key') and model._api_key:
                print("    >> GEMINI API - Free tier fallback")
            elif type(model).__name__ == 'LocalAvailabilityLLM':
                print("    >> LOCAL FALLBACK - Offline response")
            
            print()
    else:
        print("Could not access LLM chain (private attribute)")
    
    # Show the timeout configuration
    if hasattr(llm_instance, '_attempt_timeout'):
        print(f"Attempt Timeout: {llm_instance._attempt_timeout} seconds")
    if hasattr(llm_instance, '_max_retry_per_llm'):
        print(f"Max Retry Per LLM: {llm_instance._max_retry_per_llm}")
    
    print("\n" + "="*70)
    print("STREAMING VOICE OPTIMIZATION")
    print("="*70)
    print("\nVertex AI advantages for streaming:")
    print("  - Native streaming support")
    print("  - Lower latency for voice")
    print("  - Better function calling")
    print("  - More reliable for long conversations")
    print("\nGemini API characteristics:")
    print("  - May have higher latency")
    print("  - Good for fallback scenarios")
    print("  - Free tier limitations")
    print("  - Best for backup only")
    
    print("\n" + "="*70)


if __name__ == "__main__":
    main()
