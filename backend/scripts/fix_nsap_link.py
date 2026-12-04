import sys, psycopg
from dotenv import dotenv_values

OLD = ("https://nsap.nic.in", "https://nsap.nic.in/", "http://nsap.nic.in", "http://nsap.nic.in/",
       "https://www.nsap.nic.in", "https://www.nsap.nic.in/", "http://www.nsap.nic.in", "http://www.nsap.nic.in/")
NEW = "https://nsap.dord.gov.in/"
apply = "--apply" in sys.argv

db = dotenv_values("../.env")["DATABASE_URL"].replace("+psycopg", "", 1)
with psycopg.connect(db, connect_timeout=15) as c:
    for col in ("info_url", "application_url"):
        rows = c.execute(f"select slug, {col} from schemes where {col} = any(%s)", (list(OLD),)).fetchall()
        for slug, u in rows:
            print(f"{col:16} {slug}: {u}  ->  {NEW}")
        if apply and rows:
            c.execute(f"update schemes set {col} = %s where {col} = any(%s)", (NEW, list(OLD)))
    src = c.execute("select s.slug, ss.url from scheme_sources ss join schemes s on s.id = ss.scheme_id where ss.url = any(%s)", (list(OLD),)).fetchall()
    for slug, u in src:
        print(f"source (NOT changed) {slug}: {u}")
    if apply:
        c.commit()
        print("\nApplied.")
    else:
        print("\nPreview only. Nothing was changed. Run with --apply to save.")
