"""Tests for the configured LiveKit voice-agent provider stack."""

import pytest
from pydantic import ValidationError

from app.agent.providers import create_llm, create_stt, create_tts
from app.config.settings import Settings, get_settings


def test_stt_provider_is_google():
    """Verify Google Cloud STT is properly configured."""
    settings = get_settings()
    stt = create_stt(settings)

    assert stt is not None
    assert "google" in str(type(stt)).lower()
    assert settings.google_stt_model == "latest_long"


def test_tts_provider_is_google():
    """Verify TTS is configured to use Google Cloud TTS."""
    settings = get_settings()
    tts = create_tts(settings)
    assert tts is not None
    assert "google" in str(type(tts)).lower()


def test_tts_model_must_support_streaming():
    """Prevent deploying a Gemini TTS model to LiveKit's streaming pipeline."""
    with pytest.raises(ValidationError, match="chirp_3"):
        Settings(_env_file=None, google_tts_model="gemini-2.5-flash-tts")

    settings = Settings(_env_file=None, google_tts_model="chirp_3")
    assert settings.google_tts_model == "chirp_3"


def test_llm_is_google_gemini():
    """Verify LLM uses Google Vertex AI Gemini."""
    settings = get_settings()
    llm = create_llm(settings)
    assert llm is not None
    assert "google" in str(type(llm)).lower()


def test_required_environment_variables_are_set():
    """Verify all required environment variables for voice agent are configured."""
    settings = get_settings()
    
    # Google Cloud credentials serve STT, TTS, and Vertex Gemini LLM
    assert settings.google_application_credentials is not None, "GOOGLE_APPLICATION_CREDENTIALS must be set"
    assert settings.google_credentials_path.is_file(), "Google credentials file must exist"
    assert settings.google_cloud_project != "", "GOOGLE_CLOUD_PROJECT must be set"
    assert settings.google_stt_model == "latest_long"
    assert settings.vertex_gemini_model != "", "VERTEX_GEMINI_MODEL must be set"
    
    # Google TTS configuration
    assert settings.google_tts_language != "", "GOOGLE_TTS_LANGUAGE must be set"
    assert settings.google_tts_model != "", "GOOGLE_TTS_MODEL must be set"
    
    # LiveKit
    assert settings.livekit_url != "", "LIVEKIT_URL must be set"
    assert settings.livekit_api_key is not None, "LIVEKIT_API_KEY must be set"
    assert settings.livekit_api_secret is not None, "LIVEKIT_API_SECRET must be set"

def test_agent_configuration_passes_runtime_validation():
    """Verify the agent configuration passes all runtime validation checks."""
    get_settings().require_agent_providers()
