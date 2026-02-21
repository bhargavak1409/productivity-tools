"""Transcription endpoint — audio upload → Whisper STT → LLM cleanup."""

from __future__ import annotations

from enum import Enum

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from shared.models import TranscribeResponse


class Tone(str, Enum):
    professional = "professional"
    casual = "casual"
    technical = "technical"
    friendly = "friendly"

from services.dictation.app.services.llm_cleanup import cleanup_text, cleanup_text_stream
from services.dictation.app.services.personal_dictionary import get_dictionary
from services.dictation.app.services.speech_to_text import transcribe_audio

router = APIRouter()

MAX_AUDIO_SIZE = 25 * 1024 * 1024  # 25MB


@router.post("/transcribe", response_model=TranscribeResponse)
async def transcribe(
    audio: UploadFile = File(...),
    tone: Tone = Form(default=Tone.professional),
    stream: bool = Form(default=False),
    user_id: str = Form(default="anonymous"),
):
    """
    Transcribe and clean up an audio recording.

    1. Receives audio file (WebM/Opus, MP4, WAV, etc.)
    2. Sends to Azure OpenAI Whisper for transcription
    3. Cleans up via GPT-4o-mini with selected tone
    4. Returns raw transcript + cleaned text

    If stream=true, returns SSE stream instead.
    """
    # Read audio
    audio_data = await audio.read()

    if len(audio_data) > MAX_AUDIO_SIZE:
        raise HTTPException(status_code=413, detail="Audio file exceeds 25MB limit")

    # Step 1: Whisper STT
    raw_transcript = await transcribe_audio(
        audio_data=audio_data,
        filename=audio.filename or "audio.webm",
    )

    # Get personal dictionary for this user
    dictionary = await get_dictionary(user_id)

    # Step 2: LLM cleanup
    if stream:
        return StreamingResponse(
            cleanup_text_stream(
                raw_text=raw_transcript,
                tone=tone,
                dictionary=dictionary,
            ),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            },
        )

    cleaned = await cleanup_text(
        raw_text=raw_transcript,
        tone=tone,
        dictionary=dictionary,
    )

    return TranscribeResponse(
        raw_transcript=raw_transcript,
        cleaned_text=cleaned,
        word_count=len(cleaned.split()),
    )
