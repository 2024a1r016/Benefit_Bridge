import psycopg
from dotenv import dotenv_values

SLUGS = ["nsap-ignoaps","atal-pension-yojana","pm-suraksha-bima-yojana","pm-jeevan-jyoti-bima-yojana",
         "national-scholarship-portal","pm-yasasvi-scholarship","post-matric-scholarship-sc",
         "pm-shram-yogi-maandhan","pm-kisan-maandhan","pmay-gramin","pmkvy","ddu-gky"]
db = dotenv_values("../.env")["DATABASE_URL"].replace("+psycopg", "", 1)
with psycopg.connect(db, connect_timeout=15) as c:
    for s in SLUGS:
        r = c.execute("select info_url, application_url from schemes where slug = %s", (s,)).fetchone()
        print(s)
        print("   info: ", r[0] if r else "NOT FOUND")
        print("   apply:", r[1] if r else "")
