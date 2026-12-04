import os
import re

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session, undefer

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import User, UserDocument
from app.schemas.document import DocumentRead

router = APIRouter(prefix="/documents", tags=["documents"])

MAX_BYTES = 3 * 1024 * 1024  # 3 MB

# Aadhaar is deliberately NOT here: we do not store Aadhaar copies.
DOC_TYPES = {
    "marksheet_10",
    "marksheet_12",
    "income_certificate",
    "caste_certificate",
    "domicile_certificate",
    "disability_certificate",
    "bank_passbook",
}


def _detect_type(data: bytes) -> str | None:
    """Decide the file type from its first bytes, not from the name or the browser."""
    if data.startswith(b"%PDF-"):
        return "application/pdf"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    return None


def _clean_name(raw: str | None) -> str:
    name = os.path.basename((raw or "").replace("\\", "/")).strip()
    name = re.sub(r"[^\w.\- ()]", "_", name)[:200]
    return name or "document"


@router.get("", response_model=list[DocumentRead])
def list_documents(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    stmt = select(UserDocument).where(UserDocument.user_id == user.id).order_by(UserDocument.doc_type)
    return list(db.scalars(stmt))


@router.post("", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
def upload_document(
    doc_type: str = Form(...),
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if doc_type not in DOC_TYPES:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Unknown document type")
    data = file.file.read(MAX_BYTES + 1)
    if not data:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "The file is empty")
    if len(data) > MAX_BYTES:
        raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, "File is too large (limit 3 MB)")
    content_type = _detect_type(data)
    if content_type is None:
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "Only PDF, JPG or PNG files are accepted")

    doc = db.scalar(
        select(UserDocument).where(UserDocument.user_id == user.id, UserDocument.doc_type == doc_type)
    )
    if doc is None:
        doc = UserDocument(user_id=user.id, doc_type=doc_type)
        db.add(doc)
    doc.filename = _clean_name(file.filename)
    doc.content_type = content_type
    doc.size_bytes = len(data)
    doc.data = data
    db.commit()
    db.refresh(doc)
    return doc


@router.get("/{doc_id}/file")
def download_document(doc_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    stmt = (
        select(UserDocument)
        .options(undefer(UserDocument.data))
        .where(UserDocument.id == doc_id, UserDocument.user_id == user.id)
    )
    doc = db.scalar(stmt)
    if doc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Document not found")
    return Response(
        content=bytes(doc.data),
        media_type=doc.content_type,
        headers={
            "Content-Disposition": f'inline; filename="{doc.filename}"',
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, no-store",
        },
    )


@router.delete("/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(doc_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> Response:
    doc = db.scalar(select(UserDocument).where(UserDocument.id == doc_id, UserDocument.user_id == user.id))
    if doc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Document not found")
    db.delete(doc)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
