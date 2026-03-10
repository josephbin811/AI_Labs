from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import api_router
from app.core.config import settings
from app.core.db import init_db
from app.core.logging import configure_logging
from app.jobs.scheduler import scheduler_service


configure_logging()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    scheduler_service.start()
    try:
        yield
    finally:
        scheduler_service.shutdown()


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="MVP AI intelligence ingestion system built with FastAPI and PostgreSQL.",
    lifespan=lifespan,
)
app.include_router(api_router, prefix=settings.api_prefix)


@app.get("/", tags=["health"])
def healthcheck() -> dict[str, str]:
    return {"status": "ok", "app": settings.app_name}
