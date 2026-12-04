import csv, re, concurrent.futures as cf
from urllib.parse import urlparse
import psycopg, requests
from dotenv import dotenv_values

db = dotenv_values("../.env")["DATABASE_URL"].replace("+psycopg", "", 1)
with psycopg.connect(db, connect_timeout=15) as c:
    rows = c.execute(
        "select slug, 'info_url', info_url from schemes where info_url is not null "
        "union all select slug, 'apply_url', application_url from schemes where application_url is not null "
        "union all select s.slug, 'source', ss.url from scheme_sources ss join schemes s on s.id = ss.scheme_id "
        "order by 1, 2"
    ).fetchall()

HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
        "Accept": "text/html,application/pdf;q=0.9,*/*;q=0.8", "Accept-Language": "en-IN,en;q=0.9"}

def _check(url):
    out = {"url": url, "status": "", "final": "", "title": "", "error": ""}
    try:
        r = requests.get(url, headers=HEAD, timeout=(6, 14), allow_redirects=True, stream=True)
        out["status"] = r.status_code
        out["final"] = r.url
        chunk = next(r.iter_content(120000), b"")
        m = re.search(rb"<title[^>]*>(.*?)</title>", chunk, re.I | re.S)
        if m:
            out["title"] = re.sub(r"\s+", " ", m.group(1).decode("utf-8", "ignore")).strip()[:90]
        r.close()
    except Exception as e:
        out["error"] = type(e).__name__ + ": " + str(e)[:80]
    return out

def check(url):
    try:
        return _check(url)
    except BaseException as e:
        return {"url": url, "status": "", "final": "", "title": "", "error": "CRASH " + repr(e)[:90]}


urls = sorted({r[2] for r in rows})
print("Checking", len(urls), "unique links...")
with cf.ThreadPoolExecutor(10) as ex:
    res = {u: o for u, o in zip(urls, ex.map(check, urls))}

problems = []
with open("link_report.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["slug", "kind", "url", "status", "final_url", "title", "error"])
    for slug, kind, url in rows:
        o = res[url]
        w.writerow([slug, kind, url, o["status"], o["final"], o["title"], o["error"]])
        why = ""
        if o["error"]:
            why = "ERROR " + o["error"]
        elif not (200 <= int(o["status"]) < 400):
            why = f"HTTP {o['status']}"
        else:
            u0, u1 = urlparse(url), urlparse(o["final"])
            if u0.path.strip("/") and not u1.path.strip("/"):
                why = "REDIRECTS TO HOMEPAGE"
        if why:
            problems.append(f"{slug} | {kind} | {why} | {url} -> {o['final']} | {o['title']}")

ok = len(rows) - len(problems)
print(f"\n{ok} of {len(rows)} link entries look fine at first sight; {len(problems)} need a look.")
with open("handoff25.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(problems))
print("Problems written to handoff25.txt")
