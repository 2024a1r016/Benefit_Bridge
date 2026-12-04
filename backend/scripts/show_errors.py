import csv
seen = {}
for r in csv.DictReader(open("link_report.csv", encoding="utf-8")):
    if r["error"] and r["url"] not in seen:
        seen[r["url"]] = r["error"]
kinds = {}
for u, e in seen.items():
    kinds.setdefault(e.split(":")[0], []).append(u)
print({k: len(v) for k, v in kinds.items()})
print()
for u, e in seen.items():
    print(u)
    print("    ", e)
