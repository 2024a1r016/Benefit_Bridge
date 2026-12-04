import sys, psycopg
from dotenv import dotenv_values

SLUGS = ["atal-pension-yojana", "pm-suraksha-bima-yojana", "pm-jeevan-jyoti-bima-yojana"]
NEW = "https://www.jansuraksha.gov.in/Forms.aspx"
apply = "--apply" in sys.argv

db = dotenv_values("../.env")["DATABASE_URL"].replace("+psycopg", "", 1)
with psycopg.connect(db, connect_timeout=15) as c:
    rows = c.execute("select slug, application_url from schemes where slug = any(%s) order by slug", (SLUGS,)).fetchall()
    found = {s for s, _ in rows}
    for slug, old in rows:
        print(f"apply_url  {slug}: {old}  ->  {NEW}")
    for s in SLUGS:
        if s not in found:
            print(f"WARNING: slug not found: {s}")
    if apply and rows:
        c.execute("update schemes set application_url = %s where slug = any(%s)", (NEW, SLUGS))
        c.commit()
        print("\nApplied.")
    else:
        print("\nPreview only. Nothing was changed. Run with --apply to save.")
