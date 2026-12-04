import csv, re, requests, urllib3, concurrent.futures as cf
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
     "Accept": "text/html,*/*;q=0.8", "Accept-Language": "en-IN,en;q=0.9"}
bad = sorted({r["url"] for r in csv.DictReader(open("link_report.csv", encoding="utf-8")) if r["error"]})

def variants(u):
    out = [u]
    if "://www." in u: out.append(u.replace("://www.", "://", 1))
    else: out.append(u.replace("://", "://www.", 1))
    out.append(u.replace("https://", "http://", 1))
    return out

def retry(u):
    last = ""
    for v in variants(u):
        try:
            r = requests.get(v, headers=H, timeout=(10, 25), verify=False, allow_redirects=True, stream=True)
            chunk = next(r.iter_content(60000), b"")
            m = re.search(rb"<title[^>]*>(.*?)</title>", chunk, re.I | re.S)
            t = re.sub(r"\s+", " ", m.group(1).decode("utf-8", "ignore")).strip()[:70] if m else ""
            r.close()
            return u, f"OK {r.status_code} via {v} -> {r.url} | {t}"
        except Exception as e:
            last = type(e).__name__
    return u, "STILL FAILS (" + last + ")"

with cf.ThreadPoolExecutor(5) as ex:
    res = list(ex.map(retry, bad))
for u, s in res: print(u, "\n    ", s)
print("\nRecovered:", sum(s.startswith("OK") for _, s in res), "of", len(res))
