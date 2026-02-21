"""Speech-to-text using Azure OpenAI Whisper model."""

from __future__ import annotations

import structlog
from openai import AsyncAzureOpenAI

from shared.azure_client import get_azure_openai_client
from shared.config import get_config

logger = structlog.get_logger("dictation.stt")


async def transcribe_audio(
    audio_data: bytes,
    filename: str = "audio.webm",
    client: AsyncAzureOpenAI | None = None,
) -> str:
    """
    Transcribe audio using Azure OpenAI Whisper.

    Args:
        audio_data: Raw audio bytes (WebM/Opus, MP4, WAV, etc.)
        filename: Original filename (used for format detection)
        client: Optional AzureOpenAI client (for testing)

    Returns:
        Raw transcript text from Whisper.
    """
    if client is None:
        client = get_azure_openai_client()

    config = get_config()
    deployment = config.openai.deployments.whisper

    logger.info("transcribing_audio", size_bytes=len(audio_data), filename=filename)

    transcription = await client.audio.transcriptions.create(
        model=deployment,
        file=(filename, audio_data),
        response_format="text",
    )

    raw_text = transcription if isinstance(transcription, str) else str(transcription)

    logger.info("transcription_complete", word_count=len(raw_text.split()))
    return raw_text.strip()
