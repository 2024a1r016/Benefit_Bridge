from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from app.schemas.application import ApplicationCreate, ApplicationUpdate


def test_status_defaults_to_interested():
    assert ApplicationCreate(scheme_id=1).status == "interested"


def test_invalid_status_is_rejected():
    with pytest.raises(ValidationError):
        ApplicationCreate(scheme_id=1, status="won_the_lottery")


def test_extra_fields_are_rejected():
    # A client cannot smuggle in a user_id to track on someone else's behalf.
    with pytest.raises(ValidationError):
        ApplicationCreate(scheme_id=1, user_id=99)


def test_future_applied_date_is_rejected():
    tomorrow = date.today() + timedelta(days=1)
    with pytest.raises(ValidationError):
        ApplicationCreate(scheme_id=1, applied_on=tomorrow)


def test_notes_too_long_is_rejected():
    with pytest.raises(ValidationError):
        ApplicationUpdate(notes="x" * 2001)


def test_update_only_contains_fields_that_were_sent():
    data = ApplicationUpdate(notes="Documents ready")
    assert data.model_dump(exclude_unset=True) == {"notes": "Documents ready"}
