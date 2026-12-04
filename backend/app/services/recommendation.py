"""Glue between the database and the pure eligibility engine, plus ranking."""
from typing import Any

from app.models import CitizenProfile, Scheme
from app.services.eligibility import (
    APPEARS_ELIGIBLE,
    CANNOT_DETERMINE,
    DISCLAIMER,
    LIKELY_INELIGIBLE,
    NEEDS_MORE_INFO,
    EligibilityResult,
    evaluate_scheme,
)

SCORE_NOTE = (
    "The relevance score only orders results by how well they match your interests "
    "and known criteria. It is not a probability of being eligible."
)

STATUS_POINTS = {
    APPEARS_ELIGIBLE: 3,
    NEEDS_MORE_INFO: 2,
    CANNOT_DETERMINE: 1,
    LIKELY_INELIGIBLE: 0,
}
STATUS_LABEL = {
    APPEARS_ELIGIBLE: "Appears eligible",
    NEEDS_MORE_INFO: "Needs more information",
    CANNOT_DETERMINE: "Cannot be determined",
    LIKELY_INELIGIBLE: "Likely ineligible",
}


def profile_to_dict(profile: CitizenProfile | None) -> dict[str, Any]:
    if profile is None:
        return {}
    return {
        "date_of_birth": profile.date_of_birth,
        "gender": profile.gender,
        "state": profile.state,
        "district": profile.district,
        "income_range": profile.income_range,
        "education_level": profile.education_level,
        "occupation_status": profile.occupation_status,
        "is_student": profile.is_student,
        "household_size": profile.household_size,
        "social_category": profile.social_category,
        "has_disability": profile.has_disability,
        "household_circumstances": list(profile.household_circumstances or []),
        "interests": list(profile.interests or []),
    }


def scheme_to_dict(scheme: Scheme) -> dict[str, Any]:
    return {
        "rules": [
            {
                "field": r.field,
                "operator": r.operator,
                "value": r.value,
                "description": r.description,
                "is_mandatory": r.is_mandatory,
            }
            for r in scheme.rules
        ],
        "verification_status": scheme.verification_status,
        "applicable_states": list(scheme.applicable_states or []),
        "eligibility_text": scheme.eligibility_text,
    }


def check_scheme(scheme: Scheme, profile: CitizenProfile | None) -> EligibilityResult:
    return evaluate_scheme(scheme_to_dict(scheme), profile_to_dict(profile))


def score_scheme(
    scheme: Scheme, result: EligibilityResult, interests: list[str]
) -> tuple[int, list[str]]:
    score = 0
    reasons: list[str] = []
    if scheme.category in interests:
        score += 3
        reasons.append(f"Matches your interest: {scheme.category} (+3)")
    points = STATUS_POINTS[result.status]
    if points:
        score += points
        reasons.append(f"{STATUS_LABEL[result.status]} (+{points})")
    else:
        reasons.append(f"{STATUS_LABEL[result.status]} (+0)")
    if scheme.verification_status == "verified":
        score += 1
        reasons.append("Officially verified record (+1)")
    return score, reasons


def profile_is_complete(profile: CitizenProfile | None) -> bool:
    """True when the key fields used by most rules are provided."""
    if profile is None:
        return False
    return all(
        [
            profile.date_of_birth,
            profile.state,
            profile.income_range,
            profile.occupation_status,
        ]
    )


__all__ = [
    "DISCLAIMER",
    "SCORE_NOTE",
    "check_scheme",
    "profile_is_complete",
    "profile_to_dict",
    "score_scheme",
]
