"""Shared fixtures for dictation service tests."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient

# Pre-import modules so patch() can resolve their paths
import services.dictation.app.services.personal_dictionary  # noqa: F401
import services.dictation.app.services.speech_to_text  # noqa: F401
import services.dictation.app.services.llm_cleanup  # noqa: F401


@pytest.fixture
def mock_azure_client():
    """Create a mock AsyncAzureOpenAI client."""
    client = MagicMock()

    # Mock Whisper transcription (async)
    client.audio.transcriptions.create = AsyncMock(
        return_value="Hello world this is a test recording"
    )

    # Mock chat completion (non-streaming, async)
    mock_choice = MagicMock()
    mock_choice.message.content = "Hello world. This is a test recording."
    mock_completion = MagicMock()
    mock_completion.choices = [mock_choice]
    client.chat.completions.create = AsyncMock(return_value=mock_completion)

    return client


@pytest.fixture
def mock_config():
    """Create a mock config."""
    config = MagicMock()
    config.openai.deployments.whisper = "whisper"
    config.openai.deployments.chat_cleanup = "gpt-4o-mini"
    return config


@pytest.fixture
def sample_audio():
    """Create a minimal audio-like blob for testing."""
    return b"\x00" * 100


@pytest.fixture
def test_app():
    """Create a test FastAPI client with mocked dependencies."""
    client_instance = MagicMock()
    client_instance.audio.transcriptions.create = AsyncMock(
        return_value="test transcript"
    )

    mock_choice = MagicMock()
    mock_choice.message.content = "Test transcript, cleaned."
    mock_completion = MagicMock()
    mock_completion.choices = [mock_choice]
    client_instance.chat.completions.create = AsyncMock(
        return_value=mock_completion
    )

    config = MagicMock()
    config.openai.deployments.whisper = "whisper"
    config.openai.deployments.chat_cleanup = "gpt-4o-mini"

    with (
        # Patch at point of use (where modules imported the function)
        patch(
            "services.dictation.app.services.speech_to_text.get_azure_openai_client",
            return_value=client_instance,
        ),
        patch(
            "services.dictation.app.services.llm_cleanup.get_azure_openai_client",
            return_value=client_instance,
        ),
        patch(
            "services.dictation.app.services.speech_to_text.get_config",
            return_value=config,
        ),
        patch(
            "services.dictation.app.services.llm_cleanup.get_config",
            return_value=config,
        ),
        patch(
            "services.dictation.app.services.llm_cleanup.create_trace",
            return_value=None,
        ),
        patch(
            "services.dictation.app.services.personal_dictionary._memory_store", {}
        ),
    ):
        from services.dictation.app.main import app

        yield TestClient(app)
