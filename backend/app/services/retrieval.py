"""Shared semantic retrieval used by both /search and /chat."""
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.ai.dogri_glossary import expand_query
from app.ai.embeddings import embed_text
from app.models import Scheme


def retrieve_schemes(
    db: Session,
    query: str,
    category: str | None = None,
    state: str | None = None,
    limit: int = 5,
    expand: bool = True,
) -> list[tuple[Scheme, float]]:
    """Return (scheme, similarity) pairs, best match first.

    similarity = 1 - cosine distance. It measures closeness of meaning,
    not eligibility.
    """
    query_vec = embed_text(expand_query(query) if expand else query)
    distance = Scheme.embedding.cosine_distance(query_vec)

    conditions = [Scheme.is_active.is_(True), Scheme.embedding.is_not(None)]
    if category:
        conditions.append(Scheme.category == category)
    if state:
        conditions.append(
            or_(
                func.cardinality(Scheme.applicable_states) == 0,
                Scheme.applicable_states.contains([state]),
            )
        )

    rows = db.execute(
        select(Scheme, distance.label("distance"))
        .where(*conditions)
        .order_by(distance)
        .limit(limit)
    ).all()

    return [(scheme, round(1 - float(dist), 4)) for scheme, dist in rows]
