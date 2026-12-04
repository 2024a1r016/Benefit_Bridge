"""Mark a scheme verified (or undo it) after YOU checked the official page.

  python -m scripts.verify_scheme --list
  python -m scripts.verify_scheme pm-kisan --date 2026-10-25
  python -m scripts.verify_scheme pm-kisan --date 2026-10-25 --info-url https://... --apply-url https://...
  python -m scripts.verify_scheme pm-kisan --undo

Only run the verify command after you opened the scheme's OWN official page and
the record matches it. Verified means exactly that, nothing more.
"""
import argparse
from datetime import date

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import Scheme


def check_url(value: str | None, label: str) -> None:
    if value is None:
        return
    if not value.startswith("https://") or "PASTE" in value.upper() or " " in value:
        raise SystemExit(f"{label} is not a real https:// address: {value}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("slug", nargs="?")
    p.add_argument("--date", help="date you checked, YYYY-MM-DD")
    p.add_argument("--info-url")
    p.add_argument("--apply-url")
    p.add_argument("--note", help="short note, e.g. what you corrected")
    p.add_argument("--undo", action="store_true")
    p.add_argument("--list", action="store_true")
    a = p.parse_args()

    check_url(a.info_url, "--info-url")
    check_url(a.apply_url, "--apply-url")

    with SessionLocal() as db:
        if a.list:
            rows = db.scalars(
                select(Scheme).where(Scheme.is_active.is_(True)).order_by(Scheme.id)
            ).all()
            for s in rows:
                mark = "VERIFIED  " if s.verification_status == "verified" else "unverified"
                print(f"{mark}  {s.slug}  ({s.last_verified_date or '-'})")
            n = sum(1 for s in rows if s.verification_status == "verified")
            print(f"\n{n} verified of {len(rows)} active schemes")
            return

        if not a.slug:
            raise SystemExit("Give a slug, or use --list")
        s = db.scalar(select(Scheme).where(Scheme.slug == a.slug))
        if s is None:
            raise SystemExit(f"No scheme with slug {a.slug}")

        if a.undo:
            s.verification_status = "unverified"
            s.last_verified_date = None
            db.commit()
            print(f"{a.slug}: set back to unverified (run seed_schemes to restore original text)")
            return

        if not a.date:
            raise SystemExit("--date YYYY-MM-DD is required")
        checked = date.fromisoformat(a.date)
        if checked > date.today():
            raise SystemExit("The date cannot be in the future")

        print(f"Scheme:    {s.name}")
        print(f"Info URL:  {a.info_url or s.info_url}")
        print(f"Apply URL: {a.apply_url or s.application_url}")
        print("Did you open THIS scheme's own official page and compare name,")
        print("department, description, eligibility and documents?")
        answer = input(f"Type the slug '{a.slug}' to confirm, or anything else to cancel: ")
        if answer.strip() != a.slug:
            raise SystemExit("Not verified.")

        if a.info_url:
            s.info_url = a.info_url
        if a.apply_url:
            s.application_url = a.apply_url
        s.verification_status = "verified"
        s.last_verified_date = checked
        s.data_source = f"Checked against the official page on {checked.isoformat()}." + (
            f" {a.note}" if a.note else ""
        )
        for src in s.sources:
            src.retrieved_on = checked
        db.commit()
        print(f"{a.slug}: VERIFIED on {checked}")


if __name__ == "__main__":
    main()
