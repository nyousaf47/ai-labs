# T03 — AI API with FastAPI and streaming

**Status:** LOCKED. Links checked 24 Dec 2026.

**Goal:** put the T02 triage and a chat endpoint behind a web API, and stream answers word by word. Explain sync vs async and streaming in an interview.

## 1. Learn (45 min)

Read only the parts named.

- FastAPI first steps: "Recap, step by step": https://fastapi.tiangolo.com/tutorial/first-steps/
- Request body with Pydantic: "Create your data model", "Declare it as a parameter": https://fastapi.tiangolo.com/tutorial/body/
- Async in FastAPI: "In a hurry?": https://fastapi.tiangolo.com/async/
- Server-Sent Events: "What are Server-Sent Events?", "Stream SSE with FastAPI", "SSE with POST": https://fastapi.tiangolo.com/tutorial/server-sent-events/
- Groq streaming: "Streaming a Chat Completion", "Streaming an Async Chat Completion": https://console.groq.com/docs/text-chat
- FastAPI testing: "Using `TestClient`": https://fastapi.tiangolo.com/tutorial/testing/

## 2. Build (2–3 h)

Lab folder: `03-fastapi-api/` (stand-alone: built before the product repo). Groq only.

1. `main.py`: a FastAPI app with `GET /health`. Run it with `fastapi dev` and open `/docs`.
2. `POST /triage`: takes a message, calls the T02 `triage()` function, returns a `Triage` model. Bad input gets a 422 from FastAPI, not a crash. T02 uses the normal (sync) OpenAI client, so this endpoint is a plain `def`: FastAPI runs it in a threadpool so it does not block the server ("Very Technical Details" on the async page).
3. `POST /chat`: one answer, not streamed. Use the async OpenAI client.
4. `POST /chat/stream`: the same answer streamed as Server-Sent Events. Watch it arrive with `curl -N`.
5. Time to first token: print how long the first word takes vs the full answer, for `/chat` and `/chat/stream`.
6. Errors: if Groq fails or hits a rate limit, return a clear 503 with a message, not a stack trace.
7. `test_api.py`: pytest with `TestClient` for `/health` and `/triage` input checks. Replace the LLM call with a fake so tests need no key. Watch out: T02's `triage.py` reads the key from `.env` the moment it is imported, so the fake must be set up so that import does not need a key.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`03-fastapi-api/README.md` (spoken, section by section):
- the endpoints and what each one returns
- why the LLM call is `async`, and what blocks the server if it is not
- streamed vs full answer: your time-to-first-token numbers
- how the tests run without an API key

## 4. Interview prep (45 min)

**Terms:** endpoint, request body, async, event loop, streaming, Server-Sent Events, time to first token, status code, dependency injection, mock.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. Why stream LLM answers to the user?
2. What is the difference between `def` and `async def` in FastAPI?
3. Server-Sent Events vs WebSockets: when do you use each?
4. How do you handle an LLM provider that is slow or down?
5. How do you test an API that calls an LLM without paying for calls?

## Done when

- [ ] `03-fastapi-api/` pushed; no key in any commit
- [ ] `/triage`, `/chat` and `/chat/stream` work, and tests pass without a key
- [ ] `README.md`, `LESSON.md` and `NOTES.md` written in `03-fastapi-api/`
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Glossary and question bank rows for T03 added
