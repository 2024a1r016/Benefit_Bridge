import csv
from collections import defaultdict
from urllib.parse import urlparse

use = defaultdict(set)
for r in csv.DictReader(open("link_report.csv", encoding="utf-8")):
    u = r["url"]
    if not urlparse(u).path.strip("/"):
        use[u].add(f'{r["slug"]}({r["kind"]})')
print(len(use), "bare-domain links (no path, so likely a homepage)\n")
for u, v in sorted(use.items()):
    print(u, "<-", len(v), "uses:", ", ".join(sorted(v))[:140])
