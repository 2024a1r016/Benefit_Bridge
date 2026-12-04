"""Load scheme records from data/seed/schemes_*.json into the database.

Safe to run repeatedly: records are matched by slug and updated in place.
Schemes already marked verified in the database are skipped, so a re-seed
can never undo a verification.
Run from the backend folder:  python -m scripts.seed_schemes
"""
import json
from datetime import date
from pathlib import Path

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import EligibilityRule, Scheme, SchemeDocument, SchemeSource

SEED_DIR = Path(__file__).resolve().parents[2] / "data" / "seed"


def load_file(db, path: Path) -> tuple[int, int, int]:
    records = json.loads(path.read_text(encoding="utf-8-sig"))
    created = updated = skipped = 0

    for rec in records:
        rules = rec.pop("rules", [])
        documents = rec.pop("documents", [])
        sources = rec.pop("sources", [])
        if rec.get("last_verified_date"):
            rec["last_verified_date"] = date.fromisoformat(rec["last_verified_date"])

        scheme = db.scalar(select(Scheme).where(Scheme.slug == rec["slug"]))
        if scheme is None:
            scheme = Scheme(**rec)
            db.add(scheme)
            created += 1
        elif scheme.verification_status == "verified":
            skipped += 1
            continue
        else:
            for key, value in rec.items():
                setattr(scheme, key, value)
            scheme.rules.clear()
            scheme.documents.clear()
            scheme.sources.clear()
            db.flush()
            updated += 1

        scheme.rules = [EligibilityRule(**r) for r in rules]
        scheme.documents = [SchemeDocument(**d) for d in documents]
        scheme.sources = [SchemeSource(**s) for s in sources]

    return created, updated, skipped


def main() -> None:
    files = sorted(SEED_DIR.glob("schemes_*.json"))
    if not files:
        raise SystemExit(f"No seed files found in {SEED_DIR}")

    with SessionLocal() as db:
        for path in files:
            created, updated, skipped = load_file(db, path)
            extra = f", {skipped} skipped (verified)" if skipped else ""
            print(f"{path.name}: {created} created, {updated} updated{extra}")
        db.commit()
        total = db.query(Scheme).count()
    print(f"Done. Schemes in database: {total}")


if __name__ == "__main__":
    main()
