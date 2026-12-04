"""Optional LLM answer mode, with strict guards and automatic fallback.

The LLM is only used when:
  1. LLM_PROVIDER and LLM_API_KEY are configured, AND
  2. retrieval found relevant scheme records.

Guards:
  - the prompt contains ONLY the retrieved records;
  - the reply is rejected if it contains a URL that is not in those records;
  - names, links, verification status and the disclaimer are added by our
    code (a fixed footer), not by the model;
  - any error, timeout or empty reply falls back to the template answer.
"""
import json
import logging
import re
import urllib.request
from typing import Callable

from app.services.chat import (
    DISCLAIMER,
    MAX_SOURCES,
    MIN_SIMILARITY,
    build_template_answer,
)

logger = logging.getLogger(__name__)

# An LLM call takes (system_prompt, user_text) and returns the reply text.
LlmCall = Callable[[str, str], str]

SYSTEM_PROMPT = (
    "You answer questions about Indian government schemes for a citizen. "
    "Use ONLY the scheme records provided in the user message. "
    "Do not use outside knowledge. Never invent deadlines, amounts, fees, "
    "eligibility rules, policies or web links. If the records do not contain "
    "the answer, say that this information is not available in the records "
    "and suggest checking the official website. Be short and simple. "
    "Do not state that anyone is definitely eligible. "
    "Only mention a URL if it appears in the records."
)

# (label shown to the model, scheme field name)
PROMPT_FIELDS = [
    ("Name", "name"),
    ("Summary", "short_description"),
    ("Benefits", "detailed_benefits"),
    ("Eligibility text", "eligibility_text"),
    ("How to apply", "application_procedure"),
    ("More information URL", "info_url"),
    ("Application URL", "application_url"),
    ("Verification status", "verification_status"),
]
MAX_FIELD_CHARS = 600

_URL_PATTERN = re.compile(r"https?://[^\s<>\"'\)\]]+")


def _clip(value) -> str:
    text = " ".join(str(value).split())
    if len(text) <= MAX_FIELD_CHARS:
        return text
    return text[: MAX_FIELD_CHARS - 3].rstrip() + "..."


def _relevant(hits: list[dict]) -> list[dict]:
    return [h for h in hits if (h.get("similarity") or 0) >= MIN_SIMILARITY][
        :MAX_SOURCES
    ]


def build_prompt(question: str, relevant: list[dict]) -> tuple[str, str]:
    blocks = []
    for number, hit in enumerate(relevant, start=1):
        scheme = hit.get("scheme", hit)
        lines = [f"[Record {number}]"]
        for label, key in PROMPT_FIELDS:
            value = scheme.get(key)
            if value:
                lines.append(f"{label}: {_clip(value)}")
        blocks.append("\n".join(lines))
    user = (
        f"Question: {question}\n\nScheme records:\n\n" + "\n\n".join(blocks)
    )
    return SYSTEM_PROMPT, user


def _normalise_url(url: str) -> str:
    return url.rstrip(".,;:/").lower()


def _allowed_urls(relevant: list[dict]) -> set[str]:
    allowed = set()
    for hit in relevant:
        scheme = hit.get("scheme", hit)
        for key in ("info_url", "application_url"):
            if scheme.get(key):
                allowed.add(_normalise_url(scheme[key]))
    return allowed


def _footer(relevant: list[dict]) -> str:
    lines = ["Sources (from our records):"]
    any_unverified = False
    for hit in relevant:
        scheme = hit.get("scheme", hit)
        name = scheme.get("name") or "Unnamed scheme"
        status = scheme.get("verification_status") or "unverified"
        if status != "verified":
            any_unverified = True
        link = scheme.get("info_url") or scheme.get("application_url")
        link_text = link if link else "official URL not available in our records"
        lines.append(f"- {name} [{status}]: {link_text}")
    lines.append("")
    if any_unverified:
        lines.append(
            "Note: some of these records are not yet verified against official "
            "sources, so please confirm details on the official website before acting."
        )
        lines.append("")
    lines.append(DISCLAIMER)
    return "\n".join(lines)


def answer_question(
    question: str, hits: list[dict], llm_call: LlmCall | None = None
) -> dict:
    """Return a chat result. Uses the LLM only when allowed and safe."""
    template = build_template_answer(question, hits)

    # No LLM configured, or nothing relevant found: never call the LLM.
    if llm_call is None or not template["found"]:
        return template

    relevant = _relevant(hits)
    try:
        system, user = build_prompt(question, relevant)
        text = llm_call(system, user)
    except Exception as exc:  # any failure -> safe fallback
        logger.warning("LLM call failed (%s); using template answer.", type(exc).__name__)
        return template

    text = (text or "").strip()
    if not text:
        return template

    allowed = _allowed_urls(relevant)
    for url in _URL_PATTERN.findall(text):
        if _normalise_url(url) not in allowed:
            logger.warning("LLM reply contained a URL not in the records; using template.")
            return template

    return {
        **template,
        "answer_mode": "llm",
        "answer": text + "\n\n" + _footer(relevant),
    }


def make_llm_caller(
    provider: str, api_key: str, model: str, timeout: int
) -> LlmCall | None:
    """Return a function that calls the LLM, or None if not configured."""
    if (provider or "").strip().lower() != "anthropic":
        return None
    if not (api_key or "").strip() or not (model or "").strip():
        return None

    def call(system: str, user: str) -> str:
        payload = {
            "model": model,
            "max_tokens": 500,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        }
        request = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "content-type": "application/json",
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = json.loads(response.read().decode("utf-8"))
        return "".join(
            block.get("text", "")
            for block in body.get("content", [])
            if block.get("type") == "text"
        )

    return call
