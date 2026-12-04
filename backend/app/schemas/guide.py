from pydantic import BaseModel, ConfigDict, Field

from app.schemas.profile import Gender, IncomeRange, OccupationStatus
from app.schemas.recommendation import RecommendationItem


class GuideAnswers(BaseModel):
    """Answers from the questionnaire. None means 'skipped / not sure', never 'no'."""

    model_config = ConfigDict(extra="forbid")

    age: int | None = Field(default=None, ge=0, le=120)
    state: str | None = Field(default=None, max_length=80)
    occupation_status: OccupationStatus | None = None
    income_range: IncomeRange | None = None
    has_disability: bool | None = None
    gender: Gender | None = None


class GuideResult(BaseModel):
    items: list[RecommendationItem]
    answered_count: int
    schemes_checked: int
    hidden_likely_ineligible: int
    note: str
    disclaimer: str
