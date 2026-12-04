"""Counts what the database really holds, to compare against the project objectives."""
from sqlalchemy import func, select

from app.db.session import SessionLocal
from app.models import Scheme


def main() -> None:
    with SessionLocal() as db:

        def count(*conditions) -> int:
            stmt = (
                select(func.count())
                .select_from(Scheme)
                .where(Scheme.is_active.is_(True), *conditions)
            )
            return db.scalar(stmt) or 0

        rows = [
            ("Active schemes (objective: 50+)", count()),
            ("  verified (objective: verified database)", count(Scheme.verification_status == "verified")),
            ("  unverified", count(Scheme.verification_status == "unverified")),
            ("  central level", count(Scheme.level == "central")),
            ("  state level", count(Scheme.level == "state")),
            ("  Jammu and Kashmir schemes", count(Scheme.applicable_states.contains(["Jammu and Kashmir"]))),
            ("With at least one required document", count(Scheme.documents.any())),
            ("With application steps (text)", count(Scheme.application_procedure.is_not(None))),
            ("With application URL", count(Scheme.application_url.is_not(None))),
            ("With official info URL", count(Scheme.info_url.is_not(None))),
            ("With at least one source", count(Scheme.sources.any())),
            ("With eligibility rules (machine-checkable)", count(Scheme.rules.any())),
        ]
        for label, value in rows:
            print(f"{value:4d}  {label}")


if __name__ == "__main__":
    main()
