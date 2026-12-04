from datetime import date

from sqlalchemy import CheckConstraint, Date, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class SavedScheme(TimestampMixin, Base):
    """A scheme a user shortlisted. One row per (user, scheme)."""

    __tablename__ = "saved_schemes"
    __table_args__ = (UniqueConstraint("user_id", "scheme_id", name="uq_saved_user_scheme"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    scheme_id: Mapped[int] = mapped_column(
        ForeignKey("schemes.id", ondelete="CASCADE"), index=True
    )

    user: Mapped["User"] = relationship(back_populates="saved_schemes")
    scheme: Mapped["Scheme"] = relationship()


class ApplicationTracking(TimestampMixin, Base):
    """Personal tracker only. The app never submits anything to a government site."""

    __tablename__ = "application_tracking"
    __table_args__ = (
        UniqueConstraint("user_id", "scheme_id", name="uq_tracking_user_scheme"),
        CheckConstraint(
            "status IN ('interested', 'preparing_documents', 'applied', 'approved', 'rejected')",
            name="ck_tracking_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    scheme_id: Mapped[int] = mapped_column(
        ForeignKey("schemes.id", ondelete="CASCADE"), index=True
    )
    status: Mapped[str] = mapped_column(
        String(30), default="interested", server_default="interested"
    )
    notes: Mapped[str | None] = mapped_column(Text)
    applied_on: Mapped[date | None] = mapped_column(Date)

    user: Mapped["User"] = relationship(back_populates="applications")
    scheme: Mapped["Scheme"] = relationship()
