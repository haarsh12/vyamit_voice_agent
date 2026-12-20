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
    """Create Gemini with a local status response if Google rejects generation."""

    if not settings.livekit_cloud_llm_enabled:
        return llm.FallbackAdapter(
            llm=[LocalAvailabilityLLM(on_response=on_fallback_response)],
            max_retry_per_llm=0,
        )
    
    authentication = load_vertex_authentication(settings)
    primary_llm = google.LLM(
        model=settings.vertex_gemini_model,
        vertexai=True,
        project=authentication.project_id,
        location="global",  # Gemini 3.x models only available on global endpoint
        credentials=authentication.credentials,
        temperature=0.3,  # Slightly higher for better function call generation
        http_options=HttpOptions(api_version="v1"),
        # Streaming configuration for faster perceived response time
        max_output_tokens=512,  # Increased for complex function calls
        top_p=0.95,
        top_k=40,
    )
    # Gemini may be configured while the underlying Google project is still
    # ineligible for generation. Switch immediately after a non-retryable
    # provider error so a caller is never left silently in "Listening".
    return llm.FallbackAdapter(
        llm=[primary_llm, LocalAvailabilityLLM(on_response=on_fallback_response)],
        attempt_timeout=5.0,
        max_retry_per_llm=0,
    )


def create_tts(settings: Settings) -> google.TTS:
    """Create Google Cloud TTS with the server's service-account credentials."""

    return google.TTS(
        language=settings.google_tts_language,
        model_name=settings.google_tts_model,
        location=settings.google_cloud_location,
        credentials_file=str(settings.google_credentials_path),
        speaking_rate=settings.google_tts_speaking_rate,
    )
