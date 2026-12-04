"""Dashboard numbers for one user. All counts come from the database.

Every query filters on the logged-in user's id, so a user only ever sees
their own numbers.
"""
from sqlalchemy import func, inspect, select
from sqlalchemy.orm import Session

from app.models import ApplicationTracking, CitizenProfile, SavedScheme, Scheme, User

# Must match the CHECK constraint on the application_tracking table.
STATUSES = ("interested", "preparing_documents", "applied", "approved", "rejected")

# Columns that are bookkeeping, not answers the citizen gives.
SKIP_PROFILE_FIELDS = {"id", "user_id", "created_at", "updated_at"}

NOTE = "These numbers describe your own activity in this app. They are not eligibility results."


def _is_filled(value) -> bool:
    if value is None:
        return False
    if isinstance(value, (str, list, tuple, set, dict)) and len(value) == 0:
        return False
    return True  # False and 0 are real answers, so they count as filled


def profile_completeness(values: dict) -> dict:
    """values maps field name -> stored value."""
    total = len(values)
    missing = [name for name, value in values.items() if not _is_filled(value)]
    filled = total - len(missing)
    percent = round(100 * filled / total) if total else 0
    return {
        "exists": True,
        "completeness_percent": percent,
        "filled_fields": filled,
        "total_fields": total,
        "missing_fields": missing,
    }


def _profile_stats(user: User) -> dict:
    profile = user.profile
    if profile is None:
        return {
            "exists": False,
            "completeness_percent": 0,
            "filled_fields": 0,
            "total_fields": 0,
            "missing_fields": [],
        }
    values = {
        col.key: getattr(profile, col.key)
        for col in inspect(CitizenProfile).mapper.column_attrs
        if col.key not in SKIP_PROFILE_FIELDS
    }
    return profile_completeness(values)


def build_dashboard(db: Session, user: User) -> dict:
    total_schemes = db.scalar(
        select(func.count()).select_from(Scheme).where(Scheme.is_active.is_(True))
    )
    saved_count = db.scalar(
        select(func.count())
        .select_from(SavedScheme)
        .join(Scheme, SavedScheme.scheme_id == Scheme.id)
        .where(SavedScheme.user_id == user.id, Scheme.is_active.is_(True))
    )
    rows = db.execute(
        select(ApplicationTracking.status, func.count())
        .where(ApplicationTracking.user_id == user.id)
        .group_by(ApplicationTracking.status)
    ).all()

    by_status = {status: 0 for status in STATUSES}
    for status, count in rows:
        by_status[status] = count

    return {
        "total_active_schemes": total_schemes or 0,
        "saved_schemes_count": saved_count or 0,
        "applications": {"total": sum(by_status.values()), "by_status": by_status},
        "profile": _profile_stats(user),
        "note": NOTE,
    }
