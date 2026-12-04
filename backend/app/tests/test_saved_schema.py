import pytest
from pydantic import ValidationError

from app.schemas.saved import SavedSchemeCreate


def test_scheme_id_must_be_positive():
    with pytest.raises(ValidationError):
        SavedSchemeCreate(scheme_id=0)


def test_extra_fields_are_rejected():
    # A client cannot smuggle in a user_id to save on someone else's behalf.
    with pytest.raises(ValidationError):
        SavedSchemeCreate(scheme_id=1, user_id=99)


def test_valid_payload_is_accepted():
    assert SavedSchemeCreate(scheme_id=3).scheme_id == 3
