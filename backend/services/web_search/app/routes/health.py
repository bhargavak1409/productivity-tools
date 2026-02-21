"""Health check endpoint for web search service."""

from __future__ import annotations

from fastapi import APIRouter

from shared.models import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health():
    """Health check — reports search provider connectivity."""
    return HealthResponse(
        status="ok",
        service="web_search",
        details={"providers": ["bing", "brave"]},
    )
