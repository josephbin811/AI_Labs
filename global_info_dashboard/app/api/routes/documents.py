import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models.document import Document
from app.repositories.document_repository import DocumentRepository
from app.schemas.document import DocumentRead

router = APIRouter()


@router.get("", response_model=list[DocumentRead])
def list_documents(
    source_id: uuid.UUID | None = Query(None),
    min_score: float | None = Query(None, ge=0),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> list[Document]:
    return DocumentRepository(db).list(
        source_id=source_id,
        min_score=min_score,
        limit=limit,
        offset=offset,
    )


@router.get("/{document_id}", response_model=DocumentRead)
def get_document(document_id: uuid.UUID, db: Session = Depends(get_db)) -> Document:
    document = DocumentRepository(db).get_by_id(document_id)
    if document is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    return document
