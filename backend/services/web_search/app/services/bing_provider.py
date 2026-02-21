"""Azure Bing Search API provider."""

from __future__ import annotations

import os

import httpx
import structlog

from shared.models import SearchResult

from services.web_search.app.services.provider import SearchProvider

logger = structlog.get_logger("search.bing")


class BingProvider(SearchProvider):
    """Search provider using Azure Bing Search REST API."""

    def __init__(self, endpoint: str = ""):
        self.endpoint = endpoint or "https://api.bing.microsoft.com/v7.0/search"
        self.api_key = os.getenv("BING_SEARCH_API_KEY", "")
        self._client: httpx.AsyncClient | None = None

    def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(30.0),
                limits=httpx.Limits(max_connections=20, max_keepalive_connections=5),
            )
        return self._client

    async def search(self, query: str, count: int = 10) -> tuple[list[SearchResult], int | None]:
        """Search using Azure Bing Search API."""
        client = self._get_client()

        logger.info("bing_search", query=query, count=count)

        response = await client.get(
            self.endpoint,
            params={"q": query, "count": count, "mkt": "en-US"},
            headers={"Ocp-Apim-Subscription-Key": self.api_key},
        )
        response.raise_for_status()
        data = response.json()

        web_pages = data.get("webPages", {})
        total = web_pages.get("totalEstimatedMatches")
        raw_results = web_pages.get("value", [])

        results = [
            SearchResult(
                title=r.get("name", ""),
                url=r.get("url", ""),
                snippet=r.get("snippet", ""),
                date_published=r.get("dateLastCrawled"),
            )
            for r in raw_results
        ]

        logger.info("bing_results", count=len(results), total=total)
        return results, total

    async def health_check(self) -> bool:
        """Check Bing API connectivity with a minimal query."""
        try:
            client = self._get_client()
            response = await client.get(
                self.endpoint,
                params={"q": "test", "count": 1},
                headers={"Ocp-Apim-Subscription-Key": self.api_key},
                timeout=5.0,
            )
            return response.status_code == 200
        except Exception:
            return False

    async def close(self) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None
