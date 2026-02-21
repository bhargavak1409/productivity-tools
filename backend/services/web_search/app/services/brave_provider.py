"""Brave Search API provider."""

from __future__ import annotations

import os

import httpx
import structlog

from shared.models import SearchResult

from services.web_search.app.services.provider import SearchProvider

logger = structlog.get_logger("search.brave")


class BraveProvider(SearchProvider):
    """Search provider using Brave Search REST API."""

    def __init__(self, endpoint: str = ""):
        self.endpoint = endpoint or "https://api.search.brave.com/res/v1/web/search"
        self.api_key = os.getenv("BRAVE_SEARCH_API_KEY", "")
        self._client: httpx.AsyncClient | None = None

    def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(30.0),
                limits=httpx.Limits(max_connections=20, max_keepalive_connections=5),
            )
        return self._client

    async def search(self, query: str, count: int = 10) -> tuple[list[SearchResult], int | None]:
        """Search using Brave Search API."""
        client = self._get_client()

        logger.info("brave_search", query=query, count=count)

        response = await client.get(
            self.endpoint,
            params={"q": query, "count": count},
            headers={
                "X-Subscription-Token": self.api_key,
                "Accept": "application/json",
            },
        )
        response.raise_for_status()
        data = response.json()

        web = data.get("web", {})
        raw_results = web.get("results", [])

        results = [
            SearchResult(
                title=r.get("title", ""),
                url=r.get("url", ""),
                snippet=r.get("description", ""),
                date_published=r.get("page_age"),
            )
            for r in raw_results
        ]

        logger.info("brave_results", count=len(results))
        return results, None  # Brave doesn't provide total estimate

    async def health_check(self) -> bool:
        """Check Brave API connectivity with a minimal query."""
        try:
            client = self._get_client()
            response = await client.get(
                self.endpoint,
                params={"q": "test", "count": 1},
                headers={
                    "X-Subscription-Token": self.api_key,
                    "Accept": "application/json",
                },
                timeout=5.0,
            )
            return response.status_code == 200
        except Exception:
            return False

    async def close(self) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None
