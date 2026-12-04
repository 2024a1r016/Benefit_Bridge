from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import ApplicationTracking, Scheme, User
from app.schemas.application import (
    ApplicationCreate,
    ApplicationRead,
    ApplicationStatus,
    ApplicationUpdate,
)

router = APIRouter(prefix="/applications", tags=["applications"])

# Ownership rule: every query below filters on user.id from the login token.
# The user id is never read from the URL or the request body. A tracker that
# belongs to someone else gives the same 404 as one that does not exist.
# This is a personal tracker only: nothing is ever sent to a government site.


def _get_own_or_404(db: Session, user: User, application_id: int) -> ApplicationTracking:
    item = db.scalar(
        select(ApplicationTracking).where(
            ApplicationTracking.id == application_id,
            ApplicationTracking.user_id == user.id,
        )
    )
    if item is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Application not found")
    return item


@router.get("", response_model=list[ApplicationRead])
def list_applications(
    status_filter: ApplicationStatus | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ApplicationTracking]:
    query = select(ApplicationTracking).where(ApplicationTracking.user_id == user.id)
    if status_filter:
        query = query.where(ApplicationTracking.status == status_filter)
    query = query.order_by(ApplicationTracking.created_at.desc(), ApplicationTracking.id.desc())
    return list(db.scalars(query).all())


@router.post("", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
def create_application(
    data: ApplicationCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApplicationTracking:
    scheme = db.get(Scheme, data.scheme_id)
    if scheme is None or not scheme.is_active:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Scheme not found")

    existing = db.scalar(
        select(ApplicationTracking).where(
            ApplicationTracking.user_id == user.id,
            ApplicationTracking.scheme_id == data.scheme_id,
        )
    )
    if existing is not None:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "You are already tracking this scheme. Use PATCH to update it.",
        )

    item = ApplicationTracking(user_id=user.id, **data.model_dump())
    db.add(item)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "You are already tracking this scheme")
    db.refresh(item)
    return item


@router.get("/{application_id}", response_model=ApplicationRead)
def get_application(
    application_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApplicationTracking:
    return _get_own_or_404(db, user, application_id)


@router.patch("/{application_id}", response_model=ApplicationRead)
def update_application(
    application_id: int,
    data: ApplicationUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApplicationTracking:
    item = _get_own_or_404(db, user, application_id)
    changes = data.model_dump(exclude_unset=True)
    if "status" in changes and changes["status"] is None:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "status cannot be null")
    for field, value in changes.items():
        setattr(item, field, value)  # sending null clears notes or applied_on
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    application_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    item = _get_own_or_404(db, user, application_id)
    db.delete(item)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
