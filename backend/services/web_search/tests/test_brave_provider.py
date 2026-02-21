"""Tests for Brave search provider."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from services.web_search.app.services.brave_provider import BraveProvider


@pytest.fixture
def brave_provider():
    return BraveProvider(endpoint="https://api.search.brave.com/res/v1/web/search")


@pytest.mark.asyncio
async def test_brave_search_parses_results(brave_provider):
    """Test that Brave API response is correctly parsed."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {
        "web": {
            "results": [
                {
                    "title": "Brave Result",
                    "url": "https://brave.com",
                    "description": "Found via Brave",
                    "page_age": "2025-02-01",
                },
                {
                    "title": "Second Result",
                    "url": "https://example.com",
                    "description": "Another result",
                },
            ]
        }
    }

    mock_client = AsyncMock()
    mock_client.get = AsyncMock(return_value=mock_response)
    brave_provider._client = mock_client

    results, total = await brave_provider.search("test query", count=10)

    assert len(results) == 2
    assert total is None  # Brave doesn't provide total estimate
    assert results[0].title == "Brave Result"
    assert results[0].snippet == "Found via Brave"
    assert results[0].date_published == "2025-02-01"


@pytest.mark.asyncio
async def test_brave_search_sends_correct_headers(brave_provider):
    """Test that Brave API is called with subscription token header."""
    brave_provider.api_key = "brave-key"

    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {"web": {"results": []}}

    mock_client = AsyncMock()
    mock_client.get = AsyncMock(return_value=mock_response)
    brave_provider._client = mock_client

    await brave_provider.search("test")

    call_kwargs = mock_client.get.call_args
    assert call_kwargs.kwargs["headers"]["X-Subscription-Token"] == "brave-key"
    assert call_kwargs.kwargs["headers"]["Accept"] == "application/json"


@pytest.mark.asyncio
async def test_brave_search_empty_results(brave_provider):
    """Test handling of empty results."""
    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {}

    mock_client = AsyncMock()
    mock_client.get = AsyncMock(return_value=mock_response)
    brave_provider._client = mock_client

    results, total = await brave_provider.search("empty")

    assert results == []
    assert total is None


@pytest.mark.asyncio
async def test_brave_health_check_success(brave_provider):
    """Test health check when API is reachable."""
    mock_response = MagicMock()
    mock_response.status_code = 200

    mock_client = AsyncMock()
    mock_client.get = AsyncMock(return_value=mock_response)
    brave_provider._client = mock_client

    assert await brave_provider.health_check() is True


@pytest.mark.asyncio
async def test_brave_health_check_failure(brave_provider):
    """Test health check when API is unreachable."""
    mock_client = AsyncMock()
    mock_client.get = AsyncMock(side_effect=Exception("timeout"))
    brave_provider._client = mock_client

    assert await brave_provider.health_check() is False
