"""Deterministic eligibility engine.

Pure Python: no database, no FastAPI, no AI. Input is a plain profile dict and a
list of rule dicts, so it can be tested on its own.

Core principle: an unknown profile value is NEVER treated as satisfied, and it
NEVER makes someone ineligible. It is reported as missing information.
"""
from dataclasses import dataclass, field
from datetime import date
from typing import Any

# Ordered income bands from the profile form: (lowest, highest) in rupees per year.
# None as the upper bound means "no upper limit".
INCOME_BANDS: dict[str, tuple[int, int | None]] = {
    "below_1_lakh": (0, 100_000),
    "1_to_2_5_lakh": (100_000, 250_000),
    "2_5_to_5_lakh": (250_000, 500_000),
    "5_to_8_lakh": (500_000, 800_000),
    "above_8_lakh": (800_000, None),
}

EDUCATION_ORDER = [
    "none", "below_10th", "10th_pass", "12th_pass",
    "diploma", "undergraduate", "postgraduate", "doctorate",
]

MET, NOT_MET, UNKNOWN = "met", "not_met", "unknown"

APPEARS_ELIGIBLE = "appears_eligible"
NEEDS_MORE_INFO = "needs_more_info"
LIKELY_INELIGIBLE = "likely_ineligible"
CANNOT_DETERMINE = "cannot_determine"

DISCLAIMER = (
    "Informational only. This is not an official government eligibility decision. "
    "Always confirm on the official scheme website before applying."
)


@dataclass
class RuleResult:
    field: str
    description: str
    outcome: str  # met | not_met | unknown
    is_mandatory: bool
    detail: str


@dataclass
class EligibilityResult:
    status: str
    summary: str
    rule_results: list[RuleResult] = field(default_factory=list)
    met: list[str] = field(default_factory=list)
    not_met: list[str] = field(default_factory=list)
    missing_info: list[str] = field(default_factory=list)
    to_verify: list[str] = field(default_factory=list)
    disclaimer: str = DISCLAIMER


def calculate_age(date_of_birth: date, today: date | None = None) -> int:
    today = today or date.today()
    years = today.year - date_of_birth.year
    if (today.month, today.day) < (date_of_birth.month, date_of_birth.day):
        years -= 1
    return years


def _profile_value(profile: dict[str, Any], rule_field: str, today: date | None) -> Any:
    """Return the profile value for a rule field, or None if not provided."""
    if rule_field == "age":
        dob = profile.get("date_of_birth")
        return calculate_age(dob, today) if dob else None
    if rule_field == "income":
        return profile.get("income_range")
    value = profile.get(rule_field)
    if value in ("", [], "prefer_not_to_say"):
        return None  # declining to answer counts as not provided
    return value


def _income_band(band: str) -> tuple[int, int | None] | None:
    return INCOME_BANDS.get(band)


def _check_income(operator: str, limit: Any, band: str) -> str:
    """Income rules compare the user's band against a rupee limit.

    lte: eligible only if the WHOLE band is at or below the limit -> met;
         if the limit falls inside the band we cannot tell -> unknown;
         if the whole band is above the limit -> not met.
    gte: mirror image.
    """
    bounds = _income_band(band)
    if bounds is None or not isinstance(limit, (int, float)):
        return UNKNOWN
    low, high = bounds
    if operator == "lte":
        if high is not None and high <= limit:
            return MET
        if low >= limit:
            return NOT_MET if low > limit else UNKNOWN
        return UNKNOWN
    if operator == "gte":
        if low >= limit:
            return MET
        if high is not None and high <= limit:
            return NOT_MET if high < limit else UNKNOWN
        return UNKNOWN
    return UNKNOWN


def _check_education(operator: str, required: Any, actual: str) -> str:
    if actual not in EDUCATION_ORDER:
        return UNKNOWN
    if operator in ("gte", "lte") and required in EDUCATION_ORDER:
        a, r = EDUCATION_ORDER.index(actual), EDUCATION_ORDER.index(required)
        ok = a >= r if operator == "gte" else a <= r
        return MET if ok else NOT_MET
    return UNKNOWN


