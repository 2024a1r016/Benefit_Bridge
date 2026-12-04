from pydantic import BaseModel


class ApplicationStats(BaseModel):
    total: int
    by_status: dict[str, int]


class ProfileStats(BaseModel):
    exists: bool
    completeness_percent: int
    filled_fields: int
    total_fields: int
    missing_fields: list[str]


class DashboardRead(BaseModel):
    total_active_schemes: int
    saved_schemes_count: int
    applications: ApplicationStats
    profile: ProfileStats
    note: str
