from pydantic import BaseModel


class UserStats(BaseModel):
    total: int
    active: int
    admins: int


class SchemeStats(BaseModel):
    total_active: int
    missing_embeddings: int
    by_verification_status: dict[str, int]
    by_level: dict[str, int]
    by_category: dict[str, int]


class TopSaved(BaseModel):
    name: str
    saves: int


class ActivityStats(BaseModel):
    profiles_total: int
    saved_schemes_total: int
    applications_total: int
    applications_by_status: dict[str, int]
    top_saved_schemes: list[TopSaved]


class AdminStatsRead(BaseModel):
    users: UserStats
    schemes: SchemeStats
    activity: ActivityStats
    note: str