def _compare(operator: str, expected: Any, actual: Any) -> str:
    try:
        if operator == "eq":
            return MET if actual == expected else NOT_MET
        if operator == "neq":
            return MET if actual != expected else NOT_MET
        if operator == "gte":
            return MET if actual >= expected else NOT_MET
        if operator == "lte":
            return MET if actual <= expected else NOT_MET
        if operator == "in":
            return MET if actual in expected else NOT_MET
        if operator == "not_in":
            return MET if actual not in expected else NOT_MET
    except TypeError:
        return UNKNOWN
    return UNKNOWN


def evaluate_rule(rule: dict[str, Any], profile: dict[str, Any], today: date | None = None) -> RuleResult:
    rule_field = rule["field"]
    operator = rule["operator"]
    expected = rule["value"]
    description = rule["description"]
    mandatory = rule.get("is_mandatory", True)

    actual = _profile_value(profile, rule_field, today)

    if actual is None:
        return RuleResult(rule_field, description, UNKNOWN, mandatory,
                          "Not provided in your profile")

    # List-valued profile fields (e.g. household circumstances): "in" means "has any of".
    if isinstance(actual, list):
        if operator == "in":
            outcome = MET if any(a in expected for a in actual) else NOT_MET
        elif operator == "not_in":
            outcome = MET if not any(a in expected for a in actual) else NOT_MET
        else:
            outcome = UNKNOWN
    elif rule_field == "income":
        outcome = _check_income(operator, expected, actual)
    elif rule_field == "education_level":
        outcome = _check_education(operator, expected, actual)
    elif rule_field == "state":
        # state rules compare case-insensitively
        exp = [s.lower() for s in expected] if isinstance(expected, list) else expected
        act = actual.lower() if isinstance(actual, str) else actual
        if isinstance(exp, str):
            exp = exp.lower()
        outcome = _compare(operator, exp, act)
    else:
        outcome = _compare(operator, expected, actual)

    detail = {
        MET: "Your profile meets this criterion",
        NOT_MET: "Your profile does not meet this criterion",
        UNKNOWN: "Cannot be decided from the information provided",
    }[outcome]
    return RuleResult(rule_field, description, outcome, mandatory, detail)


def evaluate_scheme(
    scheme: dict[str, Any],
    profile: dict[str, Any],
    today: date | None = None,
) -> EligibilityResult:
    """scheme needs: rules (list of dicts), verification_status,
    applicable_states (list), optional eligibility_text.
    """
    results = [evaluate_rule(r, profile, today) for r in scheme.get("rules", [])]

    # Treat the scheme's applicable states as one more mandatory rule.
    states = scheme.get("applicable_states") or []
    if states:
        results.append(
            evaluate_rule(
                {
                    "field": "state",
                    "operator": "in",
                    "value": states,
                    "description": "Scheme applies in: " + ", ".join(states),
                    "is_mandatory": True,
                },
                profile,
                today,
            )
        )

    met = [r.description for r in results if r.outcome == MET]
    not_met = [r.description for r in results if r.outcome == NOT_MET]
    missing = [r.description for r in results if r.outcome == UNKNOWN]

    to_verify = ["Confirm every condition on the official scheme website before applying."]
    if scheme.get("eligibility_text"):
        to_verify.append("Read the full eligibility text: some conditions may not be machine-checked.")

    mandatory_not_met = [r for r in results if r.is_mandatory and r.outcome == NOT_MET]
    mandatory_unknown = [r for r in results if r.is_mandatory and r.outcome == UNKNOWN]
    verified = scheme.get("verification_status") == "verified"

    if mandatory_not_met:
        status = LIKELY_INELIGIBLE
        summary = "Likely ineligible based on one or more known criteria."
    elif not results:
        status = CANNOT_DETERMINE
        summary = "Eligibility cannot be determined: no machine-checkable rules are recorded."
    elif mandatory_unknown:
        status = NEEDS_MORE_INFO
        summary = "Potentially eligible; additional information is needed."
    elif not verified:
        status = CANNOT_DETERMINE
        summary = (
            "Known criteria match, but this scheme's rules are not yet verified, "
            "so eligibility cannot be confirmed."
        )
        to_verify.append("This record is not officially verified in our database.")
    else:
        status = APPEARS_ELIGIBLE
        summary = "Appears eligible based on the information provided."

    return EligibilityResult(
        status=status,
        summary=summary,
        rule_results=results,
        met=met,
        not_met=not_met,
        missing_info=missing,
        to_verify=to_verify,
    )
