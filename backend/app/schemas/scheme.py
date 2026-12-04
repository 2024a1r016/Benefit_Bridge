from datetime import date
from typing import Any

from pydantic import BaseModel, ConfigDict


class EligibilityRuleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    field: str
    operator: str
    value: Any
    description: str
    is_mandatory: bool


class SchemeDocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    is_mandatory: bool


class SchemeSourceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    url: str
    source_type: str | None
    retrieved_on: date | None


class SchemeSummary(BaseModel):
    """Shown in list views."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name: str
    short_description: str
    category: str
    level: str
    department: str | None
    applicable_states: list[str]
    verification_status: str
    last_verified_date: date | None


class SchemeDetail(SchemeSummary):
    """Shown on the scheme details page. The embedding is never exposed."""

    detailed_benefits: str | None
    eligibility_text: str | None
    application_procedure: str | None
    application_url: str | None
    info_url: str | None
    data_source: str | None
    rules: list[EligibilityRuleRead]
    documents: list[SchemeDocumentRead]
    sources: list[SchemeSourceRead]


class SchemePage(BaseModel):
    items: list[SchemeSummary]
    total: int
    page: int
    page_size: int
