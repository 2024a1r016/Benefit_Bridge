from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import Scheme, User
from app.schemas.recommendation import (
    EligibilityCheckRequest,
    EligibilityRead,
    RecommendationItem,
    RecommendationPage,
    RecommendationRequest,
    RuleResultRead,
)
from app.services.eligibility import DISCLAIMER, LIKELY_INELIGIBLE
from app.services.recommendation import (
    SCORE_NOTE,
    check_scheme,
    profile_is_complete,
    score_scheme,
)

router = APIRouter(tags=["recommendations"])


def _escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


@router.post("/eligibility/check", response_model=EligibilityRead)
def eligibility_check(
    data: EligibilityCheckRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> EligibilityRead:
    scheme = db.scalar(
        select(Scheme)
        .options(selectinload(Scheme.rules))
        .where(Scheme.id == data.scheme_id, Scheme.is_active.is_(True))
    )
    if scheme is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Scheme not found")
    result = check_scheme(scheme, user.profile)
    return EligibilityRead(
        scheme_id=scheme.id,
        scheme_name=scheme.name,
        status=result.status,
        summary=result.summary,
        rule_results=[RuleResultRead(**vars(r)) for r in result.rule_results],
        met=result.met,
        not_met=result.not_met,
        missing_info=result.missing_info,
        to_verify=result.to_verify,
        disclaimer=result.disclaimer,
    )


@router.post("/recommendations", response_model=RecommendationPage)
def recommendations(
    data: RecommendationRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RecommendationPage:
    conditions = [Scheme.is_active.is_(True)]
    if data.category:
        conditions.append(Scheme.category == data.category)
    if data.q and data.q.strip():
        pattern = f"%{_escape_like(data.q.strip())}%"
        conditions.append(
            or_(
                Scheme.name.ilike(pattern, escape="\\"),
                Scheme.short_description.ilike(pattern, escape="\\"),
            )
        )
    if data.state:
        conditions.append(
            or_(
                func.cardinality(Scheme.applicable_states) == 0,
                Scheme.applicable_states.contains([data.state]),
            )
        )

    schemes = db.scalars(
        select(Scheme)
        .options(selectinload(Scheme.rules), selectinload(Scheme.documents))
        .where(*conditions)
    ).all()

    profile = user.profile
    interests = list(profile.interests or []) if profile else []

    scored = []
    for scheme in schemes:
        result = check_scheme(scheme, profile)
        score, reasons = score_scheme(scheme, result, interests)
        scored.append((scheme, result, score, reasons))

    # Likely ineligible goes last; then by score; then by name for a stable order.
    scored.sort(key=lambda t: (t[1].status == LIKELY_INELIGIBLE, -t[2], t[0].name))

    total = len(scored)
    start = (data.page - 1) * data.page_size
    page_rows = scored[start : start + data.page_size]

    items = [
        RecommendationItem(
            scheme_id=s.id,
            slug=s.slug,
            name=s.name,
            short_description=s.short_description,
            category=s.category,
            level=s.level,
            verification_status=s.verification_status,
            last_verified_date=s.last_verified_date,
            application_url=s.application_url,
            info_url=s.info_url,
            eligibility_status=res.status,
            eligibility_summary=res.summary,
            met=res.met,
            not_met=res.not_met,
            missing_info=res.missing_info,
            relevance_score=score,
            score_reasons=reasons,
            required_documents=[d.name for d in s.documents],
        )
        for s, res, score, reasons in page_rows
    ]
    return RecommendationPage(
        items=items,
        total=total,
        page=data.page,
        page_size=data.page_size,
        profile_complete=profile_is_complete(profile),
        score_note=SCORE_NOTE,
        disclaimer=DISCLAIMER,
    )
