import sys, psycopg
from dotenv import dotenv_values

SLUG = "e-shram"
NEW = {
    "detailed_benefits": (
        "Registered workers get a 12-digit Universal Account Number (UAN) and e-Shram card. Registration is free. "
        "The portal also lets workers enrol in linked schemes such as PM Suraksha Bima Yojana, PM Jeevan Jyoti Bima "
        "Yojana and PM Shram Yogi Maan-Dhan. Benefit amounts belong to those schemes and can change, so check the current rules."),
    "eligibility_text": (
        "Workers aged 16 or above in the unorganised sector, including home-based, self-employed and wage workers. "
        "Some official guidance sets an upper age limit of 59, so check the portal for the current rule. "
        "Not eligible: income tax payers, and members of EPFO or ESIC (some guidance also lists NPS)."),
    "application_procedure": (
        "Self-register on the e-Shram portal with your Aadhaar number and a mobile number (ideally linked to Aadhaar), "
        "or register at a Common Service Centre. Registration is free; do not pay anyone to register."),
}
apply = "--apply" in sys.argv

db = dotenv_values("../.env")["DATABASE_URL"].replace("+psycopg", "", 1)
with psycopg.connect(db, connect_timeout=15) as c:
    row = c.execute(f"select {', '.join(NEW)} from schemes where slug = %s", (SLUG,)).fetchone()
    if not row:
        raise SystemExit("slug not found")
    for (col, new), old in zip(NEW.items(), row):
        print(f"--- {col}\n  OLD: {old}\n  NEW: {new}\n")
    if apply:
        sets = ", ".join(f"{k} = %s" for k in NEW)
        c.execute(f"update schemes set {sets} where slug = %s", (*NEW.values(), SLUG))
        c.commit(); print("Applied.")
    else:
        print("Preview only. Nothing was changed. Run with --apply to save.")
