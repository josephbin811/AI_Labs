from datetime import datetime
import uuid
from typing import Any

from sqlalchemy import DateTime, ForeignKey, Index, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import FETCH_STATUS_PENDING
from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class FeedEntry(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "feed_entries"
    __table_args__ = (
        Index("ix_feed_entries_source_external_id", "source_id", "external_id", unique=True),
        Index("ix_feed_entries_source_link", "source_id", "link"),
    )

    source_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("sources.id"), nullable=False)
    external_id: Mapped[str] = mapped_column(String(500), nullable=False)
    entry_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    title: Mapped[str | None] = mapped_column(Text, nullable=True)
    link: Mapped[str] = mapped_column(Text, nullable=False)
    author: Mapped[str | None] = mapped_column(String(255), nullable=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    raw_payload: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    fetch_status: Mapped[str] = mapped_column(String(20), nullable=False, default=FETCH_STATUS_PENDING)
    fetch_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    content_fetched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    source = relationship("Source", back_populates="feed_entries")
    document = relationship("Document", back_populates="feed_entry", uselist=False)
