"""AI Dictation microservice — Whisper STT + GPT-4o-mini cleanup."""

from __future__ import annotations

from fastapi import FastAPI

from shared.logging import setup_logging

from services.dictation.app.routes.dictionary import router as dictionary_router
from services.dictation.app.routes.health import router as health_router
from services.dictation.app.routes.transcribe import router as transcribe_router

setup_logging("dictation")

app = FastAPI(title="AI Dictation Service", version="0.1.0")

app.include_router(health_router)
app.include_router(transcribe_router)
app.include_router(dictionary_router)
