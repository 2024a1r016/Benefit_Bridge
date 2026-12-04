"""Generate embeddings for all schemes.  Run:  python -m scripts.embed_schemes"""
from sqlalchemy import select

from app.ai.embeddings import embed_text, scheme_text
from app.db.session import SessionLocal
from app.models import Scheme


def main() -> None:
    with SessionLocal() as db:
        schemes = db.scalars(select(Scheme)).all()
        for s in schemes:
            s.embedding = embed_text(scheme_text(s))
        db.commit()
        print(f"Embedded {len(schemes)} schemes.")


if __name__ == "__main__":
    main()
