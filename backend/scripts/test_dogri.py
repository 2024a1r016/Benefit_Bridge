"""Tests typed queries in several languages against the real database.

Run from the backend folder:  python -m scripts.test_dogri
Reads scripts\queries_multilingual.txt. Line format:  group => regex => query
A query PASSES when the top result's name matches the regex AND its similarity
is at least the app's cut-off (0.45).
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

from app.db.session import SessionLocal
from app.services.chat import MIN_SIMILARITY as CUTOFF
from app.services.retrieval import retrieve_schemes

FILE = Path(__file__).resolve().parent / "queries_multilingual.txt"
USE_GLOSSARY = "--no-glossary" not in sys.argv


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    print("Dogri glossary:", "ON" if USE_GLOSSARY else "OFF")
    tests = []
    for line in FILE.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("=>")]
        if len(parts) != 3:
            print("Skipping a badly formed line:", line)
            continue
        tests.append(parts)

    tally = defaultdict(lambda: [0, 0])  # group -> [passed, total]
    with SessionLocal() as db:
        for group, pattern, query in tests:
            hits = retrieve_schemes(db, query, limit=3, expand=USE_GLOSSARY)
            passed = bool(
                hits
                and hits[0][1] >= CUTOFF
                and re.search(pattern, hits[0][0].name, re.IGNORECASE)
            )
            tally[group][1] += 1
            tally[group][0] += int(passed)
            print(f"[{'PASS' if passed else 'FAIL'}] ({group}) {query}")
            for scheme, similarity in hits:
                print(f"      {similarity:.2f}  {scheme.name}")

    print()
    for group, (ok, total) in tally.items():
        print(f"{group}: {ok} of {total} passed")


if __name__ == "__main__":
    main()
