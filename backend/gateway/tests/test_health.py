"""Tests for gateway health endpoint."""

from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest
from fastapi.testclient import TestClient

from gateway.app.main import app
from gateway.app.registry import ServiceEntry


@pytest.fixture
def client():
    return TestClient(app)


def test_health_all_services_ok(client):
    """Test health check when all services are healthy."""
    mock_services = [
        ServiceEntry("dictation", "/api/dictation", "http://localhost:8010", "/health"),
        ServiceEntry("search", "/api/search", "http://localhost:8020", "/health"),
    ]

    mock_response = MagicMock()
    mock_response.status_code = 200

    with (
        patch("gateway.app.main.registry") as mock_registry,
        patch("gateway.app.main.get_http_client") as mock_http,
    ):
        mock_registry.all_services.return_value = mock_services

        mock_client = AsyncMock()
        mock_client.get = AsyncMock(return_value=mock_response)
        mock_http.return_value = mock_client

        response = client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "gateway"


def test_health_no_services(client):
    """Test health check with no registered services."""
    with patch("gateway.app.main.registry") as mock_registry:
        mock_registry.all_services.return_value = []
        response = client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
