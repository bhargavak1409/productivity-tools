"""Gateway middleware: CORS, rate limiting, request logging."""

from __future__ import annotations

import os
import time
import uuid

import structlog
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

logger = structlog.get_logger("gateway.middleware")


def setup_cors(app: FastAPI) -> None:
    """Configure CORS for the gateway. Origins read from CORS_ALLOWED_ORIGINS env var."""
    origins_str = os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:3000,http://localhost:3001",
    )
    origins = [o.strip() for o in origins_str.split(",")]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


def setup_rate_limiter(app: FastAPI) -> Limiter:
    """Create and install the rate limiter on the app."""
    limiter = Limiter(key_func=get_remote_address, default_limits=["60/minute"])
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    app.add_middleware(SlowAPIMiddleware)
    return limiter


async def request_logging_middleware(request: Request, call_next) -> Response:
    """Log every request with timing and correlation ID."""
    request_id = str(uuid.uuid4())[:8]
    start = time.monotonic()

    # Bind request context
    structlog.contextvars.bind_contextvars(
        request_id=request_id,
        method=request.method,
        path=str(request.url.path),
    )

    # Add request ID to response headers
    response: Response = await call_next(request)
    duration_ms = round((time.monotonic() - start) * 1000, 2)

    logger.info(
        "request_completed",
        status=response.status_code,
        duration_ms=duration_ms,
    )

    response.headers["X-Request-ID"] = request_id
    structlog.contextvars.unbind_contextvars("request_id", "method", "path")
    return response
