"""Aggregate usage numbers for admins. Counts only, no personal details."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import ApplicationTracking, CitizenProfile, SavedScheme, Scheme, User
from app.services.dashboard import STATUSES

NOTE = "Aggregate counts only. No personal details are shown here."
TOP_N = 5


def zero_fill(rows, keys) -> dict[str, int]:
    """Turn (key, count) rows into a dict that includes every key, even at 0."""
    counts = {key: 0 for key in keys}
    for key, count in rows:
        counts[key] = count
    return counts


def _count(db: Session, stmt) -> int:
    return db.scalar(stmt) or 0


def _group_counts(db: Session, column, *conditions) -> dict[str, int]:
    stmt = select(column, func.count())
    if conditions:
        stmt = stmt.where(*conditions)
    stmt = stmt.group_by(column)
    return {
        (key if key is not None else "unknown"): count
        for key, count in db.execute(stmt).all()
    }


def build_admin_stats(db: Session) -> dict:
    active = Scheme.is_active.is_(True)

    users = {
        "total": _count(db, select(func.count()).select_from(User)),
        "active": _count(
            db, select(func.count()).select_from(User).where(User.is_active.is_(True))
        ),
        "admins": _count(
            db, select(func.count()).select_from(User).where(User.role == "admin")
        ),
    }

    schemes = {
        "total_active": _count(db, select(func.count()).select_from(Scheme).where(active)),
        "missing_embeddings": _count(
            db,
            select(func.count())
            .select_from(Scheme)
            .where(active, Scheme.embedding.is_(None)),
        ),
        "by_verification_status": _group_counts(db, Scheme.verification_status, active),
        "by_level": _group_counts(db, Scheme.level, active),
        "by_category": _group_counts(db, Scheme.category, active),
    }

    status_rows = db.execute(
        select(ApplicationTracking.status, func.count()).group_by(ApplicationTracking.status)
    ).all()
    applications_by_status = zero_fill(status_rows, STATUSES)

    saves = func.count(SavedScheme.id)
    top_rows = db.execute(
        select(Scheme.name, saves)
        .join(SavedScheme, SavedScheme.scheme_id == Scheme.id)
        .where(active)
        .group_by(Scheme.id, Scheme.name)
        .order_by(saves.desc(), Scheme.name)
        .limit(TOP_N)
    ).all()

    activity = {
        "profiles_total": _count(db, select(func.count()).select_from(CitizenProfile)),
        "saved_schemes_total": _count(db, select(func.count()).select_from(SavedScheme)),
        "applications_total": sum(applications_by_status.values()),
        "applications_by_status": applications_by_status,
        "top_saved_schemes": [{"name": name, "saves": count} for name, count in top_rows],
    }

    return {"users": users, "schemes": schemes, "activity": activity, "note": NOTE}
