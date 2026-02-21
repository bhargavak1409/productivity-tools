"""Shared fixtures for web search service tests."""

from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

# Pre-import modules so patch() can resolve their paths
import services.web_search.app.routes.search  # noqa: F401


@pytest.fixture
def mock_config():
    """Create a mock config."""
    config = MagicMock()
    config.search.bing.endpoint = "https://api.bing.microsoft.com/v7.0/search"
    config.search.brave.endpoint = "https://api.search.brave.com/res/v1/web/search"
    return config


@pytest.fixture
def test_app(mock_config):
    """Create a test FastAPI client with mocked dependencies."""
    with patch("services.web_search.app.routes.search._providers", {}):
        with patch("shared.config.get_config", return_value=mock_config):
            from services.web_search.app.main import app

            yield TestClient(app)
