from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import SavedScheme, Scheme, User
from app.schemas.saved import SavedSchemeCreate, SavedSchemeRead

router = APIRouter(prefix="/saved-schemes", tags=["saved-schemes"])

# Ownership rule: every query below filters on user.id from the login token.
# The user id is never read from the URL or the request body, so one user
# cannot list, add or delete another user's saved schemes.


@router.get("", response_model=list[SavedSchemeRead])
def list_saved(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[SavedScheme]:
    rows = db.scalars(
        select(SavedScheme)
        .join(Scheme, SavedScheme.scheme_id == Scheme.id)
        .where(SavedScheme.user_id == user.id, Scheme.is_active.is_(True))
        .order_by(SavedScheme.created_at.desc(), SavedScheme.id.desc())
    ).all()
    return list(rows)


@router.post("", response_model=SavedSchemeRead, status_code=status.HTTP_201_CREATED)
def save_scheme(
    data: SavedSchemeCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SavedScheme:
    scheme = db.get(Scheme, data.scheme_id)
    if scheme is None or not scheme.is_active:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Scheme not found")

    already = db.scalar(
        select(SavedScheme).where(
            SavedScheme.user_id == user.id, SavedScheme.scheme_id == data.scheme_id
        )
    )
    if already is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Scheme is already saved")

    saved = SavedScheme(user_id=user.id, scheme_id=data.scheme_id)
    db.add(saved)
    try:
        db.commit()
    except IntegrityError:
        # Two quick clicks at once: the database unique rule catches the second.
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Scheme is already saved")
    db.refresh(saved)
    return saved


@router.delete("/{scheme_id}", status_code=status.HTTP_204_NO_CONTENT)
def unsave_scheme(
    scheme_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    saved = db.scalar(
        select(SavedScheme).where(
            SavedScheme.user_id == user.id, SavedScheme.scheme_id == scheme_id
        )
    )
    if saved is None:
        # Same answer whether it never existed or belongs to someone else.
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not saved")
    db.delete(saved)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
