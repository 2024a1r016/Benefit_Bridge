"""Keep a scheme's search embedding in step with its text.

Order of work: the caller saves the scheme first, then calls refresh_embedding.
If the embedding model fails, the scheme is still saved. Its embedding is set
to NULL so search never matches stale text, and the admin stats show it under
"missing_embeddings".
"""
import logging
from typing import Callable

from app.ai.embeddings import embed_text, scheme_text

logger = logging.getLogger(__name__)


def refresh_embedding(
    db, scheme, embed: Callable[[str], list[float]] = embed_text
) -> bool:
    """Recompute and store the embedding. Returns True if it worked."""
    try:
        vector = embed(scheme_text(scheme))
    except Exception as exc:  # never lose the admin's saved changes
        logger.warning(
            "Embedding failed for scheme %s (%s); embedding cleared.",
            getattr(scheme, "id", "?"),
            type(exc).__name__,
        )
        vector = None
    scheme.embedding = vector
    db.commit()
    return vector is not None


def needs_refresh(before_text: str, scheme) -> bool:
    """True if the embedded text changed, or the scheme has no embedding yet."""
    return scheme.embedding is None or scheme_text(scheme) != before_text
