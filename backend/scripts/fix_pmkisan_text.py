import sys, psycopg
from dotenv import dotenv_values

SLUG = "pm-kisan"
NEW = {
    "detailed_benefits": "Income support of Rs 6,000 per year, paid in three equal instalments to eligible land-holding farmer families.",
    "eligibility_text": (
        "Meant for land-holding farmer families. Not eligible: institutional landholders; families with a member who holds "
        "or held a high constitutional or political post (such as a minister, MP, MLA, mayor or district panchayat "
        "chairperson); serving or retired government and public-sector employees (except multi-tasking, Class IV and "
        "Group D staff); pensioners receiving Rs 10,000 or more a month (same exception); anyone who paid income tax in "
        "the last assessment year; and practising professionals such as doctors, engineers, lawyers, chartered "
        "accountants and architects. Check the official guidelines for the full rules."),
    "application_procedure": (
        "Start New Farmer Registration on the PM-KISAN portal (it asks first for your Aadhaar number, mobile number and "
        "state), or register through a Common Service Centre, then complete eKYC."),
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
