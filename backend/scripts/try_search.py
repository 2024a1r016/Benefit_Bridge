"""Send English and Hindi queries to the running API and print the top hit."""
import httpx

QUERIES = [
    "help for unemployed young people",
    "बेरोजगार युवाओं के लिए मदद",
    "किसानों के लिए पैसे",
    "बुजुर्गों के लिए पेंशन",
    "best pizza in delhi",
    "दिल्ली में सबसे अच्छा पिज़्ज़ा",
]

for q in QUERIES:
    r = httpx.post("http://localhost:8001/api/v1/search", json={"query": q, "limit": 2}, timeout=60)
    hits = r.json().get("hits", [])
    top = hits[0] if hits else None
    if top:
        print(f"{top['similarity']:.2f}  {top['scheme']['name'][:50]}   <- {q.encode('ascii', 'replace').decode()[:40]}")
    else:
        print(f"none   <- {q.encode('ascii', 'replace').decode()[:40]}")
