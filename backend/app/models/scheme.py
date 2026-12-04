from datetime import date

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
    Index,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

EMBEDDING_DIM = 384  # matches sentence-transformers/all-MiniLM-L6-v2


class Scheme(TimestampMixin, Base):
    """One government scheme. Machine-checkable criteria live in eligibility_rules."""

    __tablename__ = "schemes"
    __table_args__ = (
        CheckConstraint("level IN ('central', 'state')", name="ck_schemes_level"),
        CheckConstraint(
            "verification_status IN ('verified', 'unverified', 'sample')",
            name="ck_schemes_verification_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    short_description: Mapped[str] = mapped_column(Text)
    detailed_benefits: Mapped[str | None] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(60), index=True)
    department: Mapped[str | None] = mapped_column(String(255))
    level: Mapped[str] = mapped_column(String(20), index=True)
    # Empty list means "applies in all states".
    applicable_states: Mapped[list[str]] = mapped_column(
        ARRAY(String), default=list, server_default=text("'{}'")
    )
    eligibility_text: Mapped[str | None] = mapped_column(Text)  # human-readable rules
    application_procedure: Mapped[str | None] = mapped_column(Text)
    application_url: Mapped[str | None] = mapped_column(String(500))
    info_url: Mapped[str | None] = mapped_column(String(500))
    last_verified_date: Mapped[date | None] = mapped_column(Date)
    data_source: Mapped[str | None] = mapped_column(String(255))
    verification_status: Mapped[str] = mapped_column(
        String(20), default="unverified", server_default="unverified", index=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")
    embedding: Mapped[list[float] | None] = mapped_column(Vector(EMBEDDING_DIM))

    rules: Mapped[list["EligibilityRule"]] = relationship(
        back_populates="scheme", cascade="all, delete-orphan"
    )
    documents: Mapped[list["SchemeDocument"]] = relationship(
        back_populates="scheme", cascade="all, delete-orphan"
    )
    sources: Mapped[list["SchemeSource"]] = relationship(
        back_populates="scheme", cascade="all, delete-orphan"
    )


class EligibilityRule(Base):
    """One machine-evaluable criterion, e.g. field='age', operator='gte', value=18."""

    __tablename__ = "eligibility_rules"
    __table_args__ = (
        CheckConstraint(
            "operator IN ('eq', 'neq', 'gte', 'lte', 'in', 'not_in')",
            name="ck_eligibility_rules_operator",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    scheme_id: Mapped[int] = mapped_column(
        ForeignKey("schemes.id", ondelete="CASCADE"), index=True
    )
    field: Mapped[str] = mapped_column(String(60))  # e.g. age, income, state, occupation
    operator: Mapped[str] = mapped_column(String(10))
    value: Mapped[dict | list | int | str | bool] = mapped_column(JSONB)  # flexible by nature
    description: Mapped[str] = mapped_column(String(255))  # shown to the user
    is_mandatory: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")

    scheme: Mapped["Scheme"] = relationship(back_populates="rules")


class SchemeDocument(Base):
    """A document an applicant is asked to provide."""

    __tablename__ = "scheme_documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    scheme_id: Mapped[int] = mapped_column(
        ForeignKey("schemes.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(String(500))
    is_mandatory: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")

    scheme: Mapped["Scheme"] = relationship(back_populates="documents")


class SchemeSource(Base):
    """Where a scheme's information came from (official portal, gazette, PDF...)."""

    __tablename__ = "scheme_sources"
    __table_args__ = (Index("ix_scheme_sources_scheme_url", "scheme_id", "url", unique=True),)

    id: Mapped[int] = mapped_column(primary_key=True)
    scheme_id: Mapped[int] = mapped_column(
        ForeignKey("schemes.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(255))
    url: Mapped[str] = mapped_column(String(500))
    source_type: Mapped[str | None] = mapped_column(String(40))  # portal, pdf, gazette...
    retrieved_on: Mapped[date | None] = mapped_column(Date)

    scheme: Mapped["Scheme"] = relationship(back_populates="sources")
