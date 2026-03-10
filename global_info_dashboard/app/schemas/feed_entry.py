import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class FeedEntryRead(BaseModel):
    id: uuid.UUID
    source_id: uuid.UUID
    external_id: str
    entry_hash: str
    title: str | None
    link: str
    author: str | None
    summary: str | None
    published_at: datetime | None
    raw_payload: dict[str, Any] | None
    fetch_status: str
    fetch_error: str | None
    content_fetched_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
