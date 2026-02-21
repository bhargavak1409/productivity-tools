"""Shared Pydantic models used across microservices."""

from __future__ import annotations

from pydantic import BaseModel, Field


# --- Health ---

class HealthResponse(BaseModel):
    status: str = Field(description="Service status: ok, degraded, or down")
    service: str = Field(description="Service name")
    version: str = Field(default="0.1.0")
    details: dict = Field(default_factory=dict)


# --- Dictation ---

class TranscribeResponse(BaseModel):
    raw_transcript: str
    cleaned_text: str
    word_count: int = 0
    duration_seconds: float | None = None


class DictionaryEntry(BaseModel):
    term: str = Field(min_length=1, max_length=500)
    replacement: str = Field(min_length=1, max_length=500)


class DictionaryListResponse(BaseModel):
    entries: list[DictionaryEntry]
    count: int


# --- Search ---

class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    provider: str = Field(default="bing", pattern="^(bing|brave)$")
    count: int = Field(default=10, ge=1, le=50)


class SearchResult(BaseModel):
    title: str
    url: str
    snippet: str
    date_published: str | None = None


class SearchResponse(BaseModel):
    provider: str
    query: str
    results: list[SearchResult]
    total_estimated: int | None = None


# --- SSE Events ---

class SSEEvent(BaseModel):
    type: str  # "transcript", "cleanup", "error"
    delta: str = ""
    text: str = ""
    done: bool = False
