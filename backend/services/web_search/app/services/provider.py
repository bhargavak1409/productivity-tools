"""Abstract search provider interface."""

from __future__ import annotations

from abc import ABC, abstractmethod

from shared.models import SearchResult


class SearchProvider(ABC):
    """Base class for search providers (Bing, Brave, etc.)."""

    @abstractmethod
    async def search(self, query: str, count: int = 10) -> tuple[list[SearchResult], int | None]:
        """
        Execute a search query.

        Args:
            query: The search query string.
            count: Number of results to return.

        Returns:
            Tuple of (results list, estimated total count or None).
        """
        ...

    @abstractmethod
    async def health_check(self) -> bool:
        """Check if the provider is reachable."""
        ...

    @abstractmethod
    async def close(self) -> None:
        """Clean up resources."""
        ...
