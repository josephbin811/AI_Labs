from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.constants import (
    DEFAULT_DOCUMENT_FETCH_BATCH_SIZE,
    DEFAULT_DOCUMENT_JOB_MINUTES,
    DEFAULT_FEED_JOB_MINUTES,
)


class Settings(BaseSettings):
    app_name: str = "AI Intelligence Ingestion MVP"
    api_prefix: str = "/api"
    log_level: str = "INFO"

    postgres_user: str = "postgres"
    postgres_password: str = "postgres"
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "intel_ingestion"
    postgres_driver: str = "psycopg2"
    database_url: str | None = None

    http_timeout_seconds: float = 20.0
    user_agent: str = "intel-ingestion-mvp/0.1"

    feed_ingestion_job_minutes: int = DEFAULT_FEED_JOB_MINUTES
    document_fetch_job_minutes: int = DEFAULT_DOCUMENT_JOB_MINUTES
    document_fetch_batch_size: int = DEFAULT_DOCUMENT_FETCH_BATCH_SIZE

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def sqlalchemy_database_uri(self) -> str:
        if self.database_url:
            return self.database_url
        return (
            f"postgresql+{self.postgres_driver}://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
