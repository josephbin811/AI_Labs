from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import settings
from app.jobs.run_document_fetch import run_document_fetch_job
from app.jobs.run_feed_ingestion import run_feed_ingestion_job


class SchedulerService:
    def __init__(self) -> None:
        self._scheduler = BackgroundScheduler(
            daemon=True,
            job_defaults={"coalesce": True, "max_instances": 1},
        )
        self._configured = False

    def start(self) -> None:
        if not self._configured:
            self._scheduler.add_job(
                run_feed_ingestion_job,
                "interval",
                minutes=settings.feed_ingestion_job_minutes,
                id="feed-ingestion-job",
                replace_existing=True,
            )
            self._scheduler.add_job(
                run_document_fetch_job,
                "interval",
                minutes=settings.document_fetch_job_minutes,
                id="document-fetch-job",
                replace_existing=True,
            )
            self._configured = True

        if not self._scheduler.running:
            self._scheduler.start()

    def shutdown(self) -> None:
        if self._scheduler.running:
            self._scheduler.shutdown(wait=False)


scheduler_service = SchedulerService()
