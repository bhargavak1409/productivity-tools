"""API Gateway — reverse proxy to microservices."""

from __future__ import annotations

import httpx
from fastapi import FastAPI, Request, Response

from shared.logging import setup_logging
from shared.models import HealthResponse

from gateway.app.middleware import (
    request_logging_middleware,
    setup_cors,
    setup_rate_limiter,
)
from gateway.app.proxy import close_http_client, get_http_client, proxy_request
from gateway.app.registry import Registry

setup_logging("gateway")

app = FastAPI(title="AI Workspace Gateway", version="0.1.0")

# Middleware
setup_cors(app)
setup_rate_limiter(app)
app.middleware("http")(request_logging_middleware)

# Service registry
registry = Registry()


@app.on_event("shutdown")
async def shutdown():
    await close_http_client()


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Aggregated health check across all registered services."""
    details = {}
    client = get_http_client()

    for svc in registry.all_services():
        try:
            resp = await client.get(
                f"{svc.target}{svc.health_path}",
                timeout=5.0,
            )
            details[svc.name] = "ok" if resp.status_code == 200 else "degraded"
        except (httpx.ConnectError, httpx.TimeoutException):
            details[svc.name] = "unreachable"

    overall = "ok" if all(v == "ok" for v in details.values()) else "degraded"
    if all(v == "unreachable" for v in details.values()) and details:
        overall = "down"

    return HealthResponse(status=overall, service="gateway", details=details)


@app.api_route(
    "/api/{path:path}",
    methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
)
async def proxy_all(request: Request) -> Response:
    """Proxy all /api/* requests to the appropriate microservice."""
    return await proxy_request(request, registry)
