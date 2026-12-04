from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models import User
from app.core.config import settings
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token
from pydantic import BaseModel, Field
from app.schemas.user import LoginRequest, Token, UserCreate, UserRead

router = APIRouter(prefix="/auth", tags=["auth"])

# Hash of a dummy password, so a login for an unknown email takes about as long
# as one for a real email (prevents timing-based email discovery).
_DUMMY_HASH = hash_password("dummy-password-for-timing")


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, db: Session = Depends(get_db)) -> User:
    if db.scalar(select(User).where(User.email == data.email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists")
    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
        role="user",  # admins are never created through public registration
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists")
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(data: LoginRequest, db: Session = Depends(get_db)) -> Token:
    user = db.scalar(select(User).where(User.email == data.email))
    if user is None:
        verify_password(data.password, _DUMMY_HASH)
        ok = False
    else:
        ok = bool(user.hashed_password) and verify_password(data.password, user.hashed_password) and user.is_active
    if not ok:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=create_access_token(user.id))


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(_: User = Depends(get_current_user)) -> Response:
    # Tokens are stateless; the frontend discards the token on logout.
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/me", response_model=UserRead)
def me(user: User = Depends(get_current_user)) -> User:
    return user


class GoogleLoginRequest(BaseModel):
    credential: str = Field(min_length=20, max_length=4096)


@router.post("/google", response_model=Token)
def google_login(data: GoogleLoginRequest, db: Session = Depends(get_db)) -> Token:
    """Sign in with a Google ID token (from the 'Sign in with Google' button).

    The token is verified with Google's public keys and must be issued for OUR
    client ID. We only accept emails that Google says are verified.
    """
    if not settings.google_client_id:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Google sign-in is not configured")
    try:
        info = google_id_token.verify_oauth2_token(
            data.credential,
            google_requests.Request(),
            settings.google_client_id,
            clock_skew_in_seconds=10,
        )
    except ValueError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Google sign-in could not be verified")
    if not info.get("email_verified") or not info.get("email"):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Your Google email is not verified")

    sub = str(info["sub"])
    email = str(info["email"]).lower()
    name = (info.get("name") or email.split("@")[0]).strip()[:120] or "Google user"

    user = db.scalar(select(User).where(User.google_sub == sub))
    if user is None:
        user = db.scalar(select(User).where(User.email == email))
        if user is not None:
            user.google_sub = sub  # same verified email: link the accounts
        else:
            user = User(email=email, hashed_password=None, google_sub=sub, full_name=name, role="user")
            db.add(user)
    if not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "This account is disabled")
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Could not sign you in. Please try again")
    db.refresh(user)
    return Token(access_token=create_access_token(user.id))