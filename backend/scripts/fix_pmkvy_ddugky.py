import sys, psycopg
from dotenv import dotenv_values

PLAN = {
    "pmkvy": {
        "info_url": (["https://www.pmkvyofficial.org", "https://www.pmkvyofficial.org/"], "https://www.skillindiadigital.gov.in/home"),
        "application_url": (["https://www.pmkvyofficial.org", "https://www.pmkvyofficial.org/"], "https://www.skillindiadigital.gov.in/home"),
    },
    "ddu-gky": {
        "application_url": (["https://ddugky.gov.in", "https://ddugky.gov.in/"], "https://kaushalpanjee.nic.in/"),
    },
}
apply = "--apply" in sys.argv

db = dotenv_values("../.env")["DATABASE_URL"].replace("+psycopg", "", 1)
with psycopg.connect(db, connect_timeout=15) as c:
    for slug, fields in PLAN.items():
        cols = list(fields)
        row = c.execute(f"select {', '.join(cols)} from schemes where slug = %s", (slug,)).fetchone()
        if not row:
            print("WARNING: slug not found:", slug); continue
        print(slug)
        for col, cur in zip(cols, row):
            olds, new = fields[col]
            change = cur in olds
            print(f"   {col}: {cur} -> {new if change else '(unchanged)'}")
            if apply and change:
                c.execute(f"update schemes set {col} = %s where slug = %s", (new, slug))
    if apply:
        c.commit(); print("\nApplied.")
    else:
        print("\nPreview only. Nothing was changed. Run with --apply to save.")
