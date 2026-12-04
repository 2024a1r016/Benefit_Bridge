import sys, psycopg
from dotenv import dotenv_values

INFO = "https://scholarships.gov.in/scholarshipEligibility/"
APPLY = "https://scholarships.gov.in/otrapplication/#/login-page"
BARE = ["https://scholarships.gov.in", "https://scholarships.gov.in/"]
apply = "--apply" in sys.argv

db = dotenv_values("../.env")["DATABASE_URL"].replace("+psycopg", "", 1)
with psycopg.connect(db, connect_timeout=15) as c:
    rows = c.execute(
        "select slug, info_url, application_url from schemes "
        "where slug in ('national-scholarship-portal','pm-yasasvi-scholarship') "
        "or slug like 'post-matric-scholarship%' order by slug").fetchall()
    for slug, i, a in rows:
        print(slug)
        print("   info_url:", i, "->", INFO if i in BARE else "(unchanged)")
        print("   apply_url:", a, "->", APPLY if a in BARE else "(unchanged)")
        if apply:
            if i in BARE:
                c.execute("update schemes set info_url = %s where slug = %s", (INFO, slug))
            if a in BARE:
                c.execute("update schemes set application_url = %s where slug = %s", (APPLY, slug))
    if apply:
        c.commit(); print("\nApplied.")
    else:
        print("\nPreview only. Nothing was changed. Run with --apply to save.")
