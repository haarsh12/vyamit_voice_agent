"""LiveKit provider factories optimized for low latency realtime voice."""

from __future__ import annotations

from google.genai.types import HttpOptions
from livekit.agents import llm
from livekit.plugins import google

from app.agent.fallback_llm import FallbackResponseCallback, LocalAvailabilityLLM
from app.config.settings import Settings
from app.retrieval.vertex import load_vertex_authentication


def create_stt(settings: Settings) -> google.STT:
    """Create streaming Google Cloud STT with multilingual support and code-switching."""
    
    keywords = [(term, 5.0) for term in settings.keyterms] if settings.keyterms else None
    
    return google.STT(
        languages=settings.stt_languages,
        model=settings.google_stt_model,
        project=settings.google_cloud_project,
        location="global",  # STT v1 latest_long requires global endpoint
        credentials_file=str(settings.google_credentials_path),
        spoken_punctuation=True,
        keywords=keywords,
    )


def create_llm(
    settings: Settings,
    *,
    on_fallback_response: FallbackResponseCallback | None = None,
) -> llm.FallbackAdapter:
    """Create Gemini with Vertex AI primary and AI Studio fallback.
    
    Priority order:
    1. Vertex AI (best for streaming voice, function calling)
    2. Google AI Studio API (fallback with free API key)
    3. Local availability response (offline fallback)
    """

    # Build the LLM chain based on what's enabled
    llm_chain = []
    
    # PRIMARY: Vertex AI (best for streaming and function calling)
    if settings.livekit_cloud_llm_enabled:
        try:
            authentication = load_vertex_authentication(settings)
            primary_llm = google.LLM(
                model=settings.vertex_gemini_model,
                vertexai=True,
                project=authentication.project_id,
                location="global",  # Gemini 3.x models only available on global endpoint
                credentials=authentication.credentials,
                temperature=settings.gemini_temperature,
                http_options=HttpOptions(api_version="v1"),
                # Streaming configuration for faster perceived response time
                max_output_tokens=512,  # Increased for complex function calls
                top_p=0.95,
                top_k=40,
            )
            llm_chain.append(primary_llm)
        except Exception as e:
            print(f"Warning: Could not create Vertex AI LLM: {e}")
    
    # SECONDARY: Google AI Studio API (free tier fallback)
    if settings.livekit_ai_studio_enabled and settings.google_api_key:
        try:
            api_key = settings.google_api_key.get_secret_value().strip()
            if api_key:
                studio_llm = google.LLM(
                    model=settings.gemini_api_model,
                    api_key=api_key,
                    vertexai=False,
                    temperature=settings.gemini_temperature,
                    max_output_tokens=512,
                    top_p=0.95,
                    top_k=40,
                )
                llm_chain.append(studio_llm)
        except Exception as e:
            print(f"Warning: Could not create AI Studio LLM: {e}")
    
    # TERTIARY: Local availability response (always last)
    llm_chain.append(LocalAvailabilityLLM(on_response=on_fallback_response))
    
    # Return fallback adapter with all configured LLMs
    return llm.FallbackAdapter(
        llm=llm_chain,
        attempt_timeout=12.0,  # 12 seconds for Vertex AI streaming
        max_retry_per_llm=0,  # Don't retry same LLM, move to next
    )


def create_tts(settings: Settings) -> google.TTS:
    """Create Google Cloud TTS with the server's service-account credentials."""

    return google.TTS(
        language=settings.google_tts_language,
        model_name=settings.google_tts_model,
        voice_name=settings.google_tts_voice_name,
        location=settings.google_cloud_location,
        credentials_file=str(settings.google_credentials_path),
        speaking_rate=settings.google_tts_speaking_rate,
    )
