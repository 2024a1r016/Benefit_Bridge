"""Experimental Dogri support: add Hindi equivalents of known Dogri words to a search query.

The word list lives in dogri_glossary.txt (format: dogri => hindi => status).
It only affects the query text before embedding; stored scheme embeddings are untouched.
This is a small word list, not real Dogri understanding. Entries marked
'unreviewed' have not been checked by a native Dogri speaker.
"""
import unicodedata
from functools import lru_cache
from pathlib import Path

FILE = Path(__file__).resolve().parent / "dogri_glossary.txt"
STRIP = ",.;:!?()[]{}\"'\u0964\u2018\u2019\u201c\u201d"


def _norm(text: str) -> str:
    return unicodedata.normalize("NFC", text.strip())


@lru_cache(maxsize=1)
def _load() -> dict[str, str]:
    table: dict[str, str] = {}
    if not FILE.exists():
        return table
    for line in FILE.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("=>")]
        if len(parts) < 2 or not parts[0] or not parts[1]:
            continue
        table[_norm(parts[0])] = _norm(parts[1])
    return table


def expand_query(query: str) -> str:
    """Return the query plus Hindi equivalents of any known Dogri words."""
    table = _load()
    if not table:
        return query
    tokens = query.split()
    present = {_norm(t.strip(STRIP)) for t in tokens}
    extra: list[str] = []
    for token in tokens:
        hindi = table.get(_norm(token.strip(STRIP)))
        if not hindi:
            continue
        for word in hindi.split():
            if _norm(word) not in present and word not in extra:
                extra.append(word)
    return query if not extra else query + " " + " ".join(extra)
