"""Checks every seed file before it is loaded.  Run:  python -m scripts.check_seed

Stops (exit code 1) if a record is malformed, a slug repeats, a URL is not
http(s), or a record claims to be verified. Verification has to be done by hand,
so seed files may only contain 'unverified' records.
"""
import json
import sys
from pathlib import Path

SEED_DIR = Path(__file__).resolve().parents[2] / "data" / "seed"
REQUIRED = ["slug", "name", "short_description", "category", "level"]
LEVELS = {"central", "state"}


def main() -> int:
    problems: list[str] = []
    slugs: dict[str, str] = {}
    total = 0

    for path in sorted(SEED_DIR.glob("schemes_*.json")):
        try:
            records = json.loads(path.read_text(encoding="utf-8-sig"))
        except Exception as exc:
            problems.append(f"{path.name}: cannot be read as JSON ({exc})")
            continue
        if not isinstance(records, list):
            problems.append(f"{path.name}: top level must be a list")
            continue

        for index, rec in enumerate(records, start=1):
            total += 1
            label = f"{path.name} #{index} ({rec.get('slug', '?')})"
            for key in REQUIRED:
                if not rec.get(key):
                    problems.append(f"{label}: missing {key}")
            if rec.get("level") not in LEVELS:
                problems.append(f"{label}: level must be central or state")
            if rec.get("verification_status") != "unverified":
                problems.append(f"{label}: seed files may only contain unverified records")
            if rec.get("last_verified_date"):
                problems.append(f"{label}: remove last_verified_date, verification is done by hand")
            slug = rec.get("slug")
            if slug in slugs:
                problems.append(f"{label}: slug already used in {slugs[slug]}")
            elif slug:
                slugs[slug] = path.name
            for key in ("application_url", "info_url"):
                value = rec.get(key)
                if value is not None and not str(value).startswith(("http://", "https://")):
                    problems.append(f"{label}: {key} must start with http:// or https://")
            for src in rec.get("sources", []):
                if not str(src.get("url", "")).startswith(("http://", "https://")):
                    problems.append(f"{label}: a source URL is not http(s)")

    if problems:
        print("PROBLEMS FOUND:")
        for item in problems:
            print(" -", item)
        return 1
    print(f"OK: {total} records in {len(list(SEED_DIR.glob('schemes_*.json')))} files, {len(slugs)} unique slugs, all unverified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
