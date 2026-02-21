"""Health check endpoint for dictation service."""

from __future__ import annotations

from fastapi import APIRouter

from shared.models import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health():
    """Health check — reports service status."""
    details = {}

    # Check Azure OpenAI connectivity
    try:
        from shared.azure_client import get_azure_openai_client

        client = get_azure_openai_client()
        details["azure_openai"] = "connected" if client else "not_configured"
    except Exception as e:
        details["azure_openai"] = f"error: {e}"

    status = "ok" if details.get("azure_openai") == "connected" else "degraded"
    return HealthResponse(status=status, service="dictation", details=details)
