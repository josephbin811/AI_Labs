from datetime import UTC, datetime, timedelta
from typing import Any

import feedparser
from sqlalchemy.orm import Session

from app.core.constants import (
    RUN_STATUS_FAILED,
    RUN_STATUS_RUNNING,
    RUN_STATUS_SUCCESS,
    RUN_TYPE_FEED_INGESTION,
)
from app.models.fetch_run import FetchRun
from app.models.source import Source
from app.repositories.feed_entry_repository import FeedEntryRepository
from app.repositories.source_repository import SourceRepository
from app.services.deduper import DeduperService
from app.utils.serialization import to_jsonable
from app.utils.time import parse_feed_datetime


class FeedIngestorService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.source_repository = SourceRepository(db)
        self.feed_entry_repository = FeedEntryRepository(db)
        self.deduper = DeduperService()

    def ingest_due_sources(self) -> dict[str, int]:
        created_total = 0
        processed = 0
        for source in self.source_repository.list_active():
            if not self._is_due(source):
                continue
            result = self.ingest_source(source)
            created_total += result["entries_created"]
            processed += 1

        return {"sources_processed": processed, "entries_created": created_total}

    def ingest_source(self, source: Source, *, force: bool = False) -> dict[str, int | str]:
        if not force and not self._is_due(source):
            return {"source_id": str(source.id), "entries_created": 0, "status": "skipped"}

        run = FetchRun(
            source=source,
            run_type=RUN_TYPE_FEED_INGESTION,
            status=RUN_STATUS_RUNNING,
            started_at=datetime.now(UTC),
        )
        self.db.add(run)
        self.db.flush()

        try:
            parsed_feed = feedparser.parse(source.url)
            if getattr(parsed_feed, "bozo", False) and not getattr(parsed_feed, "entries", []):
                raise ValueError(str(getattr(parsed_feed, "bozo_exception", "Feed parsing failed")))

            created_count = 0
            entries = getattr(parsed_feed, "entries", [])
            run.items_seen = len(entries)

            for raw_entry in entries:
                normalized = self._normalize_entry(raw_entry)
                _, created = self.feed_entry_repository.create_or_update_from_feed(source=source, **normalized)
                if created:
                    created_count += 1

            source.last_ingested_at = datetime.now(UTC)
            run.status = RUN_STATUS_SUCCESS
            run.items_created = created_count
            run.finished_at = datetime.now(UTC)
            self.db.flush()
            return {"source_id": str(source.id), "entries_created": created_count, "status": "success"}
        except Exception as exc:
            run.status = RUN_STATUS_FAILED
            run.error_message = str(exc)
            run.finished_at = datetime.now(UTC)
            self.db.flush()
            return {
                "source_id": str(source.id),
                "entries_created": 0,
                "status": "failed",
                "error": str(exc),
            }

    def _is_due(self, source: Source) -> bool:
        if source.last_ingested_at is None:
            return True
        next_run = source.last_ingested_at + timedelta(minutes=source.poll_interval_minutes)
        return next_run <= datetime.now(UTC)

    def _normalize_entry(self, raw_entry: Any) -> dict[str, Any]:
        link = raw_entry.get("link") or ""
        hash_seed = "|".join(
            [
                raw_entry.get("id") or "",
                raw_entry.get("guid") or "",
                link,
                raw_entry.get("title") or "",
                raw_entry.get("author") or "",
                raw_entry.get("summary") or raw_entry.get("description") or "",
            ]
        )
        external_id = raw_entry.get("id") or raw_entry.get("guid") or link or self.deduper.hash_feed_entry(hash_seed)
        published_at = parse_feed_datetime(
            raw_entry.get("published_parsed") or raw_entry.get("updated_parsed")
        )
        payload = to_jsonable(dict(raw_entry))
        return {
            "external_id": external_id[:500],
            "entry_hash": self.deduper.hash_feed_entry(hash_seed),
            "title": raw_entry.get("title"),
            "link": link,
            "author": raw_entry.get("author"),
            "summary": raw_entry.get("summary") or raw_entry.get("description"),
            "published_at": published_at,
            "raw_payload": payload,
        }
