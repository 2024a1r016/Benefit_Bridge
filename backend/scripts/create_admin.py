"""Promote an existing registered user to admin.

Admins can never be created through public registration.
Run from the backend folder:  python -m scripts.create_admin you@example.com
"""
import sys

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import User


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m scripts.create_admin <email>")
    email = sys.argv[1].strip().lower()
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == email))
        if user is None:
            raise SystemExit(f"No user found with email {email}. Register first.")
        user.role = "admin"
        db.commit()
        print(f"{email} is now an admin.")


if __name__ == "__main__":
    main()
