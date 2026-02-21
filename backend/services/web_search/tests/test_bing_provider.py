"""Tests for Bing search provider."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from services.web_search.app.services.bing_provider import BingProvider


@pytest.fixture
def bing_provider():
    return BingProvider(endpoint="https://api.bing.microsoft.com/v7.0/search")


@pytest.mark.asyncio
async def test_bing_search_parses_results(bing_provider):
    """Test that Bing API response is correctly parsed."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {
        "webPages": {
            "totalEstimatedMatches": 1500,
            "value": [
                {
                    "name": "Test Result",
                    "url": "https://example.com",
                    "snippet": "This is a test snippet",
                    "dateLastCrawled": "2025-01-15",
                },
                {
                    "name": "Another Result",
                    "url": "https://example.org",
                    "snippet": "Another snippet",
                },
            ],
        }
    }

    mock_client = AsyncMock()
    mock_client.get = AsyncMock(return_value=mock_response)
    bing_provider._client = mock_client

    results, total = await bing_provider.search("test query", count=10)

    assert len(results) == 2
    assert total == 1500
    assert results[0].title == "Test Result"
    assert results[0].url == "https://example.com"
    assert results[0].snippet == "This is a test snippet"
    assert results[1].date_published is None


@pytest.mark.asyncio
async def test_bing_search_sends_correct_headers(bing_provider):
    """Test that Bing API is called with subscription key header."""
    bing_provider.api_key = "test-key"

    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {"webPages": {"value": []}}

    mock_client = AsyncMock()
    mock_client.get = AsyncMock(return_value=mock_response)
    bing_provider._client = mock_client

    await bing_provider.search("test")

    call_kwargs = mock_client.get.call_args
    assert call_kwargs.kwargs["headers"]["Ocp-Apim-Subscription-Key"] == "test-key"


@pytest.mark.asyncio
async def test_bing_search_empty_results(bing_provider):
    """Test handling of empty results."""
    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {}

    mock_client = AsyncMock()
    mock_client.get = AsyncMock(return_value=mock_response)
    bing_provider._client = mock_client

    results, total = await bing_provider.search("no results")

    assert results == []
    assert total is None


@pytest.mark.asyncio
async def test_bing_health_check_success(bing_provider):
    """Test health check when API is reachable."""
    mock_response = MagicMock()
    mock_response.status_code = 200

    mock_client = AsyncMock()
    mock_client.get = AsyncMock(return_value=mock_response)
    bing_provider._client = mock_client

    result = await bing_provider.health_check()
    assert result is True


@pytest.mark.asyncio
async def test_bing_health_check_failure(bing_provider):
    """Test health check when API is unreachable."""
    mock_client = AsyncMock()
    mock_client.get = AsyncMock(side_effect=Exception("Connection refused"))
    bing_provider._client = mock_client

    result = await bing_provider.health_check()
    assert result is False
