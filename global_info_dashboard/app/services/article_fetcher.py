import httpx

from app.core.config import settings


class ArticleFetcherService:
    def __init__(self) -> None:
        self.timeout = settings.http_timeout_seconds
        self.headers = {"User-Agent": settings.user_agent}

    def fetch(self, url: str) -> str:
        with httpx.Client(timeout=self.timeout, headers=self.headers, follow_redirects=True) as client:
            response = client.get(url)
            response.raise_for_status()
            return response.text
