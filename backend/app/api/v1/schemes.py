from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.ai.embeddings import scheme_text
from app.api.deps import require_admin
from app.db.session import get_db
from app.models import (
    EligibilityRule,
    Scheme,
    SchemeDocument,
    SchemeSource,
    User,
)
from app.schemas.scheme import SchemeDetail, SchemePage
from app.schemas.scheme_admin import SchemeCreate, SchemeUpdate
from app.services.reembed import needs_refresh, refresh_embedding

router = APIRouter(prefix="/schemes", tags=["schemes"])

CHILD_FIELDS = {"rules", "documents", "sources"}


def _escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _load_scheme(db: Session, scheme_id: int, only_active: bool = True) -> Scheme | None:
    stmt = (
        select(Scheme)
        .options(
            selectinload(Scheme.rules),
            selectinload(Scheme.documents),
            selectinload(Scheme.sources),
        )
        .where(Scheme.id == scheme_id)
    )
    if only_active:
        stmt = stmt.where(Scheme.is_active.is_(True))
    return db.scalar(stmt)


@router.get("", response_model=SchemePage)
def list_schemes(
    q: str | None = Query(None, max_length=200, description="Text search in name and description"),
    category: str | None = Query(None, max_length=60),
    state: str | None = Query(None, max_length=80, description="Includes all-India schemes"),
    level: Literal["central", "state"] | None = None,
    verification_status: Literal["verified", "unverified", "sample"] | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
) -> SchemePage:
    conditions = [Scheme.is_active.is_(True)]

    if q and q.strip():
        pattern = f"%{_escape_like(q.strip())}%"
        conditions.append(
            or_(
                Scheme.name.ilike(pattern, escape="\\"),
                Scheme.short_description.ilike(pattern, escape="\\"),
            )
        )
    if category:
        conditions.append(Scheme.category == category)
    if level:
        conditions.append(Scheme.level == level)
    if verification_status:
        conditions.append(Scheme.verification_status == verification_status)
    if state:
        conditions.append(
            or_(
                func.cardinality(Scheme.applicable_states) == 0,
                Scheme.applicable_states.contains([state]),
            )
        )

    total = db.scalar(select(func.count()).select_from(Scheme).where(*conditions)) or 0
    items = db.scalars(
        select(Scheme)
        .where(*conditions)
        .order_by(Scheme.name)
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return SchemePage(items=items, total=total, page=page, page_size=page_size)


@router.get("/{scheme_id}", response_model=SchemeDetail)
def get_scheme(scheme_id: int, db: Session = Depends(get_db)) -> Scheme:
    scheme = _load_scheme(db, scheme_id)
    if scheme is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Scheme not found")
    return scheme


@router.post("", response_model=SchemeDetail, status_code=status.HTTP_201_CREATED)
def create_scheme(
    data: SchemeCreate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Scheme:
    if db.scalar(select(Scheme).where(Scheme.slug == data.slug)):
        raise HTTPException(status.HTTP_409_CONFLICT, "A scheme with this slug already exists")
    payload = data.model_dump(exclude=CHILD_FIELDS)
    scheme = Scheme(**payload)
    scheme.rules = [EligibilityRule(**r.model_dump()) for r in data.rules]
    scheme.documents = [SchemeDocument(**d.model_dump()) for d in data.documents]
    scheme.sources = [SchemeSource(**s.model_dump()) for s in data.sources]
    db.add(scheme)
    db.commit()  # 1) the admin's data is saved first
    refresh_embedding(db, scheme)  # 2) then the search vector is created
    return _load_scheme(db, scheme.id, only_active=False)


@router.patch("/{scheme_id}", response_model=SchemeDetail)
def update_scheme(
    scheme_id: int,
    data: SchemeUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Scheme:
    scheme = _load_scheme(db, scheme_id, only_active=False)
    if scheme is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Scheme not found")

    changes = data.model_dump(exclude_unset=True)

    # Keep the data-honesty rule: verified always needs a date.
    new_status = changes.get("verification_status", scheme.verification_status)
    new_date = changes.get("last_verified_date", scheme.last_verified_date)
    if new_status == "verified" and new_date is None:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "A verified scheme needs a last_verified_date",
        )

    for field in ("name", "short_description", "category", "level", "applicable_states"):
        if field in changes and changes[field] is None:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_ENTITY, f"{field} cannot be null"
            )

    text_before = scheme_text(scheme)  # what the stored embedding was built from

    if "rules" in changes:
        scheme.rules.clear()
    if "documents" in changes:
        scheme.documents.clear()
    if "sources" in changes:
        scheme.sources.clear()
    if CHILD_FIELDS & changes.keys():
        db.flush()  # delete old child rows before inserting new ones

    for field, value in changes.items():
        if field in CHILD_FIELDS:
            continue
        setattr(scheme, field, value)
    if "rules" in changes:
        scheme.rules = [EligibilityRule(**r) for r in changes["rules"]]
    if "documents" in changes:
        scheme.documents = [SchemeDocument(**d) for d in changes["documents"]]
    if "sources" in changes:
        scheme.sources = [SchemeSource(**s) for s in changes["sources"]]

    db.commit()  # 1) the admin's changes are saved first
    if needs_refresh(text_before, scheme):
        refresh_embedding(db, scheme)  # 2) then the search vector follows the text
    return _load_scheme(db, scheme.id, only_active=False)


@router.delete("/{scheme_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scheme(
    scheme_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Response:
    scheme = _load_scheme(db, scheme_id, only_active=False)
    if scheme is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Scheme not found")
    scheme.is_active = False  # soft delete keeps saved schemes and tracking intact
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
