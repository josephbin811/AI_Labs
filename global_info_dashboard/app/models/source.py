from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import DEFAULT_POLL_INTERVAL_MINUTES
from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Source(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "sources"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    feed_type: Mapped[str] = mapped_column(String(20), nullable=False, default="rss")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    poll_interval_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=DEFAULT_POLL_INTERVAL_MINUTES,
    )
    last_ingested_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    fetch_runs = relationship("FetchRun", back_populates="source")
    feed_entries = relationship("FeedEntry", back_populates="source")
