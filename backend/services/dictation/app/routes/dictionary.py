"""Personal dictionary CRUD endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from shared.models import DictionaryEntry, DictionaryListResponse

from services.dictation.app.services.personal_dictionary import (
    add_entry,
    delete_entry,
    get_dictionary,
)

router = APIRouter(prefix="/dictionary")


@router.get("", response_model=DictionaryListResponse)
async def list_entries(user_id: str = Query(default="anonymous")):
    """List all personal dictionary entries for a user."""
    entries = await get_dictionary(user_id)
    return DictionaryListResponse(
        entries=[DictionaryEntry(term=k, replacement=v) for k, v in entries.items()],
        count=len(entries),
    )


@router.post("", status_code=201)
async def create_entry(entry: DictionaryEntry, user_id: str = Query(default="anonymous")):
    """Add or update a personal dictionary entry."""
    await add_entry(user_id, entry)
    return {"message": f"Entry '{entry.term}' saved"}


@router.delete("/{term}")
async def remove_entry(term: str, user_id: str = Query(default="anonymous")):
    """Delete a personal dictionary entry."""
    deleted = await delete_entry(user_id, term)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Entry '{term}' not found")
    return {"message": f"Entry '{term}' deleted"}
