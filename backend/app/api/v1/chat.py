from fastapi import APIRouter, Depends
from sqlalchemy import inspect
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.rate_limit import RateLimiter, enforce
from app.db.session import get_db
from app.models import Scheme, User
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat import MAX_SOURCES, MIN_SIMILARITY
from app.services.llm import answer_question, make_llm_caller
from app.services.recommendation import check_scheme
from app.services.retrieval import retrieve_schemes

router = APIRouter(prefix="/chat", tags=["chat"])

chat_limiter = RateLimiter(settings.chat_rate_limit_per_minute, 60)


def _limit_chat(user: User = Depends(get_current_user)) -> User:
    """Login is required (401 otherwise); then limit per user."""
    enforce(chat_limiter, f"user:{user.id}")
    return user


def scheme_to_dict(scheme: Scheme) -> dict:
    """Plain dict of the scheme's stored columns (embedding left out)."""
    return {
        col.key: getattr(scheme, col.key)
        for col in inspect(scheme).mapper.column_attrs
        if col.key != "embedding"
    }


@router.post("", response_model=ChatResponse)
def chat(
    data: ChatRequest,
    db: Session = Depends(get_db),
    user: User = Depends(_limit_chat),
) -> ChatResponse:
    # Tool 1: multilingual semantic search over the stored scheme records.
    pairs = retrieve_schemes(db, data.message, state=data.state, limit=5)
    hits = [
        {"similarity": similarity, "scheme": scheme_to_dict(scheme)}
        for scheme, similarity in pairs
    ]
    # None unless LLM_PROVIDER and LLM_API_KEY are set -> template mode.
    llm_call = make_llm_caller(
        settings.llm_provider,
        settings.llm_api_key,
        settings.llm_model,
        settings.llm_timeout_seconds,
    )
    result = answer_question(data.message, hits, llm_call)

    # The same cut-off and order that answer_question used for its sources.
    relevant = [p for p in pairs if p[1] >= MIN_SIMILARITY][:MAX_SOURCES]

    steps = [
        "Read your question and matched its meaning against our scheme "
        "records. This works across English, Hindi and Urdu."
    ]
    if not relevant:
        steps.append(
            "Nothing was close enough to your question, so I said so "
            "instead of guessing."
        )
    else:
        steps.append(f"Found {len(relevant)} close match(es) in our records.")
        # Tool 2: the rule-based eligibility engine, run on the saved profile.
        profile = user.profile
        if profile is None:
            steps.append(
                "You have no saved profile, so eligibility was not checked. "
                "Add one on the Profile page to get that."
            )
        elif len(result["sources"]) == len(relevant):
            for (scheme, _), source in zip(relevant, result["sources"]):
                outcome = check_scheme(scheme, profile)
                source["eligibility_status"] = outcome.status
                source["eligibility_summary"] = outcome.summary
            steps.append(
                "Checked each match against your saved profile with the "
                "rule-based eligibility engine. An unknown answer is never "
                "counted as met."
            )
        if result["answer_mode"] == "llm":
            steps.append(
                "An AI model phrased the answer from those records only. Any "
                "link that was not in the records would have been rejected."
            )
        else:
            steps.append(
                "Wrote the answer using only the stored records. No AI model "
                "was needed, so nothing can be invented."
            )
    result["agent_steps"] = steps
    return ChatResponse(**result)
