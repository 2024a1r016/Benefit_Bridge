"""Semantic embeddings with sentence-transformers (runs locally, free)."""
from functools import lru_cache

from app.core.config import settings


@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(settings.embedding_model)


def embed_text(text: str) -> list[float]:
    vec = _model().encode(text, normalize_embeddings=True)
    return [float(x) for x in vec]


def scheme_text(scheme) -> str:
    """The text we embed: name, description, benefits, eligibility, category."""
    parts = [
        scheme.name,
        scheme.short_description,
        scheme.detailed_benefits or "",
        scheme.eligibility_text or "",
        f"Category: {scheme.category}",
    ]
    return ". ".join(p for p in parts if p)
