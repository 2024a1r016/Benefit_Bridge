import csv, psycopg
from dotenv import dotenv_values

db = dotenv_values("../.env")["DATABASE_URL"].replace("+psycopg", "", 1)
with psycopg.connect(db, connect_timeout=15) as c:
    rows = c.execute(
        "select slug, 'info_url', info_url from schemes where info_url ilike '%missionyouth%' "
        "union all select slug, 'apply_url', application_url from schemes where application_url ilike '%missionyouth%' "
        "union all select s.slug, 'source', ss.url from scheme_sources ss join schemes s on s.id = ss.scheme_id where ss.url ilike '%missionyouth%'"
    ).fetchall()
print("Links containing 'missionyouth':", len(rows))
for r in rows: print("  ", r)

bad = ("casino", "gambl", "betting", "1win", "slots", "poker", "lottery", "adult", "porn")
hits = 0
for r in csv.DictReader(open("link_report.csv", encoding="utf-8")):
    t = (r["title"] + " " + r["final_url"]).lower()
    if any(b in t for b in bad):
        hits += 1
        print("SUSPICIOUS:", r["slug"], r["kind"], r["url"], "->", r["final_url"], "|", r["title"])
print("Suspicious pages found in last link report:", hits)
