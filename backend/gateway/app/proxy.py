"""Async reverse proxy using httpx — streams requests to backend microservices."""

from __future__ import annotations

from collections.abc import AsyncGenerator

import httpx
from fastapi import Request, Response
from fastapi.responses import StreamingResponse

from gateway.app.registry import Registry

# Shared async HTTP client with connection pooling
_http_client: httpx.AsyncClient | None = None


def get_http_client() -> httpx.AsyncClient:
    """Get or create a shared httpx.AsyncClient with connection pooling."""
    global _http_client
    if _http_client is None:
        _http_client = httpx.AsyncClient(
            timeout=httpx.Timeout(60.0, connect=10.0),
            limits=httpx.Limits(
                max_connections=100,
                max_keepalive_connections=20,
            ),
            follow_redirects=True,
        )
    return _http_client


async def close_http_client() -> None:
    """Close the shared HTTP client on shutdown."""
    global _http_client
    if _http_client is not None:
        await _http_client.aclose()
        _http_client = None


async def _stream_sse_response(
    client: httpx.AsyncClient,
    method: str,
    url: str,
    headers: dict,
    content: bytes,
) -> AsyncGenerator[bytes, None]:
    """Stream an SSE response from a backend service, keeping the connection alive."""
    async with client.stream(
        method=method,
        url=url,
        headers=headers,
        content=content,
    ) as response:
        async for chunk in response.aiter_bytes():
            yield chunk


async def proxy_request(request: Request, registry: Registry) -> Response:
    """
    Proxy an incoming request to the appropriate backend service.

    Streams both the request body and response body to handle
    large audio uploads and SSE responses without buffering.
    """
    result = registry.find_service(request.url.path)
    if result is None:
        return Response(
            content='{"error": "No service found for this path"}',
            status_code=404,
            media_type="application/json",
        )

    service, remaining_path = result

    # Build target URL
    target_url = f"{service.target}{remaining_path}"
    if request.url.query:
        target_url += f"?{request.url.query}"

    # Forward headers (exclude host)
    headers = dict(request.headers)
    headers.pop("host", None)

    client = get_http_client()

    # Read the request body for forwarding
    body = await request.body()

    # Check Accept header to decide if we should stream
    accept = request.headers.get("accept", "")
    wants_sse = "text/event-stream" in accept

    if wants_sse:
        # Use streaming proxy for SSE — keeps httpx connection open
        try:
            return StreamingResponse(
                content=_stream_sse_response(client, request.method, target_url, headers, body),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                },
            )
        except httpx.ConnectError:
            return Response(
                content=f'{{"error": "Service {service.name} is unreachable"}}',
                status_code=502,
                media_type="application/json",
            )

    # Non-streaming: standard request/response
    try:
        response = await client.request(
            method=request.method,
            url=target_url,
            headers=headers,
            content=body,
        )
    except httpx.ConnectError:
        return Response(
            content=f'{{"error": "Service {service.name} is unreachable"}}',
            status_code=502,
            media_type="application/json",
        )
    except httpx.TimeoutException:
        return Response(
            content=f'{{"error": "Request to {service.name} timed out"}}',
            status_code=504,
            media_type="application/json",
        )

    # Check if response is SSE even without Accept header hint
    content_type = response.headers.get("content-type", "")
    if "text/event-stream" in content_type:
        return StreamingResponse(
            content=response.aiter_bytes(),
            status_code=response.status_code,
            media_type="text/event-stream",
        )

    # Standard response
    return Response(
        content=response.content,
        status_code=response.status_code,
        headers=dict(response.headers),
        media_type=content_type or "application/json",
    )
