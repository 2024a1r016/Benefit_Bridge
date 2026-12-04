import sys, psycopg
from dotenv import dotenv_values

SLUG = "ddu-gky"
NEW_INFO = "https://kaushal.dord.gov.in/#/home"
apply = "--apply" in sys.argv

db = dotenv_values("../.env")["DATABASE_URL"].replace("+psycopg", "", 1)
with psycopg.connect(db, connect_timeout=15) as c:
    row = c.execute("select info_url, application_url from schemes where slug = %s", (SLUG,)).fetchone()
    if not row:
        print("WARNING: slug not found:", SLUG)
    else:
        print(SLUG)
        print("   info_url: ", row[0], "->", NEW_INFO)
        print("   apply_url:", row[1], "(not changed yet)")
        if apply:
            c.execute("update schemes set info_url = %s where slug = %s", (NEW_INFO, SLUG))
            c.commit(); print("\nApplied.")
        else:
            print("\nPreview only. Nothing was changed. Run with --apply to save.")
