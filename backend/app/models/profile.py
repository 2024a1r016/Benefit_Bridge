from datetime import date

from sqlalchemy import Boolean, Date, ForeignKey, Integer, String, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class CitizenProfile(TimestampMixin, Base):
    """Voluntary citizen information. Every field except user_id is optional,
    and NULL always means 'not provided' (never treated as satisfied)."""

    __tablename__ = "citizen_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True
    )

    date_of_birth: Mapped[date | None] = mapped_column(Date)
    gender: Mapped[str | None] = mapped_column(String(30))
    state: Mapped[str | None] = mapped_column(String(80), index=True)
    district: Mapped[str | None] = mapped_column(String(80))
    income_range: Mapped[str | None] = mapped_column(String(40))
    education_level: Mapped[str | None] = mapped_column(String(60))
    occupation_status: Mapped[str | None] = mapped_column(String(60))
    is_student: Mapped[bool | None] = mapped_column(Boolean)
    household_size: Mapped[int | None] = mapped_column(Integer)
    social_category: Mapped[str | None] = mapped_column(String(40))  # optional, sensitive
    has_disability: Mapped[bool | None] = mapped_column(Boolean)  # optional, sensitive
    household_circumstances: Mapped[list[str]] = mapped_column(
        ARRAY(String), default=list, server_default=text("'{}'")
    )
    interests: Mapped[list[str]] = mapped_column(
        ARRAY(String), default=list, server_default=text("'{}'")
    )

    user: Mapped["User"] = relationship(back_populates="profile")
