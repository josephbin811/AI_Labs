import time
from datetime import UTC, datetime


def parse_feed_datetime(value: time.struct_time | None) -> datetime | None:
    if value is None:
        return None
    return datetime(*value[:6], tzinfo=UTC)
