import uuid
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.source import Source
from app.schemas.source import SourceCreate, SourceUpdate


class SourceRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_all(self) -> list[Source]:
        return list(self.db.scalars(select(Source).order_by(Source.created_at.desc())).all())

    def list_active(self) -> list[Source]:
        statement = select(Source).where(Source.is_active.is_(True)).order_by(Source.created_at.desc())
        return list(self.db.scalars(statement).all())

    def get_by_id(self, source_id: uuid.UUID) -> Source | None:
        return self.db.scalar(select(Source).where(Source.id == source_id))

    def create(self, payload: SourceCreate) -> Source:
        source = Source(
            name=payload.name,
            url=str(payload.url),
            feed_type=payload.feed_type,
            is_active=payload.is_active,
            poll_interval_minutes=payload.poll_interval_minutes,
        )
        self.db.add(source)
        self.db.flush()
        return source

    def update(self, source: Source, payload: SourceUpdate) -> Source:
        updates = payload.model_dump(exclude_unset=True)
        if "url" in updates and updates["url"] is not None:
            updates["url"] = str(updates["url"])

        for field, value in updates.items():
            setattr(source, field, value)

        source.updated_at = datetime.now(UTC)
        self.db.flush()
        return source
