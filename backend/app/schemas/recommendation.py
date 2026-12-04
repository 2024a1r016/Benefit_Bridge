from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class EligibilityCheckRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scheme_id: int = Field(ge=1)


class RuleResultRead(BaseModel):
    field: str
    description: str
    outcome: str
    is_mandatory: bool
    detail: str


class EligibilityRead(BaseModel):
    scheme_id: int
    scheme_name: str
    status: str
    summary: str
    rule_results: list[RuleResultRead]
    met: list[str]
    not_met: list[str]
    missing_info: list[str]
    to_verify: list[str]
    disclaimer: str


class RecommendationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    q: str | None = Field(default=None, max_length=200)
    category: str | None = Field(default=None, max_length=60)
    state: str | None = Field(default=None, max_length=80)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1, le=50)


class RecommendationItem(BaseModel):
    scheme_id: int
    slug: str
    name: str
    short_description: str
    category: str
    level: str
    verification_status: str
    last_verified_date: date | None
    application_url: str | None
    info_url: str | None
    eligibility_status: str
    eligibility_summary: str
    met: list[str]
    not_met: list[str]
    missing_info: list[str]
    relevance_score: int
    score_reasons: list[str]
    required_documents: list[str]


class RecommendationPage(BaseModel):
    items: list[RecommendationItem]
    total: int
    page: int
    page_size: int
    profile_complete: bool
    score_note: str
    disclaimer: str
