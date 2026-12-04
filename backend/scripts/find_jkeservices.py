import psycopg
from dotenv import dotenv_values

db = dotenv_values("../.env")["DATABASE_URL"].replace("+psycopg", "", 1)
with psycopg.connect(db, connect_timeout=15) as c:
    rows = c.execute(
        "select slug, 'info_url', info_url from schemes where info_url ilike '%jkeservices%' "
        "union all select slug, 'apply_url', application_url from schemes where application_url ilike '%jkeservices%' "
        "union all select s.slug, 'source', ss.url from scheme_sources ss join schemes s on s.id = ss.scheme_id where ss.url ilike '%jkeservices%'"
    ).fetchall()
    for r in rows: print(r)
    print(len(rows), "rows")
