# Import every model here so Base.metadata (and Alembic) can see all tables.
from app.models.profile import CitizenProfile
from app.models.scheme import EligibilityRule, Scheme, SchemeDocument, SchemeSource
from app.models.tracking import ApplicationTracking, SavedScheme
from app.models.document import UserDocument
from app.models.user import User

__all__ = [
    "User",
    "CitizenProfile",
    "Scheme",
    "EligibilityRule",
    "SchemeDocument",
    "SchemeSource",
    "SavedScheme",
    "ApplicationTracking",
    "UserDocument",
]
