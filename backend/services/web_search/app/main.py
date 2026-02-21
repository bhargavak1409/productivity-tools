"""Web Search microservice — Bing & Brave search providers."""

from __future__ import annotations

from fastapi import FastAPI

from shared.logging import setup_logging

from services.web_search.app.routes.health import router as health_router
from services.web_search.app.routes.search import router as search_router

setup_logging("web_search")

app = FastAPI(title="Web Search Service", version="0.1.0")

app.include_router(health_router)
app.include_router(search_router)
