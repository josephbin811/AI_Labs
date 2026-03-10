import logging

from app.core.db import SessionLocal
from app.services.feed_ingestor import FeedIngestorService

logger = logging.getLogger(__name__)


def run_feed_ingestion_job() -> None:
    db = SessionLocal()
    try:
        result = FeedIngestorService(db).ingest_due_sources()
        db.commit()
        logger.info(
            "Feed ingestion job finished: sources=%s entries=%s",
            result["sources_processed"],
            result["entries_created"],
        )
    except Exception:
        db.rollback()
        logger.exception("Feed ingestion job failed")
    finally:
        db.close()
