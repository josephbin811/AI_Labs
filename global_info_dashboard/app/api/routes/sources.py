import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models.source import Source
from app.repositories.source_repository import SourceRepository
from app.schemas.source import SourceCreate, SourceRead, SourceUpdate
from app.services.feed_ingestor import FeedIngestorService

router = APIRouter()


@router.get("", response_model=list[SourceRead])
def list_sources(
    active_only: bool = Query(False),
    db: Session = Depends(get_db),
) -> list[Source]:
    repository = SourceRepository(db)
    if active_only:
        return repository.list_active()
    return repository.list_all()


@router.post("", response_model=SourceRead, status_code=status.HTTP_201_CREATED)
def create_source(payload: SourceCreate, db: Session = Depends(get_db)) -> Source:
    repository = SourceRepository(db)
    source = repository.create(payload)
    db.commit()
    db.refresh(source)
    return source


@router.get("/{source_id}", response_model=SourceRead)
def get_source(source_id: uuid.UUID, db: Session = Depends(get_db)) -> Source:
    source = SourceRepository(db).get_by_id(source_id)
    if source is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")
    return source


@router.patch("/{source_id}", response_model=SourceRead)
def update_source(
    source_id: uuid.UUID,
    payload: SourceUpdate,
    db: Session = Depends(get_db),
) -> Source:
    repository = SourceRepository(db)
    source = repository.get_by_id(source_id)
    if source is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")

    repository.update(source, payload)
    db.commit()
    db.refresh(source)
    return source


@router.post("/{source_id}/ingest", response_model=dict[str, int | str])
def trigger_source_ingestion(source_id: uuid.UUID, db: Session = Depends(get_db)) -> dict[str, int | str]:
    repository = SourceRepository(db)
    source = repository.get_by_id(source_id)
    if source is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")

    result = FeedIngestorService(db).ingest_source(source, force=True)
    db.commit()
    return result
