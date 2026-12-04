import sys, psycopg
from dotenv import dotenv_values

SLUG = "e-shram"
NEW = {
    "detailed_benefits": (
        "Registered workers get a 12-digit Universal Account Number (UAN) and e-Shram card. Registration is free. "
        "The portal also lets workers enrol in linked schemes such as PM Suraksha Bima Yojana, PM Jeevan Jyoti Bima "
        "Yojana and PM Shram Yogi Maan-Dhan. Benefit amounts belong to those schemes and can change, so check the current rules."),
    "eligibility_text": (
        "Any worker aged 16 or above who works in the unorganised sector, including home-based, self-employed and wage "
        "workers. Not eligible: income tax payers, and members of EPFO or ESIC. Check the current conditions on the official portal."),
    "application_procedure": (
        "Self-register on the e-Shram portal with your Aadhaar number and a mobile number (preferably linked to Aadhaar), "
        "or register at a Common Service Centre or State Seva Kendra. Registration is free; do not pay anyone to register."),
}
APPLY_URL = "https://register.eshram.gov.in/#/user/self"
apply = "--apply" in sys.argv
with_url = "--include-apply-url" in sys.argv
if with_url:
    NEW["application_url"] = APPLY_URL

db = dotenv_values("../.env")["DATABASE_URL"].replace("+psycopg", "", 1)
with psycopg.connect(db, connect_timeout=15) as c:
    row = c.execute(f"select {', '.join(NEW)} from schemes where slug = %s", (SLUG,)).fetchone()
    if not row:
        raise SystemExit("slug not found")
    for (col, new), old in zip(NEW.items(), row):
        print(f"--- {col}\n  OLD: {old}\n  NEW: {new}\n")
    doc = c.execute(
        "select d.name, d.is_mandatory, d.description from scheme_documents d join schemes s on s.id = d.scheme_id "
        "where s.slug = %s and d.name = 'Bank account details'", (SLUG,)).fetchone()
    print("--- document row 'Bank account details'")
    print("  OLD:", doc)
    print("  NEW: is_mandatory=False, description='May be asked for in the form; not listed as required in official guidance'\n")
    if apply:
        sets = ", ".join(f"{k} = %s" for k in NEW)
        c.execute(f"update schemes set {sets} where slug = %s", (*NEW.values(), SLUG))
        c.execute(
            "update scheme_documents set is_mandatory = false, description = %s "
            "where name = 'Bank account details' and scheme_id = (select id from schemes where slug = %s)",
            ("May be asked for in the form; not listed as required in official guidance", SLUG))
        c.commit(); print("Applied.")
    else:
        print("Preview only. Nothing was changed. Run with --apply to save.")
