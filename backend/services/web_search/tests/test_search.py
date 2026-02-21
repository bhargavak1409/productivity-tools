"""Tests for the search endpoint."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from shared.models import SearchResult


def test_search_endpoint_returns_results(test_app, mock_config):
    """Test POST /search returns search results."""
    mock_provider = AsyncMock()
    mock_provider.search = AsyncMock(
        return_value=(
            [
                SearchResult(
                    title="Test",
                    url="https://example.com",
                    snippet="A test result",
                    date_published=None,
                )
            ],
            100,
        )
    )

    with (
        patch("services.web_search.app.routes.search._get_provider", return_value=mock_provider),
        patch("shared.config.get_config", return_value=mock_config),
    ):
        response = test_app.post(
            "/search",
            json={"query": "test", "provider": "bing", "count": 5},
        )

    assert response.status_code == 200
    data = response.json()
    assert data["provider"] == "bing"
    assert data["query"] == "test"
    assert len(data["results"]) == 1
    assert data["total_estimated"] == 100


def test_search_rejects_invalid_provider(test_app, mock_config):
    """Test that invalid provider returns 422 (validation error)."""
    with patch("shared.config.get_config", return_value=mock_config):
        response = test_app.post(
            "/search",
            json={"query": "test", "provider": "google", "count": 5},
        )

    assert response.status_code == 422  # Pydantic validation error


def test_search_rejects_empty_query(test_app, mock_config):
    """Test that empty query returns validation error."""
    with patch("shared.config.get_config", return_value=mock_config):
        response = test_app.post(
            "/search",
            json={"query": "", "provider": "bing"},
        )

    assert response.status_code == 422


def test_search_uses_default_provider(test_app, mock_config):
    """Test that default provider is bing."""
    mock_provider = AsyncMock()
    mock_provider.search = AsyncMock(return_value=([], None))

    with (
        patch("services.web_search.app.routes.search._get_provider", return_value=mock_provider),
        patch("shared.config.get_config", return_value=mock_config),
    ):
        response = test_app.post(
            "/search",
            json={"query": "test"},
        )

    assert response.status_code == 200
    assert response.json()["provider"] == "bing"
