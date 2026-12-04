import sys, psycopg
from dotenv import dotenv_values

SLUG = "pmay-gramin"
OLD = ["https://pmayg.nic.in", "https://pmayg.nic.in/", "http://pmayg.nic.in", "http://pmayg.nic.in/"]
NEW = "https://pmayg.dord.gov.in/"
apply = "--apply" in sys.argv

db = dotenv_values("../.env")["DATABASE_URL"].replace("+psycopg", "", 1)
with psycopg.connect(db, connect_timeout=15) as c:
    row = c.execute("select info_url, application_url from schemes where slug = %s", (SLUG,)).fetchone()
    if not row:
        print("WARNING: slug not found:", SLUG)
    else:
        i, a = row
        print(SLUG)
        print("   info_url: ", i, "->", NEW if i in OLD else "(unchanged)")
        print("   apply_url:", a, "->", NEW if a in OLD else "(unchanged)")
        if apply:
            if i in OLD:
                c.execute("update schemes set info_url = %s where slug = %s", (NEW, SLUG))
            if a in OLD:
                c.execute("update schemes set application_url = %s where slug = %s", (NEW, SLUG))
            c.commit(); print("\nApplied.")
        else:
            print("\nPreview only. Nothing was changed. Run with --apply to save.")
