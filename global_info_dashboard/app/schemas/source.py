import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from app.core.constants import DEFAULT_POLL_INTERVAL_MINUTES


class SourceCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    url: HttpUrl
    feed_type: str = Field(default="rss", pattern="^(rss|atom)$")
    is_active: bool = True
    poll_interval_minutes: int = Field(default=DEFAULT_POLL_INTERVAL_MINUTES, ge=1, le=1440)


class SourceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    url: HttpUrl | None = None
    feed_type: str | None = Field(default=None, pattern="^(rss|atom)$")
    is_active: bool | None = None
    poll_interval_minutes: int | None = Field(default=None, ge=1, le=1440)


class SourceRead(BaseModel):
    id: uuid.UUID
    name: str
    url: str
    feed_type: str
    is_active: bool
    poll_interval_minutes: int
    last_ingested_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
