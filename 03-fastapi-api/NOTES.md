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

Short answers to say out loud. Open the longer one for more detail.

**1. Why stream LLM answers to the user?**
An LLM writes its answer token by token. Without streaming, the user waits for the whole answer. With streaming, they start reading as soon as the first token is ready. The model is not faster, but the time to first token is shorter. In my practice project the gap was only about 0.15 seconds, because my answers were 2 to 3 sentences. It helps most with long answers. I don't use it for JSON, because code needs the complete object.

*Remember: Same speed, earlier start.*

<details>
<summary>Longer answer</summary>

An LLM writes its answer token by token. Without streaming, the user waits until the whole answer is ready, and sees nothing. With streaming, the server sends each token as soon as the model writes it. So the user starts reading much sooner. The important number is time to first token: how long the user waits before they see anything. Streaming does not make the model faster. The full answer takes about the same time. It only changes when the user starts reading. In my practice project, I built both: a normal chat endpoint and a streaming one with Server-Sent Events. I measured them 3 times. The full answer took 0.64 seconds on average. The first streamed token came after 0.48 seconds. The gap was small, because my answers were short, and my model is a reasoning model. It thinks first, so most of the wait is before the first token. Streaming helps most with long answers. Then the user sees text after half a second, instead of a spinner for many seconds.
</details>

**2. What is the difference between `def` and `async def` in FastAPI?**
An `async def` endpoint runs on the main thread. I use an async client with `await`, so the main thread is free while we wait. A `def` endpoint runs on a helper thread, so a sync client is fine there. The mistake is a sync client inside `async def`: if user A calls it, user B waits too, even for `/health`. In my practice project, `/chat` is `async def` with the async client, and `/triage` is `def`, because it uses the sync client.

*Remember: The client decides: `await` → `async def`, no `await` → `def`.*

<details>
<summary>Longer answer</summary>

Both make an endpoint. The difference is how FastAPI runs them. An `async def` endpoint runs on the event loop. Inside it, I use `await` for slow work, like an LLM call. While one request waits, the server handles other requests. A plain `def` endpoint is for blocking code. FastAPI runs it in a separate thread, so it does not block the server. In my practice project, I used both. My chat endpoint uses the async OpenAI client with `await`, so it is `async def`. My triage endpoint calls my older code, which uses the normal sync client. So it is a plain `def`. The mistake to avoid is a blocking call inside `async def`. FastAPI runs that directly on the event loop, so the whole server waits until the call finishes. Every other user waits too. So my rule is: match the endpoint to the client. Async client, `async def`. Sync client, plain `def`.
</details>

**3. Server-Sent Events vs WebSockets: when do you use each?**
SSE is one-way: the server sends events to the client over normal HTTP. A WebSocket is two-way: both sides can send at any time. For a chat answer, SSE is enough, because the user sends one question and gets one stream back. I used SSE in my practice project. I would use a WebSocket when the client must also send data while the server is responding, like a live chat between people. I have not built one yet.

*Remember: SSE is a radio, a WebSocket is a phone call.*

<details>
<summary>Longer answer</summary>

Server-Sent Events, or SSE, is one-way. The client sends one request, and the server sends back many small messages over the same connection. It is normal HTTP. That fits LLM answers well: the user sends one question, and the server streams the answer back. I used SSE in my practice project. My stream endpoint sends each token as an event, and a "done" event at the end. WebSockets are two-way. Both sides can send messages at any time, over one open connection. I would use WebSockets when the client also needs to send data while the server is talking. For example, a live chat where the user can stop the answer, or real-time voice. I have not built a WebSocket app yet. For a normal chatbot answer, SSE is simpler, because it is plain HTTP and needs nothing special on the server.
</details>

**4. How do you handle an LLM provider that is slow or down?**
First, I set a timeout of 30 seconds, because the SDK waits 10 minutes by default. Second, the SDK retries 2 times by itself, for example on a rate limit or a server error. Third, if it still fails, my API returns a 503 with a simple message. I don't show the provider's error, because it can contain private details. In a stream, the 200 is already sent, so I send an error event. The next step would be to switch to a second provider automatically. Today I can change it in the settings.

*Remember: Timeout, retry, 503, second provider.*

<details>
<summary>Longer answer</summary>

I plan for it, because it will happen. First, a timeout. The OpenAI SDK waits up to 10 minutes by default. A user will not wait that long, so I set 30 seconds. Second, retries. The SDK already retries 2 times on rate limits and server errors. Third, a clear error for the user. In my practice project, I catch the SDK's API error. Then my API returns a 503 with a short message: the AI service is not available, please try again later. No stack trace. For a streaming endpoint it is different. The status is already 200 when streaming starts, so I send an error event inside the stream instead. I tested this. I put a fake model name in my settings, and I got a 503 on triage, and an error event on the stream. A next step I would add is a second provider. My code already switches provider through settings, so the app could fall back to it when the first one is down.
</details>

**5. How do you test an API that calls an LLM without paying for calls?**
I test my own code with a fake LLM. FastAPI's `TestClient` calls my API without starting a server. pytest's `monkeypatch` replaces the LLM function with a fake one. One fake returns a good answer, so I expect a 200. Another raises an error, so I expect a 503. An empty message must give a 422. No real call is made, so it is free. To test the quality of the answers, I need real calls, so I run a small fixed set of messages when the prompt or the model changes.

*Remember: Fake LLM for my code, real LLM for the answers.*

<details>
<summary>Longer answer</summary>

I split it into two kinds of tests. The first kind tests my own code: the routes, the input checks and the error codes. These need no LLM. In my practice project, I use FastAPI's TestClient. It calls the app without starting a server. Then I replace the LLM function with a fake, using pytest's monkeypatch. One fake returns a fixed answer. Another raises an error, as if the provider is down. So I can check that I get a 200, a 422 for an empty message, and a 503 when the provider fails. No call is made, so it costs nothing. One detail: I replace the function where it is used, in my main file, not where it is defined. I also made sure importing the code needs no key. I proved it by running the tests with a fake key, and all 4 passed. The second kind tests the answer quality. That needs real calls, so I keep a small fixed set of test messages and run it only when the prompt changes.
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
