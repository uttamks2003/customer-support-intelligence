import time

import httpx

payload = {
    "model": "llama3.2:3b",
    "prompt": 'Reply with JSON: {"category": "billing"}',
    "stream": False,
    "format": "json",
}

start = time.time()
response = httpx.post(
    "http://localhost:11434/api/generate", json=payload, timeout=300
)
elapsed = time.time() - start

print(f"{elapsed:.1f} s, status {response.status_code}")
print(response.json()["response"])