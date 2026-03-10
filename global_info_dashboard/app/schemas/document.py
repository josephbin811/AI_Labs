import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class DocumentRead(BaseModel):
    id: uuid.UUID
    feed_entry_id: uuid.UUID
    url: str
    title: str | None
    extracted_text: str
    normalized_text: str
    text_sha256: str
    language: str | None
    extraction_metadata: dict[str, Any] | None
    score: float
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
