import time

import httpx

URL = "http://127.0.0.1:8000"
BODY = {"message": "How long does a refund take?"}

# Full answer: the user sees nothing until the whole answer is ready.
start = time.perf_counter()
httpx.post(f"{URL}/chat", json=BODY, timeout=60)
full = time.perf_counter() - start
print(f"/chat:        full answer in {full:.2f} s")

# Streamed answer: time to the first token, and to the end.
start = time.perf_counter()
first = None
with httpx.stream("POST", f"{URL}/chat/stream", json=BODY, timeout=60) as response:
    for line in response.iter_lines():
        if line.startswith("data:") and first is None:
            first = time.perf_counter() - start
total = time.perf_counter() - start
print(f"/chat/stream: first token in {first:.2f} s, full answer in {total:.2f} s")
