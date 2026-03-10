import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models.feed_entry import FeedEntry
from app.repositories.feed_entry_repository import FeedEntryRepository
from app.schemas.feed_entry import FeedEntryRead

router = APIRouter()


@router.get("", response_model=list[FeedEntryRead])
def list_feed_entries(
    source_id: uuid.UUID | None = Query(None),
    fetch_status: str | None = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> list[FeedEntry]:
    return FeedEntryRepository(db).list(
        source_id=source_id,
        fetch_status=fetch_status,
        limit=limit,
        offset=offset,
    )


@router.get("/{entry_id}", response_model=FeedEntryRead)
def get_feed_entry(entry_id: uuid.UUID, db: Session = Depends(get_db)) -> FeedEntry:
    entry = FeedEntryRepository(db).get_by_id(entry_id)
    if entry is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Feed entry not found")
    return entry
