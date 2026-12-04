import requests
from app.core.config import settings

key = settings.supabase_service_key
base = settings.supabase_url.rstrip("/") + "/storage/v1/object/" + settings.supabase_bucket
headers = {"apikey": key, "Authorization": "Bearer " + key}
if key.startswith("eyJ"):
    headers["Authorization"] = "Bearer " + key

print("key length:", len(key), "| starts with:", key[:3]); print("key set:", bool(key), "| bucket:", settings.supabase_bucket)
r = requests.post(base + "/healthcheck/test.txt", headers={**headers, "Content-Type": "text/plain", "x-upsert": "true"}, data=b"hello", timeout=20)
print("upload:", r.status_code, r.text[:120])
r = requests.get(base + "/healthcheck/test.txt", headers=headers, timeout=20)
print("download with key:", r.status_code, r.text[:20])
pub = settings.supabase_url.rstrip("/") + "/storage/v1/object/public/" + settings.supabase_bucket + "/healthcheck/test.txt"
r = requests.get(pub, timeout=20)
print("public link (must FAIL, 400 or 404):", r.status_code)
r = requests.delete(base, headers=headers, json={"prefixes": ["healthcheck/test.txt"]}, timeout=20)
print("cleanup:", r.status_code)
