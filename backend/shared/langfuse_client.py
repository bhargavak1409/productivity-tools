"""Langfuse integration for LLM observability and tracing."""

from __future__ import annotations

import logging

from shared.config import AppConfig, get_config

logger = logging.getLogger(__name__)

_langfuse = None


def get_langfuse(config: AppConfig | None = None):
    """
    Get or create a Langfuse client for LLM tracing.

    Returns None if Langfuse is not configured (missing keys).
    """
    global _langfuse
    if _langfuse is None:
        if config is None:
            config = get_config()

        if not config.langfuse.public_key or not config.langfuse.secret_key:
            logger.info("Langfuse not configured — LLM tracing disabled")
            return None

        try:
            from langfuse import Langfuse

            _langfuse = Langfuse(
                host=config.langfuse.host,
                public_key=config.langfuse.public_key,
                secret_key=config.langfuse.secret_key,
            )
            logger.info("Langfuse client initialized at %s", config.langfuse.host)
        except Exception as e:
            logger.warning("Failed to initialize Langfuse: %s", e)
            return None

    return _langfuse


def create_trace(name: str, user_id: str = "anonymous", metadata: dict | None = None):
    """Create a new Langfuse trace for an operation."""
    client = get_langfuse()
    if client is None:
        return None
    return client.trace(name=name, user_id=user_id, metadata=metadata or {})


def reset_langfuse() -> None:
    """Reset the Langfuse client (for testing)."""
    global _langfuse
    _langfuse = None
