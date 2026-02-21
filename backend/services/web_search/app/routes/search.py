"""Search endpoint — routes queries to Bing or Brave provider."""

from __future__ import annotations

import structlog
from fastapi import APIRouter, HTTPException

from shared.config import get_config
from shared.models import SearchRequest, SearchResponse

logger = structlog.get_logger("search.routes")

from services.web_search.app.services.bing_provider import BingProvider
from services.web_search.app.services.brave_provider import BraveProvider
from services.web_search.app.services.provider import SearchProvider

router = APIRouter()

# Provider instances (created on first use)
_providers: dict[str, SearchProvider] = {}


def _get_provider(name: str) -> SearchProvider:
    """Get or create a search provider by name."""
    if name not in _providers:
        config = get_config()
        if name == "bing":
            _providers[name] = BingProvider(endpoint=config.search.bing.endpoint)
        elif name == "brave":
            _providers[name] = BraveProvider(endpoint=config.search.brave.endpoint)
        else:
            raise ValueError(f"Unknown provider: {name}")
    return _providers[name]


@router.post("/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    """Execute a web search using the selected provider (Bing or Brave)."""
    try:
        provider = _get_provider(request.provider)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown search provider: {request.provider}. Use 'bing' or 'brave'.",
        )

    try:
        results, total = await provider.search(
            query=request.query,
            count=request.count,
        )
    except Exception as e:
        logger.error("search_provider_error", error=str(e), provider=request.provider)
        raise HTTPException(
            status_code=502,
            detail=f"Search provider '{request.provider}' encountered an error",
        )

    return SearchResponse(
        provider=request.provider,
        query=request.query,
        results=results,
        total_estimated=total,
    )
