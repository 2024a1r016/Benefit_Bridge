from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.rate_limit import RateLimiter, enforce
from app.db.session import get_db
from app.schemas.search import SearchHit, SearchRequest, SearchResponse
from app.services.retrieval import retrieve_schemes

router = APIRouter(prefix="/search", tags=["search"])

NOTE = (
    "Similarity measures how close a scheme's text is to your query in meaning. "
    "It is not a probability of being eligible."
)

search_limiter = RateLimiter(settings.search_rate_limit_per_minute, 60)


def _limit_search(request: Request) -> None:
    ip = request.client.host if request.client else "unknown"
    enforce(search_limiter, f"ip:{ip}")


@router.post("", response_model=SearchResponse, dependencies=[Depends(_limit_search)])
def semantic_search(data: SearchRequest, db: Session = Depends(get_db)) -> SearchResponse:
    pairs = retrieve_schemes(
        db, data.query, category=data.category, state=data.state, limit=data.limit
    )
    hits = [
        SearchHit(
            scheme=scheme,
            similarity=similarity,
            why=f"Closest in meaning to your query (category: {scheme.category}).",
        )
        for scheme, similarity in pairs
    ]
    return SearchResponse(query=data.query, hits=hits, note=NOTE)
