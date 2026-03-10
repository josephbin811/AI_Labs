import logging
from datetime import UTC, datetime

from app.core.config import settings
from app.core.constants import (
    FETCH_STATUS_DUPLICATE,
    FETCH_STATUS_FAILED,
    FETCH_STATUS_FETCHED,
    RUN_STATUS_FAILED,
    RUN_STATUS_RUNNING,
    RUN_STATUS_SUCCESS,
    RUN_TYPE_DOCUMENT_FETCH,
)
from app.core.db import SessionLocal
from app.models.fetch_run import FetchRun
from app.repositories.document_repository import DocumentRepository
from app.repositories.feed_entry_repository import FeedEntryRepository
from app.services.article_fetcher import ArticleFetcherService
from app.services.deduper import DeduperService
from app.services.extractor import ExtractorService
from app.services.normalizer import NormalizerService
from app.services.scoring import ScoringService

logger = logging.getLogger(__name__)


def run_document_fetch_job() -> None:
    db = SessionLocal()
    run = FetchRun(
        run_type=RUN_TYPE_DOCUMENT_FETCH,
        status=RUN_STATUS_RUNNING,
        started_at=datetime.now(UTC),
    )
    db.add(run)

    try:
        db.flush()
        entry_repository = FeedEntryRepository(db)
        document_repository = DocumentRepository(db)
        fetcher = ArticleFetcherService()
        extractor = ExtractorService()
        normalizer = NormalizerService()
        deduper = DeduperService()
        scoring = ScoringService()

        entries = entry_repository.list_pending_document_fetch(limit=settings.document_fetch_batch_size)
        run.items_seen = len(entries)

        for entry in entries:
            try:
                html = fetcher.fetch(entry.link)
                extraction = extractor.extract(html, url=entry.link)
                if not extraction.text:
                    raise ValueError("No extractable article text found")

                normalized_text = normalizer.normalize(extraction.text)
                if not normalized_text:
                    raise ValueError("Normalized article text is empty")

                text_hash = deduper.hash_text(normalized_text)
                duplicate_document = document_repository.get_by_text_hash(text_hash)
                if duplicate_document is not None:
                    entry_repository.update_fetch_status(
                        entry,
                        FETCH_STATUS_DUPLICATE,
                        f"Duplicate of document {duplicate_document.id}",
                    )
                    continue

                score = scoring.score(entry.title or extraction.title, normalized_text)
                document_repository.create(
                    feed_entry=entry,
                    url=entry.link,
                    title=extraction.title or entry.title,
                    raw_html=html,
                    extracted_text=extraction.text,
                    normalized_text=normalized_text,
                    text_sha256=text_hash,
                    language=extraction.language,
                    extraction_metadata=extraction.metadata,
                    score=score,
                )
                entry_repository.update_fetch_status(entry, FETCH_STATUS_FETCHED, None)
                run.items_created += 1
            except Exception as exc:
                logger.exception("Document fetch failed for entry %s", entry.id)
                entry_repository.update_fetch_status(entry, FETCH_STATUS_FAILED, str(exc))

        run.status = RUN_STATUS_SUCCESS
        run.finished_at = datetime.now(UTC)
        db.commit()
        logger.info("Document fetch job finished: seen=%s created=%s", run.items_seen, run.items_created)
    except Exception:
        db.rollback()
        logger.exception("Document fetch job failed")
        run.status = RUN_STATUS_FAILED
        run.finished_at = datetime.now(UTC)
        run.error_message = "Document fetch job failed; see logs for details."
        db.add(run)
        db.commit()
    finally:
        db.close()
