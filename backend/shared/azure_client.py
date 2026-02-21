"""Azure OpenAI client factory using Entra ID / Managed Identity authentication."""

from __future__ import annotations

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import AsyncAzureOpenAI

from shared.config import AppConfig, get_config

_client: AsyncAzureOpenAI | None = None
_credential: DefaultAzureCredential | None = None

COGNITIVE_SERVICES_SCOPE = "https://cognitiveservices.azure.com/.default"


def get_credential() -> DefaultAzureCredential:
    """Get or create a shared DefaultAzureCredential instance."""
    global _credential
    if _credential is None:
        _credential = DefaultAzureCredential()
    return _credential


def get_azure_openai_client(config: AppConfig | None = None) -> AsyncAzureOpenAI:
    """
    Get or create a singleton AsyncAzureOpenAI client.

    Uses DefaultAzureCredential for authentication:
    - Locally: uses `az login` credentials
    - In production: uses Managed Identity
    """
    global _client
    if _client is None:
        if config is None:
            config = get_config()

        credential = get_credential()
        token_provider = get_bearer_token_provider(credential, COGNITIVE_SERVICES_SCOPE)

        _client = AsyncAzureOpenAI(
            azure_ad_token_provider=token_provider,
            azure_endpoint=config.openai.endpoint,
            api_version=config.openai.api_version,
        )
    return _client


def reset_client() -> None:
    """Reset the singleton client (useful for testing)."""
    global _client, _credential
    _client = None
    _credential = None
