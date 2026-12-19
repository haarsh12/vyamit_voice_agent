"""Small, provider-specific Vertex Gemini client factory.

The application uses the supported Google Gen AI SDK directly.  It deliberately
does not introduce a generic agent framework for one structured extraction
call, which keeps configuration, latency, and provider failure modes explicit.
"""

from __future__ import annotations

from google.genai import Client
from google.genai.types import HttpOptions

from app.config.settings import Settings
from app.retrieval.vertex import load_vertex_authentication


def create_vertex_gemini_client(settings: Settings) -> Client:
    """Create a Gemini client - tries Vertex AI first, falls back to free API.
    
    Priority:
    1. Vertex AI with service account (if configured)
    2. Free Gemini API key (if set in GOOGLE_API_KEY)
    """

    # Try Vertex AI first
    if settings.google_application_credentials and settings.google_cloud_project:
        try:
            auth = load_vertex_authentication(settings)
            return Client(
                vertexai=True,
                project=auth.project_id,
                location="global",  # Gemini 3.x models on global endpoint
                credentials=auth.credentials,
                http_options=HttpOptions(api_version="v1"),
            )
        except Exception:
            pass  # Fall through to API key
    
    # Fallback to free Gemini API
    if settings.google_api_key:
        return Client(api_key=settings.google_api_key.get_secret_value())
    
    # Last resort: try with environment variable
    return Client()  # Will use GOOGLE_API_KEY from environment
