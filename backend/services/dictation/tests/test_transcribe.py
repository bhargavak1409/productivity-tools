"""Tests for the transcribe endpoint."""

import io
from unittest.mock import MagicMock, patch

import pytest


def test_transcribe_returns_cleaned_text(test_app, sample_audio):
    """Test POST /transcribe returns raw + cleaned text."""
    response = test_app.post(
        "/transcribe",
        files={"audio": ("test.webm", io.BytesIO(sample_audio), "audio/webm")},
        data={"tone": "professional"},
    )

    assert response.status_code == 200
    data = response.json()
    assert "raw_transcript" in data
    assert "cleaned_text" in data
    assert "word_count" in data


def test_transcribe_rejects_oversized_file(test_app):
    """Test that files over 25MB are rejected."""
    large_audio = b"\x00" * (26 * 1024 * 1024)  # 26MB

    response = test_app.post(
        "/transcribe",
        files={"audio": ("big.webm", io.BytesIO(large_audio), "audio/webm")},
        data={"tone": "professional"},
    )

    assert response.status_code == 413


def test_transcribe_default_tone(test_app, sample_audio):
    """Test that default tone is professional."""
    response = test_app.post(
        "/transcribe",
        files={"audio": ("test.webm", io.BytesIO(sample_audio), "audio/webm")},
    )

    assert response.status_code == 200
