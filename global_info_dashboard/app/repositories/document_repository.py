import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.document import Document
from app.models.feed_entry import FeedEntry


class DocumentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        *,
        feed_entry: FeedEntry,
        url: str,
        title: str | None,
        raw_html: str | None,
        extracted_text: str,
        normalized_text: str,
        text_sha256: str,
        language: str | None,
        extraction_metadata: dict | None,
        score: float,
    ) -> Document:
        document = Document(
            feed_entry=feed_entry,
            url=url,
            title=title,
            raw_html=raw_html,
            extracted_text=extracted_text,
            normalized_text=normalized_text,
            text_sha256=text_sha256,
            language=language,
            extraction_metadata=extraction_metadata,
            score=score,
        )
        self.db.add(document)
        self.db.flush()
        return document

    def get_by_id(self, document_id: uuid.UUID) -> Document | None:
        statement = (
            select(Document)
            .options(joinedload(Document.feed_entry))
            .where(Document.id == document_id)
        )
        return self.db.scalar(statement)

    def get_by_feed_entry_id(self, feed_entry_id: uuid.UUID) -> Document | None:
        return self.db.scalar(select(Document).where(Document.feed_entry_id == feed_entry_id))

    def get_by_text_hash(self, text_sha256: str) -> Document | None:
        return self.db.scalar(select(Document).where(Document.text_sha256 == text_sha256))

    def list(
        self,
        *,
        source_id: uuid.UUID | None,
        min_score: float | None,
        limit: int,
        offset: int,
    ) -> list[Document]:
        statement = (
            select(Document)
            .options(joinedload(Document.feed_entry))
            .order_by(Document.created_at.desc())
            .limit(limit)
            .offset(offset)
        )

        if source_id is not None:
            statement = statement.join(Document.feed_entry).where(FeedEntry.source_id == source_id)

        if min_score is not None:
            statement = statement.where(Document.score >= min_score)

        return list(self.db.scalars(statement).unique().all())
