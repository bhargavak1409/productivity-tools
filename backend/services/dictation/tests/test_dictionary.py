"""Tests for personal dictionary service."""

from unittest.mock import patch

import pytest

import services.dictation.app.services.personal_dictionary as pd_module
from services.dictation.app.services.personal_dictionary import (
    add_entry,
    delete_entry,
    get_dictionary,
)
from shared.models import DictionaryEntry


@pytest.mark.asyncio
async def test_get_empty_dictionary():
    """Test getting dictionary when none exists."""
    with patch.object(pd_module, "_memory_store", {}):
        result = await get_dictionary("user1")

    assert result == {}


@pytest.mark.asyncio
async def test_add_and_get_entry():
    """Test adding and retrieving dictionary entries."""
    with patch.object(pd_module, "_memory_store", {}):
        await add_entry("user1", DictionaryEntry(term="AI", replacement="Artificial Intelligence"))
        result = await get_dictionary("user1")

    assert result == {"AI": "Artificial Intelligence"}


@pytest.mark.asyncio
async def test_delete_entry():
    """Test deleting a dictionary entry."""
    store = {"user1": {"AI": "Artificial Intelligence", "ML": "Machine Learning"}}

    with patch.object(pd_module, "_memory_store", store):
        deleted = await delete_entry("user1", "AI")
        assert deleted is True

        result = await get_dictionary("user1")
        assert "AI" not in result
        assert "ML" in result


@pytest.mark.asyncio
async def test_delete_nonexistent_entry():
    """Test deleting an entry that doesn't exist."""
    with patch.object(pd_module, "_memory_store", {}):
        deleted = await delete_entry("user1", "nonexistent")

    assert deleted is False
