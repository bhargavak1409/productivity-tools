"""Azure SQL database engine and session management using Entra ID authentication."""

from __future__ import annotations

import struct
from typing import AsyncGenerator

from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from shared.azure_client import get_credential
from shared.config import AppConfig, get_config

_engine = None
_session_factory = None

DATABASE_SCOPE = "https://database.windows.net/.default"


def _get_connection_string(config: AppConfig) -> str:
    """Build ODBC connection string for Azure SQL with Entra ID auth."""
    parts = [
        f"Driver={{{config.sql.driver}}}",
        f"Server=tcp:{config.sql.server},1433",
        f"Database={config.sql.database}",
        "Encrypt=yes",
        "TrustServerCertificate=no",
        "Connection Timeout=30",
    ]
    return ";".join(parts)


def _provide_token(config: AppConfig):
    """
    Create a token hook for pyodbc connections.

    Returns a function that pyodbc calls to get an Azure AD token
    packed in the format SQL Server expects.
    """
    credential = get_credential()

    def _get_token_bytes():
        token = credential.get_token(DATABASE_SCOPE)
        token_bytes = token.token.encode("UTF-16-LE")
        token_struct = struct.pack(f"<I{len(token_bytes)}s", len(token_bytes), token_bytes)
        return token_struct

    return _get_token_bytes


def get_engine(config: AppConfig | None = None):
    """Get or create the async SQLAlchemy engine for Azure SQL."""
    global _engine
    if _engine is None:
        if config is None:
            config = get_config()

        if not config.sql.server:
            # Return None if SQL is not configured (for local dev without DB)
            return None

        conn_str = _get_connection_string(config)
        connection_url = f"mssql+aioodbc:///?odbc_connect={conn_str}"

        _engine = create_async_engine(
            connection_url,
            pool_size=5,
            max_overflow=10,
            pool_pre_ping=True,
            pool_recycle=3600,
        )

        # Attach token provider for Entra ID auth
        token_factory = _provide_token(config)

        @event.listens_for(_engine.sync_engine, "do_connect")
        def provide_token(dialect, conn_rec, cargs, cparams):
            cparams["attrs_before"] = {
                # SQL_COPT_SS_ACCESS_TOKEN = 1256
                1256: token_factory()
            }

    return _engine


def get_session_factory(config: AppConfig | None = None) -> async_sessionmaker[AsyncSession] | None:
    """Get or create an async session factory."""
    global _session_factory
    if _session_factory is None:
        engine = get_engine(config)
        if engine is None:
            return None
        _session_factory = async_sessionmaker(engine, expire_on_commit=False)
    return _session_factory


async def get_db_session() -> AsyncGenerator[AsyncSession | None, None]:
    """FastAPI dependency that yields a database session."""
    factory = get_session_factory()
    if factory is None:
        yield None
        return
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


def reset_db() -> None:
    """Reset engine and session factory (for testing)."""
    global _engine, _session_factory
    _engine = None
    _session_factory = None
