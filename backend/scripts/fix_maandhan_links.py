import sys, psycopg
from dotenv import dotenv_values

NEW = {
    "pm-shram-yogi-maandhan": (
        "https://maandhan.in/show_content.php?lang=1&level=1&ls_id=28&lid=28&page=6",
        "https://maandhan.in/showlink.php?lang=1&level=1&ls_id=111&lid=92&page=58"),
    "pm-kisan-maandhan": (
        "https://pmkmy.gov.in/scheme/pmkmy",
        "https://pmkmy.gov.in/"),
}
apply = "--apply" in sys.argv

db = dotenv_values("../.env")["DATABASE_URL"].replace("+psycopg", "", 1)
with psycopg.connect(db, connect_timeout=15) as c:
    for slug, (info, app) in NEW.items():
        row = c.execute("select info_url, application_url from schemes where slug = %s", (slug,)).fetchone()
        if not row:
            print("WARNING: slug not found:", slug); continue
        print(slug)
        print("   info_url:  ", row[0], "->", info)
        print("   apply_url: ", row[1], "->", app)
        if apply:
            c.execute("update schemes set info_url = %s, application_url = %s where slug = %s", (info, app, slug))
    if apply:
        c.commit(); print("\nApplied.")
    else:
        print("\nPreview only. Nothing was changed. Run with --apply to save.")
