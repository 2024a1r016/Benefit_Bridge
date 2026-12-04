import sys, requests, urllib3
from html.parser import HTMLParser
from urllib.parse import urljoin
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

class P(HTMLParser):
    def __init__(s): super().__init__(); s.cur = None; s.out = []; s.buf = ""
    def handle_starttag(s, t, a):
        if t == "a": s.cur = dict(a).get("href"); s.buf = ""
    def handle_data(s, d):
        if s.cur is not None: s.buf += d
    def handle_endtag(s, t):
        if t == "a" and s.cur is not None:
            s.out.append((" ".join(s.buf.split()), s.cur)); s.cur = None

url = sys.argv[1]; keys = [k.lower() for k in sys.argv[2:]]
r = requests.get(url, headers=H, timeout=(10, 25), verify=False)
p = P(); p.feed(r.text)
print("Fetched", r.url, "status", r.status_code, "-", len(p.out), "links on the page\n")
seen = set()
for text, href in p.out:
    full = urljoin(r.url, href)
    if full in seen or href.startswith(("javascript", "#", "mailto")): continue
    seen.add(full)
    if not keys or any(k in (text + " " + full).lower() for k in keys):
        print(f"{text[:60]:60} {full}")
