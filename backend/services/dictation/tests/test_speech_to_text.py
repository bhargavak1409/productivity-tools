"""Tests for Whisper speech-to-text service."""

from unittest.mock import AsyncMock, patch

import pytest

from services.dictation.app.services.speech_to_text import transcribe_audio


@pytest.mark.asyncio
async def test_transcribe_audio_returns_text(mock_azure_client, mock_config, sample_audio):
    """Test that transcribe_audio returns text from Whisper."""
    with patch("services.dictation.app.services.speech_to_text.get_config", return_value=mock_config):
        result = await transcribe_audio(
            audio_data=sample_audio,
            filename="test.webm",
            client=mock_azure_client,
        )

    assert result == "Hello world this is a test recording"
    mock_azure_client.audio.transcriptions.create.assert_called_once_with(
        model="whisper",
        file=("test.webm", sample_audio),
        response_format="text",
    )


@pytest.mark.asyncio
async def test_transcribe_audio_strips_whitespace(mock_azure_client, mock_config, sample_audio):
    """Test that result is stripped of leading/trailing whitespace."""
    mock_azure_client.audio.transcriptions.create = AsyncMock(
        return_value="  padded text  "
    )

    with patch("services.dictation.app.services.speech_to_text.get_config", return_value=mock_config):
        result = await transcribe_audio(
            audio_data=sample_audio, client=mock_azure_client
        )

    assert result == "padded text"


@pytest.mark.asyncio
async def test_transcribe_audio_uses_default_filename(mock_azure_client, mock_config, sample_audio):
    """Test default filename is audio.webm."""
    with patch("services.dictation.app.services.speech_to_text.get_config", return_value=mock_config):
        await transcribe_audio(audio_data=sample_audio, client=mock_azure_client)

    call_args = mock_azure_client.audio.transcriptions.create.call_args
    assert call_args.kwargs["file"][0] == "audio.webm"
