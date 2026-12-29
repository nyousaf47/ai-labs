# 03 — AI API with FastAPI and streaming

**Goal:** put the T02 triage and a chat behind a web API, stream answers word by word, and explain async and streaming in an interview.

**Read in this order:** the [plan](../topics/T03_FASTAPI_STREAMING.md), [LESSON.md](LESSON.md) to learn, the code in this folder to practise, then [NOTES.md](NOTES.md) to revise.

The job in this topic: turn our AI scripts into an API with four endpoints that a website could call.

## What you learn

1. **A package for shared code:** `src/ai_labs/`, so every topic folder can import the same `triage()`.
2. **FastAPI basics:** endpoints, request bodies checked by Pydantic, and the free `/docs` page.
3. **`def` or `async def`:** why one wrong choice makes every user wait.
4. **Streaming:** sending the answer with Server-Sent Events, and measuring time to first token.
5. **A failing LLM:** timeout, retries, and a clear error, also in the middle of a stream.
6. **Free tests:** `TestClient` and a fake LLM, with no key and no network.

## Files

| File | What it is |
|---|---|
| [`LESSON.md`](LESSON.md) | The lesson: every idea in this topic, explained with examples and links to the official docs |
| [`NOTES.md`](NOTES.md) | Revision: the key code, common traps, and model answers to the interview questions |
| [`main.py`](main.py) | The API: `/health`, `/triage`, `/chat` and `/chat/stream` |
| [`ttft.py`](ttft.py) | Measures time to first token against the full answer |
| [`test_api.py`](test_api.py) | 4 tests: health, a good triage, an empty message, Groq down |
| [`src/ai_labs/`](../src/ai_labs/) | Shared code: `llm.py` (Groq clients), `models.py` (`Triage`), `triage.py` (`triage()`) |

## Endpoints

| Endpoint | Returns | If something goes wrong |
|---|---|---|
| `GET /health` | `{"status": "ok"}` | — |
| `POST /triage` | `category`, `urgency` and `summary` as JSON | `422`, `502`, `503` |
| `POST /chat` | `{"answer": "..."}` | `422`, `503` |
| `POST /chat/stream` | `event: token` for each piece, then `event: done` | `422`, or `event: error` inside the stream |

`422`: the message is empty or longer than 2,000 characters. `502`: the model's triage was bad twice. `503`: Groq is down, slow or over the rate limit.

## How to run

From the repo root, with your Groq key in `.env` (see [T01](../01-llm-basics/README.md#how-to-run)):

```bash
uv sync                                        # install packages from uv.lock
uv run fastapi dev 03-fastapi-api/main.py      # start the API; stop it with Ctrl+C
```

Open http://127.0.0.1:8000/docs to try the endpoints. With the API still running, use a second terminal:

```bash
# watch the answer arrive in pieces
curl -N -X POST http://127.0.0.1:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"message": "How long does a refund take?"}'

uv run python 03-fastapi-api/ttft.py           # measure time to first token
```

The tests need no running API and no key:

```bash
uv run pytest 03-fastapi-api
```

## Results

**Time to first token:** the question "How long does a refund take?", 3 runs.

| Run | `/chat` full answer | `/chat/stream` first token | `/chat/stream` full answer |
|---|---|---|---|
| 1 | 0.73 s | 0.44 s | 0.49 s |
| 2 | 0.70 s | 0.58 s | 0.65 s |
| 3 | 0.48 s | 0.43 s | 0.50 s |
| **Average** | **0.64 s** | **0.48 s** | **0.55 s** |

The gap is small because the answers are short, and a reasoning model spends most of the wait before the first token.

**Blocking the server:** 5 requests at once, with a fake LLM that takes 1 second, and one `/health` request 0.1 seconds later.

| Endpoint | All 5 done after | `/health` answered after |
|---|---|---|
| `def` with the sync client | 1.02 s | 0.11 s |
| `async def` with the async client | 1.01 s | 0.11 s |
| `async def` with the sync client (wrong) | 5.15 s | 5.15 s |

**Groq failing:** a wrong model name in the settings gave a `503` on `/triage` and an `error` event on `/chat/stream`.

`pytest` passes all 4 tests, also with `GROQ_API_KEY=fake`.

## What surprised us

- Streaming does not make the answer faster. It only lets the user start reading sooner.
- One sync call inside `async def` stops the whole server, even `/health`.
- A stream can fail with status `200`, because the status is sent before the first token.
- `/chat` invented a refund policy. The API works, but the model does not know our shop yet.

## Interview questions

Answer each one out loud, then compare with the model answers in [NOTES.md](NOTES.md#model-answers).

1. Why stream LLM answers to the user?
2. What is the difference between `def` and `async def` in FastAPI?
3. Server-Sent Events vs WebSockets: when do you use each?
4. How do you handle an LLM provider that is slow or down?
5. How do you test an API that calls an LLM without paying for calls?

**Terms to explain:** endpoint, request body, status code, async, event loop, threadpool, streaming, Server-Sent Events, time to first token, timeout, dependency injection, mock. Meanings are in the [glossary](../docs/GLOSSARY.md).
