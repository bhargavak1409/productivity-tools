"""LLM-based text cleanup using Azure OpenAI GPT-4o-mini."""

from __future__ import annotations

import json
from collections.abc import AsyncGenerator

import structlog
from openai import AsyncAzureOpenAI

from shared.azure_client import get_azure_openai_client
from shared.config import get_config
from shared.langfuse_client import create_trace

from services.dictation.app.prompts.cleanup import build_cleanup_prompt

logger = structlog.get_logger("dictation.cleanup")


async def cleanup_text(
    raw_text: str,
    tone: str = "professional",
    dictionary: dict[str, str] | None = None,
    client: AsyncAzureOpenAI | None = None,
) -> str:
    """
    Clean up raw transcript using GPT-4o-mini.

    Returns the full cleaned text (non-streaming).
    """
    if client is None:
        client = get_azure_openai_client()

    config = get_config()
    deployment = config.openai.deployments.chat_cleanup
    system_prompt = build_cleanup_prompt(tone=tone, dictionary=dictionary)

    # Create Langfuse trace
    trace = create_trace(name="dictation_cleanup", metadata={"tone": tone})
    generation = None
    if trace:
        generation = trace.generation(
            name="cleanup",
            model=deployment,
            input={"raw_text": raw_text, "tone": tone},
        )

    logger.info("cleanup_start", tone=tone, input_words=len(raw_text.split()))

    completion = await client.chat.completions.create(
        model=deployment,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": raw_text},
        ],
        temperature=0.3,
        max_tokens=4096,
    )

    cleaned = completion.choices[0].message.content or raw_text

    if generation:
        generation.end(output=cleaned)

    logger.info("cleanup_complete", output_words=len(cleaned.split()))
    return cleaned.strip()


async def cleanup_text_stream(
    raw_text: str,
    tone: str = "professional",
    dictionary: dict[str, str] | None = None,
    client: AsyncAzureOpenAI | None = None,
) -> AsyncGenerator[str, None]:
    """
    Clean up raw transcript using GPT-4o-mini with SSE streaming.

    Yields SSE-formatted data events.
    """
    if client is None:
        client = get_azure_openai_client()

    config = get_config()
    deployment = config.openai.deployments.chat_cleanup
    system_prompt = build_cleanup_prompt(tone=tone, dictionary=dictionary)

    # Create Langfuse trace
    trace = create_trace(name="dictation_cleanup_stream", metadata={"tone": tone})
    generation = None
    if trace:
        generation = trace.generation(
            name="cleanup_stream",
            model=deployment,
            input={"raw_text": raw_text, "tone": tone},
        )

    # First, yield the raw transcript
    yield f"data: {json.dumps({'type': 'transcript', 'text': raw_text, 'done': False})}\n\n"

    # Stream the cleanup
    stream = await client.chat.completions.create(
        model=deployment,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": raw_text},
        ],
        temperature=0.3,
        max_tokens=4096,
        stream=True,
    )

    full_output = []
    async for chunk in stream:
        delta = chunk.choices[0].delta.content if chunk.choices[0].delta.content else ""
        if delta:
            full_output.append(delta)
            yield f"data: {json.dumps({'type': 'cleanup', 'delta': delta, 'done': False})}\n\n"

    # Final event
    yield f"data: {json.dumps({'type': 'cleanup', 'delta': '', 'done': True})}\n\n"

    if generation:
        generation.end(output="".join(full_output))
