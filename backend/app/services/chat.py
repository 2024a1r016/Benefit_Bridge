"""Template-based chat answer builder (no LLM needed).

Rules this module follows:
- It only uses fields stored in scheme records (name, description, URLs, status).
- It never invents deadlines, fees or policies.
- If nothing relevant is found, it says so clearly.

Field names match the Scheme model: short_description, detailed_benefits,
info_url, application_url, verification_status.
"""
from typing import Any

# Hits with similarity below this are treated as "not relevant".
# This is a tunable number, not a probability.
MIN_SIMILARITY = 0.45
MAX_SOURCES = 3
MAX_TEXT_CHARS = 300

DISCLAIMER = (
    "This is general information only, not an official eligibility decision. "
    "Please confirm details on the official website."
)

DEADLINE_WORDS = (
    "deadline",
    "last date",
    "due date",
    "closing date",
    "apply by",
    "when does",
)


def _first(data: dict, *keys: str) -> Any:
    """Return the first non-empty value among the given keys."""
    for key in keys:
        value = data.get(key)
        if value:
            return value
    return None


def _shorten(text: str, limit: int = MAX_TEXT_CHARS) -> str:
    text = " ".join(str(text).split())
    if len(text) <= limit:
        return text
    return text[: limit - 3].rstrip() + "..."


def _asks_about_deadline(question: str) -> bool:
    q = question.lower()
    return any(word in q for word in DEADLINE_WORDS)


def build_template_answer(question: str, hits: list[dict]) -> dict:
    """Build an answer from search hits.

    Each hit looks like {"similarity": 0.55, "scheme": {...scheme fields...}}.
    """
    relevant = [
        h for h in hits if (h.get("similarity") or 0) >= MIN_SIMILARITY
    ][:MAX_SOURCES]

    if not relevant:
        return {
            "found": False,
            "answer_mode": "template",
            "answer": (
                "I could not find a scheme in our database that matches your "
                "question. Try different words, or browse the scheme list. "
                + DISCLAIMER
            ),
            "sources": [],
            "disclaimer": DISCLAIMER,
        }

    lines = ["Here are the schemes in our database that best match your question:", ""]
    sources = []
    any_unverified = False

    for number, hit in enumerate(relevant, start=1):
        scheme = hit.get("scheme", hit)
        name = scheme.get("name") or "Unnamed scheme"
        status = scheme.get("verification_status") or "unverified"
        info_url = scheme.get("info_url") or None
        apply_url = scheme.get("application_url") or None
        summary = _first(scheme, "short_description", "detailed_benefits")

        if status != "verified":
            any_unverified = True

        lines.append(f"{number}. {name}")
        if summary:
            lines.append(f"   About: {_shorten(summary)}")
        else:
            lines.append("   About: No description is stored for this scheme.")

        if info_url:
            lines.append(f"   More information: {info_url}")
        if apply_url:
            lines.append(f"   Apply: {apply_url}")
        if not info_url and not apply_url:
            lines.append("   Official URL is not available in our records.")

        if status == "verified":
            lines.append("   Verification: verified against an official source.")
        else:
            lines.append(
                "   Verification: unverified (not checked against official sources yet)."
            )
        lines.append("")

        sources.append(
            {
                "name": name,
                "official_url": info_url or apply_url,
                "verification_status": status,
                "similarity": round(float(hit.get("similarity") or 0), 3),
            }
        )

    if _asks_about_deadline(question):
        lines.append(
            "About deadlines: our records do not store application deadlines, "
            "so I cannot tell you one. Please check the official website."
        )
        lines.append("")

    if any_unverified:
        lines.append(
            "Note: some of these records are not yet verified against official "
            "sources, so please confirm details on the official website before acting."
        )
        lines.append("")

    lines.append(DISCLAIMER)

    return {
        "found": True,
        "answer_mode": "template",
        "answer": "\n".join(lines),
        "sources": sources,
        "disclaimer": DISCLAIMER,
    }
