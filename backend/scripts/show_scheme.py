import sys, psycopg
from dotenv import dotenv_values

slug = sys.argv[1]
db = dotenv_values("../.env")["DATABASE_URL"].replace("+psycopg", "", 1)
with psycopg.connect(db, connect_timeout=15) as c:
    cur = c.execute("select * from schemes where slug = %s", (slug,))
    row = cur.fetchone()
    if not row:
        print("No scheme with slug", slug); sys.exit()
    cols = [d.name for d in cur.description]
    sid = row[cols.index("id")]
    print("=== schemes ===")
    for k, v in zip(cols, row):
        if k == "embedding": continue
        print(f"{k}: {str(v)[:600]}")
    tabs = c.execute(
        "select table_name from information_schema.columns "
        "where table_schema = 'public' and column_name = 'scheme_id' order by 1").fetchall()
    for (t,) in tabs:
        cur = c.execute(f'select * from "{t}" where scheme_id = %s', (sid,))
        cols = [d.name for d in cur.description]
        rows = cur.fetchall()
        print(f"\n=== {t} ({len(rows)} rows) ===")
        for r in rows:
            print("-", {k: str(v)[:300] for k, v in zip(cols, r) if k not in ("id", "scheme_id", "embedding")})
