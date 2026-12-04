from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import CitizenProfile, User
from app.schemas.profile import ProfileCreate, ProfileRead, ProfileUpdate

router = APIRouter(prefix="/profile", tags=["profile"])

LIST_FIELDS = {"household_circumstances", "interests"}


def _get_profile_or_404(user: User) -> CitizenProfile:
    # The profile always comes from the logged-in user, never from an id in the URL,
    # so one user can never reach another user's profile.
    if user.profile is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Profile not found. Create one first.")
    return user.profile


@router.get("", response_model=ProfileRead)
def get_profile(user: User = Depends(get_current_user)) -> CitizenProfile:
    return _get_profile_or_404(user)


@router.post("", response_model=ProfileRead, status_code=status.HTTP_201_CREATED)
def create_profile(
    data: ProfileCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CitizenProfile:
    if user.profile is not None:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Profile already exists. Use PATCH to update it."
        )
    profile = CitizenProfile(user_id=user.id, **data.model_dump())
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.patch("", response_model=ProfileRead)
def update_profile(
    data: ProfileUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CitizenProfile:
    profile = _get_profile_or_404(user)
    for field, value in data.model_dump(exclude_unset=True).items():
        if field in LIST_FIELDS and value is None:
            value = []
        setattr(profile, field, value)  # sending null clears an optional field
    db.commit()
    db.refresh(profile)
    return profile


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def delete_profile(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    profile = _get_profile_or_404(user)
    db.delete(profile)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
