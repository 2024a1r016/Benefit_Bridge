from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Gender = Literal["female", "male", "other", "prefer_not_to_say"]
IncomeRange = Literal[
    "below_1_lakh", "1_to_2_5_lakh", "2_5_to_5_lakh", "5_to_8_lakh", "above_8_lakh"
]
EducationLevel = Literal[
    "none", "below_10th", "10th_pass", "12th_pass", "diploma",
    "undergraduate", "postgraduate", "doctorate",
]
OccupationStatus = Literal[
    "student", "unemployed", "farmer", "salaried", "self_employed",
    "daily_wage_worker", "homemaker", "retired", "other",
]
SocialCategory = Literal["general", "obc", "sc", "st", "ews", "prefer_not_to_say"]
Circumstance = Literal[
    "single_parent", "widow", "orphan", "below_poverty_line",
    "rural_household", "migrant_worker", "caregiver_of_elderly",
]
Interest = Literal[
    "education", "employment", "healthcare", "housing", "agriculture",
    "senior_citizens", "entrepreneurship", "women_child", "financial",
]


class ProfileBase(BaseModel):
    """Every field is optional. A missing value means 'not provided', never 'no'."""

    model_config = ConfigDict(extra="forbid")

    date_of_birth: date | None = None
    gender: Gender | None = None
    state: str | None = Field(default=None, max_length=80)
    district: str | None = Field(default=None, max_length=80)
    income_range: IncomeRange | None = None
    education_level: EducationLevel | None = None
    occupation_status: OccupationStatus | None = None
    is_student: bool | None = None
    household_size: int | None = Field(default=None, ge=1, le=50)
    social_category: SocialCategory | None = None  # optional, sensitive
    has_disability: bool | None = None  # optional, sensitive
    household_circumstances: list[Circumstance] = Field(default_factory=list, max_length=10)
    interests: list[Interest] = Field(default_factory=list, max_length=10)

    @field_validator("date_of_birth")
    @classmethod
    def check_dob(cls, v: date | None) -> date | None:
        if v is None:
            return v
        if v > date.today():
            raise ValueError("Date of birth cannot be in the future")
        if v.year < 1900:
            raise ValueError("Date of birth is not realistic")
        return v

    @field_validator("state", "district")
    @classmethod
    def clean_text(cls, v: str | None) -> str | None:
        if v is None:
            return v
        v = v.strip()
        return v or None

    @field_validator("household_circumstances", "interests")
    @classmethod
    def dedupe(cls, v: list[str] | None) -> list[str]:
        return list(dict.fromkeys(v or []))


class ProfileCreate(ProfileBase):
    pass


class ProfileUpdate(ProfileBase):
    """Only fields actually sent are changed (see exclude_unset in the router)."""


class ProfileRead(ProfileBase):
    model_config = ConfigDict(from_attributes=True, extra="ignore")

    id: int
    user_id: int
