import csv
from collections import defaultdict
from urllib.parse import urlparse

by = defaultdict(lambda: {"slugs": set(), "kinds": set()})
info = {}
for r in csv.DictReader(open("link_report.csv", encoding="utf-8")):
    u = r["url"]
    by[u]["slugs"].add(r["slug"]); by[u]["kinds"].add(r["kind"])
    info[u] = r

def classify(r):
    if r["error"]: return "ERROR"
    st = int(r["status"])
    if st in (401, 403, 429): return "BLOCKED (maybe the checker, not the link)"
    if not (200 <= st < 400): return "DEAD HTTP " + str(st)
    a, b = urlparse(r["url"]), urlparse(r["final_url"])
    if a.path.strip("/") and not b.path.strip("/"): return "REDIRECTS TO HOMEPAGE"
    return ""

groups = defaultdict(list)
for u, r in info.items():
    c = classify(r)
    if c: groups[c].append(u)

lines = []
for c, us in sorted(groups.items()):
    lines.append(f"\n== {c}: {len(us)} unique links ==")
    for u in us:
        r = info[u]
        lines.append(f"{u}\n   -> {r['final_url']} | {r['title']} | {r['error']}\n   used by {len(by[u]['slugs'])} scheme(s): {', '.join(sorted(by[u]['slugs']))[:150]}")
total = sum(len(v) for v in groups.values())
lines.insert(0, f"{total} of {len(info)} unique links need a look")
open("handoff25_unique.txt", "w", encoding="utf-8").write("\n".join(lines))
print(lines[0])
for c, us in sorted(groups.items()): print(c, len(us))
