"""Configuration loader for Azure and search settings."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml


def _find_config_dir() -> Path:
    """Locate the config/ directory relative to the workspace root."""
    # Check env var first, then walk up from this file
    if env_path := os.getenv("WORKSPACE_CONFIG_DIR"):
        return Path(env_path)
    current = Path(__file__).resolve().parent
    for _ in range(5):
        candidate = current / "config"
        if candidate.is_dir():
            return candidate
        current = current.parent
    raise FileNotFoundError("Could not locate config/ directory")


@dataclass
class OpenAIDeployments:
    whisper: str = "whisper"
    chat_cleanup: str = "gpt-4o-mini"


@dataclass
class OpenAIConfig:
    endpoint: str = ""
    api_version: str = "2025-04-01-preview"
    deployments: OpenAIDeployments = field(default_factory=OpenAIDeployments)


@dataclass
class SQLConfig:
    server: str = ""
    database: str = "workspace_db"
    driver: str = "ODBC Driver 18 for SQL Server"


@dataclass
class SearchProviderConfig:
    endpoint: str = ""


@dataclass
class SearchConfig:
    default_provider: str = "bing"
    bing: SearchProviderConfig = field(default_factory=SearchProviderConfig)
    brave: SearchProviderConfig = field(default_factory=SearchProviderConfig)


@dataclass
class LangfuseConfig:
    host: str = ""
    public_key: str = ""
    secret_key: str = ""


@dataclass
class AppConfig:
    openai: OpenAIConfig = field(default_factory=OpenAIConfig)
    sql: SQLConfig = field(default_factory=SQLConfig)
    search: SearchConfig = field(default_factory=SearchConfig)
    langfuse: LangfuseConfig = field(default_factory=LangfuseConfig)


def _load_yaml(path: Path) -> dict:
    if not path.exists():
        return {}
    with open(path) as f:
        return yaml.safe_load(f) or {}


def load_config() -> AppConfig:
    """Load configuration from YAML files and environment variables."""
    config_dir = _find_config_dir()

    azure_data = _load_yaml(config_dir / "azure.yaml")
    search_data = _load_yaml(config_dir / "search.yaml")

    # Build OpenAI config
    openai_raw = azure_data.get("openai", {})
    deployments_raw = openai_raw.get("deployments", {})
    openai_cfg = OpenAIConfig(
        endpoint=os.getenv("AZURE_OPENAI_ENDPOINT", openai_raw.get("endpoint", "")),
        api_version=openai_raw.get("api_version", "2025-04-01-preview"),
        deployments=OpenAIDeployments(
            whisper=deployments_raw.get("whisper", "whisper"),
            chat_cleanup=deployments_raw.get("chat_cleanup", "gpt-4o-mini"),
        ),
    )

    # Build SQL config
    sql_raw = azure_data.get("sql", {})
    sql_cfg = SQLConfig(
        server=os.getenv("AZURE_SQL_SERVER", ""),
        database=os.getenv("AZURE_SQL_DATABASE", "workspace_db"),
        driver=sql_raw.get("driver", "ODBC Driver 18 for SQL Server"),
    )

    # Build Search config
    bing_raw = search_data.get("bing", {})
    brave_raw = search_data.get("brave", {})
    search_cfg = SearchConfig(
        default_provider=search_data.get("default_provider", "bing"),
        bing=SearchProviderConfig(endpoint=bing_raw.get("endpoint", "")),
        brave=SearchProviderConfig(endpoint=brave_raw.get("endpoint", "")),
    )

    # Build Langfuse config
    langfuse_cfg = LangfuseConfig(
        host=os.getenv("LANGFUSE_HOST", ""),
        public_key=os.getenv("LANGFUSE_PUBLIC_KEY", ""),
        secret_key=os.getenv("LANGFUSE_SECRET_KEY", ""),
    )

    return AppConfig(
        openai=openai_cfg,
        sql=sql_cfg,
        search=search_cfg,
        langfuse=langfuse_cfg,
    )


# Singleton
_config: AppConfig | None = None


def get_config() -> AppConfig:
    global _config
    if _config is None:
        _config = load_config()
    return _config
