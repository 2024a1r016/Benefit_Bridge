from datetime import date

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.rate_limit import RateLimiter, enforce
from app.db.session import get_db
from app.models import Scheme
from app.schemas.guide import GuideAnswers, GuideResult
from app.schemas.recommendation import RecommendationItem
from app.services.eligibility import DISCLAIMER, LIKELY_INELIGIBLE, evaluate_scheme
from app.services.recommendation import SCORE_NOTE, scheme_to_dict, score_scheme

router = APIRouter(prefix="/guide", tags=["guide"])

MAX_ITEMS = 20

guide_limiter = RateLimiter(settings.search_rate_limit_per_minute, 60)


def _limit_guide(request: Request) -> None:
    ip = request.client.host if request.client else "unknown"
    enforce(guide_limiter, f"guide:{ip}")


def answers_to_profile(data: GuideAnswers, today: date | None = None) -> dict:
    """Build a TEMPORARY in-memory profile. Nothing here is stored.

    Age is turned into 1 January of the matching year, which makes the
    engine's calculate_age return exactly the age the person told us.
    Skipped answers stay None, so the engine treats them as unknown.
    """
    today = today or date.today()
    dob = date(today.year - data.age, 1, 1) if data.age is not None else None
    state = data.state.strip() if data.state and data.state.strip() else None
    return {
        "date_of_birth": dob,
        "gender": data.gender,
        "state": state,
        "income_range": data.income_range,
        "occupation_status": data.occupation_status,
        "is_student": True if data.occupation_status == "student" else None,
        "has_disability": data.has_disability,
        "household_circumstances": [],
        "interests": [],
    }


@router.post("/match", response_model=GuideResult, dependencies=[Depends(_limit_guide)])
def guide_match(data: GuideAnswers, db: Session = Depends(get_db)) -> GuideResult:
    profile = answers_to_profile(data)
    schemes = db.scalars(
        select(Scheme)
        .options(selectinload(Scheme.rules), selectinload(Scheme.documents))
        .where(Scheme.is_active.is_(True))
    ).all()

    scored = []
    for scheme in schemes:
        result = evaluate_scheme(scheme_to_dict(scheme), profile)
        score, reasons = score_scheme(scheme, result, [])
        scored.append((scheme, result, score, reasons))

    kept = [t for t in scored if t[1].status != LIKELY_INELIGIBLE]
    hidden = len(scored) - len(kept)
    kept.sort(key=lambda t: (-t[2], t[0].name))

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
        for s, res, score, reasons in kept[:MAX_ITEMS]
    ]

    answered = sum(
        v is not None
        for v in (
            data.age, data.state, data.occupation_status,
            data.income_range, data.has_disability, data.gender,
        )
    )
    return GuideResult(
        items=items,
        answered_count=answered,
        schemes_checked=len(scored),
        hidden_likely_ineligible=hidden,
        note=SCORE_NOTE,
        disclaimer=DISCLAIMER,
    )
