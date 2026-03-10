from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.constants import FETCH_STATUS_FETCHED, FETCH_STATUS_PENDING
from app.models.feed_entry import FeedEntry
from app.models.source import Source


class FeedEntryRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(
        self,
        *,
        source_id: uuid.UUID | None,
        fetch_status: str | None,
        limit: int,
        offset: int,
    ) -> list[FeedEntry]:
        statement = (
            select(FeedEntry)
            .options(joinedload(FeedEntry.source), joinedload(FeedEntry.document))
            .order_by(FeedEntry.published_at.desc().nullslast(), FeedEntry.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        if source_id is not None:
            statement = statement.where(FeedEntry.source_id == source_id)
        if fetch_status is not None:
            statement = statement.where(FeedEntry.fetch_status == fetch_status)
        return list(self.db.scalars(statement).unique().all())

    def get_by_id(self, entry_id: uuid.UUID) -> FeedEntry | None:
        statement = (
            select(FeedEntry)
            .options(joinedload(FeedEntry.source), joinedload(FeedEntry.document))
            .where(FeedEntry.id == entry_id)
        )
        return self.db.scalar(statement)

    def get_by_source_external_id(self, source_id: uuid.UUID, external_id: str) -> FeedEntry | None:
        statement = select(FeedEntry).where(
            FeedEntry.source_id == source_id,
            FeedEntry.external_id == external_id,
        )
        return self.db.scalar(statement)

    def create_or_update_from_feed(
        self,
        *,
        source: Source,
        external_id: str,
        entry_hash: str,
        title: str | None,
        link: str,
        author: str | None,
        summary: str | None,
        published_at: datetime | None,
        raw_payload: dict[str, Any],
    ) -> tuple[FeedEntry, bool]:
        entry = self.get_by_source_external_id(source.id, external_id)
        created = entry is None

        if entry is None:
            entry = FeedEntry(
                source=source,
                external_id=external_id,
                entry_hash=entry_hash,
                title=title,
                link=link,
                author=author,
                summary=summary,
                published_at=published_at,
                raw_payload=raw_payload,
                fetch_status=FETCH_STATUS_PENDING,
            )
            self.db.add(entry)
        else:
            entry.entry_hash = entry_hash
            entry.title = title
            entry.link = link
            entry.author = author
            entry.summary = summary
            entry.published_at = published_at
            entry.raw_payload = raw_payload
            if entry.fetch_status != FETCH_STATUS_FETCHED:
                entry.fetch_status = FETCH_STATUS_PENDING
                entry.fetch_error = None

        self.db.flush()
        return entry, created

    def list_pending_document_fetch(self, *, limit: int) -> list[FeedEntry]:
        statement = (
            select(FeedEntry)
            .options(joinedload(FeedEntry.document))
            .where(
                FeedEntry.fetch_status == FETCH_STATUS_PENDING,
                FeedEntry.document == None,
            )
            .order_by(FeedEntry.created_at.asc())
            .limit(limit)
        )
        return list(self.db.scalars(statement).unique().all())

    def update_fetch_status(self, entry: FeedEntry, fetch_status: str, error_message: str | None) -> FeedEntry:
        entry.fetch_status = fetch_status
        entry.fetch_error = error_message
        if fetch_status == FETCH_STATUS_FETCHED:
            entry.content_fetched_at = datetime.now(UTC)
        self.db.flush()
        return entry
