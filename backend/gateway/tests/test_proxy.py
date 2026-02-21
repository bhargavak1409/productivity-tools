"""Tests for reverse proxy functionality."""

from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from gateway.app.proxy import proxy_request
from gateway.app.registry import Registry, ServiceEntry


def _make_registry() -> Registry:
    return Registry(
        services=[
            ServiceEntry(
                name="dictation",
                prefix="/api/dictation",
                target="http://localhost:8010",
                health_path="/health",
            ),
        ]
    )


def _make_request(path: str = "/api/dictation/transcribe", method: str = "POST") -> MagicMock:
    """Create a mock FastAPI Request."""
    request = MagicMock()
    request.url.path = path
    request.url.query = ""
    request.method = method
    request.headers = {"content-type": "application/json"}
    request.body = AsyncMock(return_value=b'{"test": true}')
    return request


@pytest.mark.asyncio
async def test_proxy_routes_to_correct_service():
    """Test that requests are proxied to the correct service URL."""
    registry = _make_registry()
    request = _make_request()

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.content = b'{"result": "ok"}'
    mock_response.headers = {"content-type": "application/json"}

    with patch("gateway.app.proxy.get_http_client") as mock_client:
        client_instance = AsyncMock()
        client_instance.request = AsyncMock(return_value=mock_response)
        mock_client.return_value = client_instance

        response = await proxy_request(request, registry)

    assert response.status_code == 200
    client_instance.request.assert_called_once()
    call_kwargs = client_instance.request.call_args
    assert call_kwargs.kwargs["url"] == "http://localhost:8010/transcribe"


@pytest.mark.asyncio
async def test_proxy_returns_404_for_unknown_service():
    """Test that unknown paths return 404."""
    registry = _make_registry()
    request = _make_request(path="/api/unknown/endpoint")

    response = await proxy_request(request, registry)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_proxy_handles_connect_error():
    """Test that ConnectError returns 502."""
    registry = _make_registry()
    request = _make_request()

    with patch("gateway.app.proxy.get_http_client") as mock_client:
        client_instance = AsyncMock()
        client_instance.request = AsyncMock(side_effect=httpx.ConnectError("Connection refused"))
        mock_client.return_value = client_instance

        response = await proxy_request(request, registry)

    assert response.status_code == 502


@pytest.mark.asyncio
async def test_proxy_handles_timeout():
    """Test that TimeoutException returns 504."""
    registry = _make_registry()
    request = _make_request()

    with patch("gateway.app.proxy.get_http_client") as mock_client:
        client_instance = AsyncMock()
        client_instance.request = AsyncMock(side_effect=httpx.TimeoutException("Timeout"))
        mock_client.return_value = client_instance

        response = await proxy_request(request, registry)

    assert response.status_code == 504


@pytest.mark.asyncio
async def test_proxy_passes_query_params():
    """Test that query parameters are forwarded."""
    registry = _make_registry()
    request = _make_request()
    request.url.query = "format=json"

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.content = b"{}"
    mock_response.headers = {"content-type": "application/json"}

    with patch("gateway.app.proxy.get_http_client") as mock_client:
        client_instance = AsyncMock()
        client_instance.request = AsyncMock(return_value=mock_response)
        mock_client.return_value = client_instance

        await proxy_request(request, registry)

    call_kwargs = client_instance.request.call_args
    assert "?format=json" in call_kwargs.kwargs["url"]
