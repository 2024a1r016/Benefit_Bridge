from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.scheme import SchemeSummary

# Must match the CHECK constraint on the application_tracking table.
ApplicationStatus = Literal[
    "interested", "preparing_documents", "applied", "approved", "rejected"
]


def _not_in_future(value: date | None) -> date | None:
    if value is not None and value > date.today():
        raise ValueError("applied_on cannot be in the future")
    return value


class ApplicationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scheme_id: int = Field(ge=1)
    status: ApplicationStatus = "interested"
    notes: str | None = Field(default=None, max_length=2000)
    applied_on: date | None = None

    _check_date = field_validator("applied_on")(_not_in_future)


class ApplicationUpdate(BaseModel):
    """All fields optional. Only the fields you send are changed."""

    model_config = ConfigDict(extra="forbid")

    status: ApplicationStatus | None = None
    notes: str | None = Field(default=None, max_length=2000)
    applied_on: date | None = None

    _check_date = field_validator("applied_on")(_not_in_future)


class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    scheme_id: int
    status: str
    notes: str | None
    applied_on: date | None
    created_at: datetime
    scheme: SchemeSummary
