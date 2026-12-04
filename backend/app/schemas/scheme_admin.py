from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

RuleOperator = Literal["eq", "neq", "gte", "lte", "in", "not_in"]
Level = Literal["central", "state"]
VerificationStatus = Literal["verified", "unverified", "sample"]


class RuleIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    field: str = Field(min_length=1, max_length=60)
    operator: RuleOperator
    value: Any
    description: str = Field(min_length=1, max_length=255)
    is_mandatory: bool = True


class DocumentIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=500)
    is_mandatory: bool = True


class SourceIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=255)
    url: str = Field(min_length=1, max_length=500, pattern=r"^https?://")
    source_type: str | None = Field(default=None, max_length=40)
    retrieved_on: date | None = None


class SchemeCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    slug: str = Field(min_length=1, max_length=120, pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")
    name: str = Field(min_length=1, max_length=255)
    short_description: str = Field(min_length=1)
    detailed_benefits: str | None = None
    category: str = Field(min_length=1, max_length=60)
    department: str | None = Field(default=None, max_length=255)
    level: Level
    applicable_states: list[str] = Field(default_factory=list)
    eligibility_text: str | None = None
    application_procedure: str | None = None
    application_url: str | None = Field(default=None, max_length=500, pattern=r"^https?://")
    info_url: str | None = Field(default=None, max_length=500, pattern=r"^https?://")
    last_verified_date: date | None = None
    data_source: str | None = Field(default=None, max_length=255)
    verification_status: VerificationStatus = "unverified"
    rules: list[RuleIn] = Field(default_factory=list)
    documents: list[DocumentIn] = Field(default_factory=list)
    sources: list[SourceIn] = Field(default_factory=list)

    @model_validator(mode="after")
    def verified_needs_date(self) -> "SchemeCreate":
        if self.verification_status == "verified" and self.last_verified_date is None:
            raise ValueError("A verified scheme needs a last_verified_date")
        return self


class SchemeUpdate(BaseModel):
    """Only the fields that are sent are changed."""

    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=255)
    short_description: str | None = Field(default=None, min_length=1)
    detailed_benefits: str | None = None
    category: str | None = Field(default=None, min_length=1, max_length=60)
    department: str | None = Field(default=None, max_length=255)
    level: Level | None = None
    applicable_states: list[str] | None = None
    eligibility_text: str | None = None
    application_procedure: str | None = None
    application_url: str | None = Field(default=None, max_length=500, pattern=r"^https?://")
    info_url: str | None = Field(default=None, max_length=500, pattern=r"^https?://")
    last_verified_date: date | None = None
    data_source: str | None = Field(default=None, max_length=255)
    verification_status: VerificationStatus | None = None
    is_active: bool | None = None
    rules: list[RuleIn] | None = None
    documents: list[DocumentIn] | None = None
    sources: list[SourceIn] | None = None
