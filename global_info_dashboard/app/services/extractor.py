from dataclasses import dataclass
from typing import Any

import trafilatura


@dataclass(slots=True)
class ExtractionResult:
    text: str
    title: str | None
    language: str | None
    metadata: dict[str, Any]


class ExtractorService:
    def extract(self, html: str, *, url: str | None = None) -> ExtractionResult:
        text = trafilatura.extract(
            html,
            url=url,
            include_comments=False,
            include_links=False,
            favor_precision=True,
        )
        return ExtractionResult(
            text=text or "",
            title=None,
            language=None,
            metadata={"extractor": "trafilatura", "source_url": url},
        )
