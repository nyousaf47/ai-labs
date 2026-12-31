# T03 — AI API with FastAPI and streaming: notes

Revision notes for this topic. To learn it, read [LESSON.md](LESSON.md) first. The topic overview is in [README.md](README.md).

## Big ideas

- **An API makes the AI code usable.** A website calls our API, our API calls Groq, and the key stays on the server.
- **Pydantic guards the door.** Bad input gets a `422` before our code runs, so it costs no tokens.
- **Match the endpoint to the client.** Async client: `async def` with `await`. Sync client: plain `def`.
- **A blocking call inside `async def` stops the whole server.** Every user waits, not only one.
- **Streaming changes when the user starts reading,** not how fast the model writes.
- **A stream has already sent `200`.** Later errors must go inside the stream, as an event.
- **Create the client on first use, not on import.** Then tests need no key.

## How a request flows

```
client (curl, /docs, frontend)
   │  POST /chat/stream  {"message": "..."}
   ▼
FastAPI ── checks the body with ChatRequest ── bad? → 422
   │
async def chat_stream ── await create(stream=True) ──────► Groq
   │                                                         │
   │◄──────────── chunk, chunk, chunk ◄──────────────────────┘
   │
yield event "token", "token", ... then event "done"
   (Groq fails → event "error"; the status stays 200)
```

## def or async def

| Our code calls… | Endpoint | What happens |
|---|---|---|
| A sync client, like `triage()` | `def` | Runs in a thread; the server stays free |
| An async client, with `await` | `async def` | Waits on the event loop; the server stays free |
| A sync client inside `async def` | Wrong | The whole server waits |

## Errors

| What happened | `/triage`, `/chat` | `/chat/stream` |
|---|---|---|
| Empty or too long message | `422` | `422` |
| Groq is down, slow or over the limit | `503` | `200`, then `event: error` |
| Two bad triage replies | `502` (`/triage` only) | — |

## Key code

```python
@cache                                                 # create once, then reuse
def get_async_client() -> AsyncOpenAI:
    return AsyncOpenAI(base_url=..., api_key=..., timeout=30.0)

class ChatRequest(BaseModel):                          # bad input → 422
    message: str = Field(min_length=1, max_length=2000)

@app.post("/chat/stream", response_class=EventSourceResponse)
async def chat_stream(request: ChatRequest) -> AsyncIterable[ServerSentEvent]:
    try:
        stream = await get_async_client().chat.completions.create(..., stream=True)
        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield ServerSentEvent(data=chunk.choices[0].delta.content, event="token")
    except APIError:
        yield ServerSentEvent(data=SERVICE_DOWN, event="error")
        return                                         # no "done" after an error
    yield ServerSentEvent(raw_data="[DONE]", event="done")

raise HTTPException(status_code=503, detail=SERVICE_DOWN)   # error before a stream starts

monkeypatch.setattr(main, "triage", fake_triage)       # replace it where it is used
```

## Results to remember

| What | Result |
|---|---|
| Full answer from `/chat` | 0.64 s on average |
| First token from `/chat/stream` | 0.48 s on average |
| 5 requests of 1 second, right endpoint | About 1 s in total |
| 5 requests of 1 second, blocking call in `async def` | 5.15 s, and `/health` waited too |
| Groq answers `429` or `500` | The SDK makes 3 calls, then raises an error |
| Tests with `GROQ_API_KEY=fake` | 4 of 4 pass |

## Common traps

- A sync client inside `async def` works fine with one user. The problem shows only with many.
- `min_length=1` accepts a message of only spaces.
- The SDK's default timeout is 10 minutes. Set your own.
- The timeout is for each try. With 2 retries, 30 seconds can become about 90.
- `503` can also hide our own mistake, like a wrong model name in `.env`.
- A client that checks only the status misses an error inside a stream. Check for `done` and `error`.
- `chunk.choices[0].delta.content` can be empty. Check it before sending.
- `data` is sent as JSON, `raw_data` as it is. The client must parse the tokens.
- `curl` without `-N` can hold the pieces back, so the stream looks broken.
- `monkeypatch` on `ai_labs.triage` does not change `main.triage`.

## Terms

Endpoint, request body, status code, async, event loop, threadpool, streaming, stream chunk, Server-Sent Events, WebSocket, time to first token, package, src layout, editable install, timeout, dependency injection, mock. Meanings: [glossary](../docs/GLOSSARY.md).

## Model answers

