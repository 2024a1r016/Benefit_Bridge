from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.scheme import SchemeSummary


class SavedSchemeCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scheme_id: int = Field(ge=1)


class SavedSchemeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    scheme_id: int
    created_at: datetime
    scheme: SchemeSummary
