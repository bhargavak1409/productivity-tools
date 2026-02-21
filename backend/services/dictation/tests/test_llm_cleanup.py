"""Tests for LLM cleanup service."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from services.dictation.app.services.llm_cleanup import cleanup_text, cleanup_text_stream


@pytest.mark.asyncio
async def test_cleanup_text_returns_cleaned(mock_azure_client, mock_config):
    """Test that cleanup_text returns cleaned text from GPT-4o-mini."""
    with (
        patch("services.dictation.app.services.llm_cleanup.get_config", return_value=mock_config),
        patch("services.dictation.app.services.llm_cleanup.create_trace", return_value=None),
    ):
        result = await cleanup_text(
            raw_text="hello world this is a test recording",
            tone="professional",
            client=mock_azure_client,
        )

    assert result == "Hello world. This is a test recording."
    mock_azure_client.chat.completions.create.assert_called_once()


@pytest.mark.asyncio
async def test_cleanup_text_with_dictionary(mock_azure_client, mock_config):
    """Test that dictionary is passed through to the prompt builder."""
    with (
        patch("services.dictation.app.services.llm_cleanup.get_config", return_value=mock_config),
        patch("services.dictation.app.services.llm_cleanup.create_trace", return_value=None),
        patch("services.dictation.app.services.llm_cleanup.build_cleanup_prompt") as mock_prompt,
    ):
        mock_prompt.return_value = "system prompt"

        await cleanup_text(
            raw_text="test",
            tone="casual",
            dictionary={"AI": "artificial intelligence"},
            client=mock_azure_client,
        )

    mock_prompt.assert_called_once_with(
        tone="casual",
        dictionary={"AI": "artificial intelligence"},
    )


@pytest.mark.asyncio
async def test_cleanup_text_stream_yields_events(mock_azure_client, mock_config):
    """Test that cleanup_text_stream yields SSE events."""
    # Mock streaming response as an async iterator
    mock_chunk1 = MagicMock()
    mock_chunk1.choices = [MagicMock()]
    mock_chunk1.choices[0].delta.content = "Hello"

    mock_chunk2 = MagicMock()
    mock_chunk2.choices = [MagicMock()]
    mock_chunk2.choices[0].delta.content = " world."

    async def mock_stream():
        yield mock_chunk1
        yield mock_chunk2

    mock_azure_client.chat.completions.create = AsyncMock(return_value=mock_stream())

    with (
        patch("services.dictation.app.services.llm_cleanup.get_config", return_value=mock_config),
        patch("services.dictation.app.services.llm_cleanup.create_trace", return_value=None),
    ):
        events = []
        async for event in cleanup_text_stream(
            raw_text="hello world",
            client=mock_azure_client,
        ):
            events.append(event)

    # Should have: transcript event, 2 cleanup chunks, final done event
    assert len(events) == 4
    assert '"type": "transcript"' in events[0]
    assert '"type": "cleanup"' in events[1]
    assert '"delta": "Hello"' in events[1]
    assert '"done": true' in events[3]


@pytest.mark.asyncio
async def test_cleanup_text_falls_back_to_raw(mock_azure_client, mock_config):
    """Test that if LLM returns None content, raw text is used."""
    mock_choice = MagicMock()
    mock_choice.message.content = None
    mock_completion = MagicMock()
    mock_completion.choices = [mock_choice]
    mock_azure_client.chat.completions.create = AsyncMock(return_value=mock_completion)

    with (
        patch("services.dictation.app.services.llm_cleanup.get_config", return_value=mock_config),
        patch("services.dictation.app.services.llm_cleanup.create_trace", return_value=None),
    ):
        result = await cleanup_text(
            raw_text="fallback text",
            client=mock_azure_client,
        )

    assert result == "fallback text"