Try each question first: say or write the answer without looking, then compare. The questions alone are in the [README](README.md#interview-questions).

Each answer is general: it answers the question, and nothing more. Under "More detail" are the follow-up questions, and **My example**: use it when someone asks "Have you done this?"

**1. Why stream LLM answers to the user?**

An LLM writes its answer token by token. Without streaming, the user waits for the whole answer. With streaming, they start reading as soon as the first token is ready. The model is not faster, but the time to first token is shorter. It helps most with long answers. I don't use it for JSON, because code needs the complete object.

*Remember: same speed, earlier start.*

<details>
<summary>More detail</summary>

- *What is time to first token?* How long the user waits before they see anything.
- *When does it help less?* With short answers, and with reasoning models, because they think before the first token.
- *My example:* I built both ways and measured them 3 times. The full answer took 0.64 seconds on average, and the first streamed token came after 0.48. The gap was small, because my answers were only 2 to 3 sentences.
</details>

**2. What is the difference between `def` and `async def` in FastAPI?**

An `async def` endpoint runs on the event loop. I use it with an async client and `await`, so the server can help other users while it waits. A `def` endpoint runs in a separate thread, so a normal blocking client is fine there. The mistake is a blocking client inside `async def`: then every other user waits too.

*Remember: the client decides: `await` → `async def`, no `await` → `def`.*

<details>
<summary>More detail</summary>

- *What is the rule?* Match the endpoint to the client. Async client, `async def`. Sync client, plain `def`.
- *Why is the mistake hard to see?* With one user, everything works. The problem starts when many people use it.
- *My example:* my chat endpoint is `async def`, because it uses the async client. Another endpoint calls older code with the sync client, so it is a plain `def`.
</details>

**3. Server-Sent Events vs WebSockets: when do you use each?**

SSE is one-way: the server sends events to the client over normal HTTP. A WebSocket is two-way: both sides can send at any time. For a chatbot answer, SSE is enough, because the user sends one question and gets one stream back. I would use a WebSocket when both sides must send at the same time, like a live chat between people.

*Remember: SSE is a radio, a WebSocket is a phone call.*

<details>
<summary>More detail</summary>

- *Why start with SSE?* It is simpler: plain HTTP, and nothing special on the server.
- *What about voice?* Both sides send all the time, so a two-way connection fits better.
- *My example:* I used SSE. My endpoint sends each token as an event, and a "done" event at the end. I have not built a WebSocket app yet.
</details>

**4. How do you handle an LLM provider that is slow or down?**

I plan for it, because it will happen. First, I set a short timeout, so the user does not wait for minutes. Second, I retry a few times for errors that can pass, like a rate limit or a server error. Third, if it still fails, I return a clear error, like a 503 with a simple message. For an important app, I would add a second provider.

*Remember: timeout, retry, 503, second provider.*

<details>
<summary>More detail</summary>

- *Which errors do you not retry?* A wrong key or a wrong model name. The next try fails too.
- *Why not show the provider's error?* It can contain private details.
- *What is different in a stream?* The status 200 is already sent, so I send an error event inside the stream.
- *My example:* the OpenAI SDK waits 10 minutes by default, so I set 30 seconds. It also retries 2 times by itself. I tested with a fake model name and got the 503, and the error event in the stream. Today I switch the provider in the settings, not automatically.
</details>

**5. How do you test an API that calls an LLM without paying for calls?**

I replace the LLM call with a fake one in the tests. One fake returns a good answer, so I expect a 200. Another raises an error, so I expect a 503. Bad input must give a 422. No real call is made, so the tests are free and fast. To check the quality of the answers, I need real calls, so I run a small fixed set of messages when the prompt or the model changes.

*Remember: fake LLM for my code, real LLM for the answers.*

<details>
<summary>More detail</summary>

- *How do you do it in FastAPI?* `TestClient` calls the app without starting a server, and pytest's `monkeypatch` replaces the LLM function.
- *What is a common mistake?* Replacing the function where it is defined. I must replace it where it is used.
- *How do the tests run without a key?* The client is created on first use, not on import.
- *My example:* my 4 API tests passed with a fake key. That proved that no real call was made.
</details>

## Practice questions

Answer each one out loud, then open the answer.

<details>
<summary><b>1. Walk through what happens when a client calls <code>POST /chat/stream</code>.</b></summary>

FastAPI reads the JSON body and checks it with `ChatRequest`. If it is bad, the client gets a `422` and our function never runs. If it is good, the function calls Groq with `stream=True` and waits with `await`. Then `async for` reads the chunks. For each chunk with text, it yields an event named `token`. After the last chunk it yields `done`. If Groq fails, it yields `error` and stops.
</details>

<details>
<summary><b>2. What happens to other users if we change <code>/triage</code> to <code>async def</code> and change nothing else?</b></summary>

They wait. `triage()` uses the sync client, so there is no `await`, and the event loop cannot switch to another request. In our measurement, 5 requests of 1 second took 5.15 seconds in place of 1, and even `/health` waited. To use `async def`, `triage()` must use the async client with `await`.
</details>

<details>
<summary><b>3. Why does <code>llm.py</code> create the client inside a function with <code>@cache</code>?</b></summary>

For two reasons. Importing the file creates nothing, so tests can import the app without a key. And `@cache` returns the same client on every later call, so the app has one client that can reuse its connections.
</details>

<details>
<summary><b>4. Why is the status still 200 when Groq fails in the middle of a stream?</b></summary>

HTTP sends the status before the body. When the first token goes out, `200` is already sent and cannot change. So we send the failure as an `error` event, and the client checks for `done` or `error`.
</details>

<details>
<summary><b>5. The SDK retries, and <code>triage()</code> retries. Is that the same thing?</b></summary>

No. The SDK retries when the call fails: a connection error, a `429` or a `5xx`. `triage()` retries when the call works but the reply does not pass Pydantic. They can add up: two attempts, and each one can be sent up to three times.
</details>

<details>
<summary><b>6. Should <code>/triage</code> stream its answer?</b></summary>

No. Code reads it, not a person, and half of a JSON object cannot be used. Groq also does not support streaming together with structured outputs.
</details>

<details>
<summary><b>7. Why does the test replace <code>main.triage</code> and not <code>ai_labs.triage.triage</code>?</b></summary>

`main.py` uses `from ai_labs.triage import triage`, so `main` has its own name for the function. The endpoint calls that name. If we replace the one in the package, `main` still holds the real function and the test calls Groq.
</details>

<details>
<summary><b>8. Interview: your chat API is fast when you test it alone, and very slow with 50 users. Where do you look first?</b></summary>

First I look for a blocking call inside `async def`, because it shows only with many users. A quick check: does `/health` get slow at the same time? If yes, the event loop is blocked. The fix is an async client with `await`, or a plain `def`. If `/health` stays fast, I look at the provider: maybe we are over the rate limit, and the SDK is waiting and retrying. I would check for `429` errors and measure the time of each LLM call.
</details>
