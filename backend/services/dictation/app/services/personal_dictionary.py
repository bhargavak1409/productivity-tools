"""Personal dictionary service — CRUD for term replacements."""

from __future__ import annotations

import structlog
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.db_models import PersonalDictionary
from shared.models import DictionaryEntry

logger = structlog.get_logger("dictation.dictionary")

# In-memory fallback when database is not configured
_memory_store: dict[str, dict[str, str]] = {}


async def get_dictionary(
    user_id: str, db: AsyncSession | None = None
) -> dict[str, str]:
    """Get all dictionary entries for a user."""
    if db is None:
        return dict(_memory_store.get(user_id, {}))

    result = await db.execute(
        select(PersonalDictionary).where(PersonalDictionary.user_id == user_id)
    )
    entries = result.scalars().all()
    return {e.term: e.replacement for e in entries}


async def add_entry(
    user_id: str, entry: DictionaryEntry, db: AsyncSession | None = None
) -> None:
    """Add or update a dictionary entry."""
    if db is None:
        _memory_store.setdefault(user_id, {})[entry.term] = entry.replacement
        logger.info("dictionary_entry_added", user_id=user_id, term=entry.term)
        return

    # Check if entry exists
    result = await db.execute(
        select(PersonalDictionary).where(
            PersonalDictionary.user_id == user_id,
            PersonalDictionary.term == entry.term,
        )
    )
    existing = result.scalar_one_or_none()

    if existing:
        existing.replacement = entry.replacement
    else:
        db.add(
            PersonalDictionary(
                user_id=user_id, term=entry.term, replacement=entry.replacement
            )
        )

    logger.info("dictionary_entry_added", user_id=user_id, term=entry.term)


async def delete_entry(
    user_id: str, term: str, db: AsyncSession | None = None
) -> bool:
    """Delete a dictionary entry. Returns True if deleted."""
    if db is None:
        user_dict = _memory_store.get(user_id, {})
        if term in user_dict:
            del user_dict[term]
            logger.info("dictionary_entry_deleted", user_id=user_id, term=term)
            return True
        return False

    result = await db.execute(
        delete(PersonalDictionary).where(
            PersonalDictionary.user_id == user_id,
            PersonalDictionary.term == term,
        )
    )
    deleted = result.rowcount > 0
    if deleted:
        logger.info("dictionary_entry_deleted", user_id=user_id, term=term)
    return deleted
