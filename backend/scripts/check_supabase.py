from dotenv import dotenv_values
import psycopg

url = dotenv_values("../.env")["DATABASE_URL"].replace("+psycopg", "", 1)
host = url.split("@")[-1]
print("Trying host:", host)
try:
    with psycopg.connect(url, connect_timeout=15) as c:
        print("CONNECTED")
        print("vector extension:", c.execute("select extname from pg_extension where extname='vector'").fetchall())
        print("tables:", c.execute("select count(*) from information_schema.tables where table_schema='public'").fetchone()[0])
except Exception as e:
    print("FAILED:", type(e).__name__, str(e)[:200])
