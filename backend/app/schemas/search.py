from pydantic import BaseModel, ConfigDict, Field

from app.schemas.scheme import SchemeSummary


class SearchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str = Field(min_length=2, max_length=300)
    category: str | None = Field(default=None, max_length=60)
    state: str | None = Field(default=None, max_length=80)
    limit: int = Field(default=5, ge=1, le=20)


class SearchHit(BaseModel):
    scheme: SchemeSummary
    similarity: float
    why: str


class SearchResponse(BaseModel):
    query: str
    hits: list[SearchHit]
    note: str
