from fastapi import APIRouter

from app.api.routes.documents import router as documents_router
from app.api.routes.feed_entries import router as feed_entries_router
from app.api.routes.sources import router as sources_router

api_router = APIRouter()
api_router.include_router(sources_router, prefix="/sources", tags=["sources"])
api_router.include_router(feed_entries_router, prefix="/feed-entries", tags=["feed-entries"])
api_router.include_router(documents_router, prefix="/documents", tags=["documents"])
