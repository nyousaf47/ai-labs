# T03 — AI API with FastAPI and streaming: lesson

This lesson teaches how to put our AI code behind a web API, and how to stream an answer word by word, in plain words, with examples from the code in this folder. Every section ends with **Read more** links to the official docs. You can learn the topic from this page alone; the links are there if you want more depth.

**Before you start:** you have done [T00](../00-python-basics/LESSON.md), [T01](../01-llm-basics/LESSON.md) and [T02](../02-structured-output/LESSON.md). You know Pydantic models, `async` and `await`, the OpenAI SDK, and the `triage()` function.

**After this lesson you can:** build endpoints with FastAPI, choose between `def` and `async def`, stream an answer with Server-Sent Events, return clear errors when the LLM fails, and test it all without an API key.

## Contents

1. [The problem: a script is not a product](#1-the-problem-a-script-is-not-a-product)
2. [Shared code in a package](#2-shared-code-in-a-package)
3. [The first endpoint](#3-the-first-endpoint)
4. [Request body: checking the input](#4-request-body-checking-the-input)
5. [The triage and chat endpoints](#5-the-triage-and-chat-endpoints)
6. [def or async def](#6-def-or-async-def)
7. [Why we stream](#7-why-we-stream)
8. [Server-Sent Events](#8-server-sent-events)
9. [The streaming endpoint](#9-the-streaming-endpoint)
10. [Time to first token](#10-time-to-first-token)
11. [When the LLM fails](#11-when-the-llm-fails)
12. [Testing without an API key](#12-testing-without-an-api-key)
13. [New Python in this topic](#13-new-python-in-this-topic)
14. [Where each interview question is answered](#14-where-each-interview-question-is-answered)

---

## 1. The problem: a script is not a product

In T02, `triage()` ran from the terminal. A shop's website cannot use that. It needs an address to send a message to, and an answer it can read.

That is a **web API**: a program that waits for HTTP requests and sends back responses. Each address with its method, like `POST /triage`, is an **endpoint**.

We use **FastAPI**, a Python web framework. It does the job of Express, and it uses Pydantic models to check the data, like Express with Zod built in.

```
browser or app ──HTTP──► our API (FastAPI) ──HTTP──► Groq
               ◄─────────                  ◄────────
```

The API in the middle has a second job: **it keeps the API key safe**. If the browser called Groq directly, anyone could read the key in it.

We build four endpoints:

| Endpoint | We send | We get back |
|---|---|---|
| `GET /health` | Nothing | `{"status": "ok"}`: the server is running |
| `POST /triage` | A customer message | The `Triage` from T02: category, urgency, summary |
| `POST /chat` | A question | `{"answer": "..."}`, all at once |
| `POST /chat/stream` | A question | The answer in small pieces, as the model writes it |

`/chat` is one question, one answer. It keeps no history, because the model has no memory and we do not send the earlier messages (T01).

**Read more:** [FastAPI: first steps](https://fastapi.tiangolo.com/tutorial/first-steps/)

## 2. Shared code in a package

The API needs `triage()` from T02. That code is in another folder, and Python does not find it there. Copying the file would give us two versions to keep in step.

So the shared code moves to a **package**: a folder of Python files that any other file can import by name.

```text
src/ai_labs/
├── __init__.py    marks the folder as a package
├── llm.py         the Groq clients and the model name
├── models.py      the Triage model
└── triage.py      triage()
```

```python
from ai_labs.triage import triage      # works from any topic folder
```

This works because `uv sync` installs our own project into `.venv`, like any other package. It is an **editable install**: Python reads our files directly, so a change in `src/` works at once, with no new install. It is like `npm link`. Keeping the package inside `src/` is called the **src layout**.

### The client is made on first use

In T02, `triage.py` created the client at the top of the file. Importing a file runs it (T00), so the import alone needed a key. That is a problem for tests. Now the client is made inside a function, in [`llm.py`](../src/ai_labs/llm.py):

```python
@cache
def get_async_client() -> AsyncOpenAI:
    return AsyncOpenAI(
        base_url=os.environ["GROQ_BASE_URL"],
        api_key=os.environ["GROQ_API_KEY"],
        timeout=30.0,
    )
```

- Nothing runs on import. The key is read at the first call.
- **`@cache`** remembers the result. The first call creates the client, and every later call returns the same one. One client can then reuse its connections to Groq.
- `get_client()` is the same, with the normal `OpenAI` client.

**Read more:** [uv: project packaging](https://docs.astral.sh/uv/concepts/projects/config/#project-packaging) · [uv: editable mode](https://docs.astral.sh/uv/concepts/projects/config/#editable-mode) · [functools.cache](https://docs.python.org/3/library/functools.html#functools.cache)

## 3. The first endpoint

This is a complete API, from [`main.py`](main.py):

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
```

- `app` is our application, like `const app = express()`.
- **`@app.get("/health")`** is a **decorator**: a line starting with `@` that adds something to the function below it. This one says "run this function for `GET /health`".
- We return a dict, and FastAPI turns it into JSON with status `200`.

Start it from the repo root:

```bash
uv run fastapi dev 03-fastapi-api/main.py
```

`fastapi dev` is for development: it restarts when we save a file. In production we use `fastapi run`, which does not.

Now open http://127.0.0.1:8000/docs. FastAPI reads our code and builds this page, with every endpoint and a **Try it out** button. We did not write any of it.

A health check looks too simple to be useful. But a hosting platform calls it to know if the server is alive, and we meet it again when we deploy (T17). It does not call Groq, so it stays fast and free.

**Read more:** [FastAPI: first steps, step by step](https://fastapi.tiangolo.com/tutorial/first-steps/#recap-step-by-step) · [FastAPI CLI](https://fastapi.tiangolo.com/fastapi-cli/)

## 4. Request body: checking the input

The **request body** is the data the client sends with a `POST`. We describe it with a Pydantic model:

```python
class TriageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


@app.post("/triage")
def triage_message(request: TriageRequest) -> Triage:
    ...
```

The type hint `request: TriageRequest` is enough. FastAPI sees a Pydantic model, reads the JSON body, checks it, and gives us an object. We read `request.message`.

If the check fails, **our function never runs**. FastAPI answers with status `422` and says what is wrong. This is the reply for an empty message:

```json
{"detail": [{"type": "string_too_short", "loc": ["body", "message"], "msg": "String should have at least 1 character", "input": "", "ctx": {"min_length": 1}}]}
```

| We send | Result |
|---|---|
| `{"message": ""}` | `422`: too short |
| `{}` | `422`: `Field required` |
| `{"message": 5}` | `422`: `Input should be a valid string` |
| `{"message": "   "}` | **Accepted.** Three spaces are three characters |

The last row is the lesson from T02 again: Pydantic checks only the rules we wrote.

**Why a maximum length?** Every character becomes input tokens, and we pay for them or use up our rate limit (T01). Without a limit, one person could send a whole book. The check happens before the LLM call, so a bad request costs nothing.

The return type, `-> Triage`, works in the other direction. In plain Python a type hint does nothing at runtime (T00), but FastAPI uses this one: it checks what we return, and shows its shape on the `/docs` page.

**Read more:** [FastAPI: request body](https://fastapi.tiangolo.com/tutorial/body/) · [FastAPI: return type](https://fastapi.tiangolo.com/tutorial/response-model/)

## 5. The triage and chat endpoints

`/triage` calls the function we already have. Without the error handling (section 11), it is one line:

```python
@app.post("/triage")
def triage_message(request: TriageRequest) -> Triage:
    return triage(request.message)
```

One Pydantic model now does three jobs: it makes the schema for Groq, it checks Groq's reply (T02), and it shapes our API's answer.

`/chat` asks the model a question and waits for the full answer:

```python
@app.post("/chat")
async def chat(request: ChatRequest) -> ChatResponse:
    client = get_async_client()
    response = await client.chat.completions.create(
        model=get_model(),
        messages=[
            {"role": "system", "content": CHAT_PROMPT},
            {"role": "user", "content": request.message},
        ],
        temperature=0,
    )
    return ChatResponse(answer=response.choices[0].message.content)
```

This is the T01 call with two changes: the client is `AsyncOpenAI`, and there is an `await` in front of the call. One endpoint is `def` and the other is `async def`. Section 6 explains why.

**The API works, but do not trust its answers yet.** We asked "How long does a refund take?", and it invented a refund policy. Nobody told the model our shop's rules, so it wrote a likely answer: a hallucination (T02). T04 and T05 fix this by giving the model our real help articles.

**Read more:** [Groq: async chat completion](https://console.groq.com/docs/text-chat#performing-an-async-chat-completion) · [OpenAI Python SDK: async usage](https://github.com/openai/openai-python#async-usage)

## 6. def or async def

This is the most important idea in the topic, and a common interview question.

A call to Groq takes about half a second. For almost all of that time our server does nothing: it waits for the network. The question is what happens to **other** users while it waits.

FastAPI runs our code on an **event loop** (T00): one worker that switches between tasks. It can only switch when a task says "I am waiting now". That is what `await` says.

| | How FastAPI runs it | While it waits for Groq |
|---|---|---|
| `async def` with `await` | On the event loop | `await` gives the loop back, and other requests run |
| Plain `def` | In a separate thread, from a group called the **threadpool** | The thread waits, and the event loop stays free |

So both are safe. The mistake is to mix them:

```python
@app.post("/wrong")
async def wrong(request: TriageRequest) -> Triage:
    return triage(request.message)      # a normal (sync) client: no await, so it blocks
```

There is no `await` here, so the event loop cannot switch. It stands still until Groq answers. Every other user waits, even for `/health`.

### We measured it

We replaced Groq with a fake that always takes 1 second. Then we sent 5 requests at the same time, and one `/health` request 0.1 seconds later:

| Endpoint | All 5 done after | `/health` answered after |
|---|---|---|
| `/triage`: `def` with the sync client | 1.02 s | 0.11 s |
| `/chat`: `async def` with the async client | 1.01 s | 0.11 s |
| `/wrong`: `async def` with the sync client | **5.15 s** | **5.15 s** |

The wrong version runs the requests one after another, and `/health` waits behind all of them. With one user, we would never see this problem. It appears when real users arrive.

### The rule: match the endpoint to the client

| Our code calls… | Use |
|---|---|
| An async client, with `await` | `async def` |
| A sync client, like `triage()` | `def` |
| We do not know | `def` |

For an API with many LLM calls, async is the better choice. A waiting thread is used up until its call ends, and the threadpool has a limited number of threads. A waiting `await` needs no thread. Our `/triage` stays a plain `def` only because `triage()` still uses the sync client.

**Compared with Node:** Node has the same event loop and the same problem, but most Node libraries are async already. In Python, many libraries are sync, so we check each one: do its docs say to use `await`?

**Read more:** [FastAPI: async, "In a hurry?"](https://fastapi.tiangolo.com/async/#in-a-hurry) · [FastAPI: path operation functions and the threadpool](https://fastapi.tiangolo.com/async/#path-operation-functions)

## 7. Why we stream

An LLM writes one token at a time (T01). With `/chat`, the user sees nothing until the last token is written. With **streaming**, we send each piece as soon as it is ready:

```
/chat          [ waiting............................ ] whole answer
/chat/stream   [ waiting.... ] Refunds  take  a  few  days ...
                              ▲
                              the user starts reading here
```

**Streaming does not make the model faster.** The last word arrives at about the same time. What changes is when the user can start to read.

**When not to stream:** when code reads the answer, not a person. `/triage` returns JSON, and half of a JSON object is no use. Groq also does not support streaming together with structured outputs (T02).

**Read more:** [Groq: streaming a chat completion](https://console.groq.com/docs/text-chat#streaming-a-chat-completion)

## 8. Server-Sent Events

A normal HTTP response arrives once, complete. To send many small messages, we use **Server-Sent Events (SSE)**: a standard way for a server to keep one HTTP response open and send text messages through it.

This is what our endpoint sends:

```text
event: token
data: "Refunds"

event: token
data: " take"

event: done
data: [DONE]
```

- Each event is a few lines of text, and an **empty line** ends it.
- `event` is a name we choose. Ours are `token`, `done` and `error`.
- `data` is the content.
- The response has the content type `text/event-stream`.

The provider uses the same idea: Groq streams its answer to us as SSE, and the SDK reads it for us. So our API receives one stream and sends another.

### SSE or WebSockets?

A **WebSocket** is a connection that stays open in both directions.

| | SSE | WebSocket |
|---|---|---|
| Direction | Server to client only | Both ways, at any time |
| Protocol | Normal HTTP | Its own protocol, started from HTTP |
| Fits | LLM answers, notifications, progress | Live voice, games, editing together |

A chat answer is one question in and one stream out, so SSE is enough, and simpler. Choose WebSockets when the client must also send data **while** the server is talking. We come back to real-time audio in the voice topics (T08 to T11).

**In the browser:** the built-in `EventSource` takes only a URL, so it cannot send our `POST` body. For a `POST` stream, a frontend uses `fetch()` and reads the response body piece by piece.

**Read more:** [FastAPI: Server-Sent Events](https://fastapi.tiangolo.com/tutorial/server-sent-events/) · [MDN: using server-sent events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events) · [MDN: WebSockets](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API) · [FastAPI: WebSockets](https://fastapi.tiangolo.com/advanced/websockets/)

## 9. The streaming endpoint

This is `/chat/stream`, without the error handling:

```python
@app.post("/chat/stream", response_class=EventSourceResponse)
async def chat_stream(request: ChatRequest) -> AsyncIterable[ServerSentEvent]:
    client = get_async_client()
    stream = await client.chat.completions.create(
        model=get_model(),
        messages=[...],                                         # the same as /chat
        temperature=0,
        stream=True,
    )
    async for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            yield ServerSentEvent(data=chunk.choices[0].delta.content, event="token")
    yield ServerSentEvent(raw_data="[DONE]", event="done")
```

Step by step:

1. **`response_class=EventSourceResponse`** tells FastAPI to send SSE, not one JSON body.
2. **`stream=True`** asks Groq for small pieces, called **chunks**.
3. **`async for`** is a loop that waits for each next item, like `for await` in JavaScript. While it waits, the server helps other users.
4. **`delta.content`** holds the new text in this chunk. In a full reply the field is `message`; in a stream it is `delta`, the part that is new.
5. **The `if`** skips chunks with no text. Some carry only other information, like the finish reason.
6. **`yield`** sends one event and keeps going. `return` would end the function. A function with `yield` is a **generator**, like `function*` in JavaScript.
7. **The `done` event** tells the client that the answer is complete.

### `data` and `raw_data`

`data` is turned into JSON, and `raw_data` is sent as it is. That is why the tokens above have quotes and `[DONE]` does not.

The JSON is useful. A token can contain a new line, and in SSE a new line has a meaning. As JSON it becomes `\n` inside the quotes, so the event stays on one line. The client calls `JSON.parse()` on each token to get the text back.

### See it arrive

```bash
curl -N -X POST http://127.0.0.1:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"message": "How long does a refund take?"}'
```

`-N` tells curl to show each piece at once, and not to collect them first. Other programs between the server and the user can hold pieces back too, like a proxy. FastAPI already sends a header that asks proxies like Nginx not to, and a small "keep alive" message every 15 seconds when nothing else is sent.

**Read more:** [FastAPI: ServerSentEvent](https://fastapi.tiangolo.com/tutorial/server-sent-events/#serversentevent) · [FastAPI: raw data](https://fastapi.tiangolo.com/tutorial/server-sent-events/#raw-data) · [Groq: streaming an async chat completion](https://console.groq.com/docs/text-chat#streaming-an-async-chat-completion)

## 10. Time to first token

**Time to first token (TTFT)** is how long the user waits before they see anything. For a chat, it often matters more than the total time.

[`ttft.py`](ttft.py) calls both endpoints with "How long does a refund take?" and measures them. We ran it 3 times:

| Run | `/chat` full answer | `/chat/stream` first token | `/chat/stream` full answer |
|---|---|---|---|
| 1 | 0.73 s | 0.44 s | 0.49 s |
| 2 | 0.70 s | 0.58 s | 0.65 s |
| 3 | 0.48 s | 0.43 s | 0.50 s |
| **Average** | **0.64 s** | **0.48 s** | **0.55 s** |

The first token came only about 0.15 seconds before the full `/chat` answer. The gap is small for two reasons:

- **The answer is short.** The prompt asks for 2 to 3 sentences, so little is left to stream after the first token.
- **Most of the wait is before the first token.** `gpt-oss-20b` is a reasoning model: it writes hidden reasoning tokens first (T01), and our code shows only the answer.

The stream also finished a little sooner in total. That does not prove streaming is faster: the script calls `/chat` first, so `/chat` probably pays for opening the first connection to Groq, and 3 runs are too few to be sure.

**When streaming helps most:** long answers and slower models. Then the user reads after half a second, and does not look at a spinner for many seconds.

**Read more:** [Groq: streaming a chat completion](https://console.groq.com/docs/text-chat#streaming-a-chat-completion) · [time.perf_counter](https://docs.python.org/3/library/time.html#time.perf_counter)

## 11. When the LLM fails

Groq is another company's server. One day it will be slow, down, or over our rate limit. Without a plan, our user waits for minutes or gets a `500` that explains nothing. We need three things.

### 1. A timeout

The SDK waits up to **10 minutes** by default. No customer waits that long, so we set `timeout=30.0` in `llm.py`.

### 2. Retries

The SDK already retries twice, after connection errors and after statuses `408`, `409`, `429` and `5xx`. We checked this with a fake Groq:

| Groq answers | Calls the SDK made | Why |
|---|---|---|
| `429` or `500` | 3: the first try and 2 retries | It may work a moment later |
| `404`, a wrong model name | 1 | It will never work, so a retry is a waste |

One trap: the timeout is for **each try**. Three tries of 30 seconds can take about 90 seconds. If that is too long, use a shorter timeout or set `max_retries` lower.

This is not the retry from T02. The SDK retries when the **call** fails. `triage()` retries when the call works but the **reply** is bad.

### 3. A clear error

After the retries, the SDK raises an error. We turn it into an HTTP status with a short message:

```python
try:
    return triage(request.message)
except APIError:
    raise HTTPException(status_code=503, detail=SERVICE_DOWN)
except RuntimeError:
    raise HTTPException(status_code=502, detail="The AI service returned a bad answer.")
```

- **`APIError`** is the parent of all the SDK errors from T01: `RateLimitError`, `APIConnectionError` and the rest. One `except` catches them all.
- **`RuntimeError`** is the one `triage()` raises after two bad replies (T02).
- **`raise HTTPException`** stops the function and sends the error. It is like `res.status(503).json(...)` in Express, but we `raise` it, not `return` it.

| Status | Means | When |
|---|---|---|
| `422` | The client sent bad data | An empty or too long message |
| `502` | We called another service, and its answer was bad | Two bad triage replies |
| `503` | The service is not available now | Groq is down, slow or over the limit |

The first digit says whose problem it is: `4xx` is the client's, `5xx` is the server's.

**Do not send the real error to the user.** It can show private details, like the provider or the model name. The user gets a short message, and the details belong in our logs. Our code does not log them yet; tracing comes in T14. Until then, remember that `503` can also hide our own mistake, like a wrong model name in `.env`.

### Errors inside a stream

Streaming changes the rules. HTTP sends the status **first**, before the body. When Groq fails after ten tokens, we have already sent `200`, and we cannot take it back.

So we send the error as an event:

```python
    except APIError:
        yield ServerSentEvent(data=SERVICE_DOWN, event="error")
        return                                    # stop: no "done" event
```

We made the fake Groq fail after two tokens. The client received this, with status `200`:

```text
event: token
data: "Refunds"

event: token
data: " take"

event: error
data: "The AI service is not available. Please try again later."
```

So a client of a stream must check **the events, not only the status**. `done` means the answer is complete. `error`, or a stream that ends without `done`, means it is not. The SDK does not retry a stream that has started, because the user would see the same words twice.

**The next step** would be a second provider. Our provider is only a setting (T01), so the app could try another one when the first is down. We have not built that.

**Read more:** [FastAPI: handling errors](https://fastapi.tiangolo.com/tutorial/handling-errors/) · [OpenAI Python SDK: errors, retries and timeouts](https://github.com/openai/openai-python#handling-errors) · [Groq: error codes](https://console.groq.com/docs/errors) · [MDN: HTTP status codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status)

## 12. Testing without an API key

As in T02, we test two things separately. Here we test **our code**: the routes, the input checks and the error codes. The quality of the model's answers is a different test, with real calls.

### TestClient

```python
client = TestClient(main.app)

def test_triage_empty_message():
    response = client.post("/triage", json={"message": ""})
    assert response.status_code == 422
```

**`TestClient`** sends requests straight into the app. No server is started. It is like `supertest` in Node.

### A fake in place of the LLM

```python
def test_triage_service_down(monkeypatch):
    def fake_triage(message: str) -> Triage:
        raise APIConnectionError(request=httpx.Request("POST", "https://fake"))

    monkeypatch.setattr(main, "triage", fake_triage)
    response = client.post("/triage", json={"message": "Hello"})
    assert response.status_code == 503
```

- A fake that stands in for the real thing in a test is often called a **mock**.
- **`monkeypatch`** is a pytest tool. It replaces something for one test and puts it back after. We only name it as a parameter, and pytest gives it to us.
- With a fake we can test a broken Groq at any time. With the real one, we would have to wait for a bad day.

**Replace it where it is used.** `main.py` has `from ai_labs.triage import triage`. That gives `main` its own name, `triage`. So we replace `main.triage`. If we replaced it in `ai_labs.triage`, `main` would still hold the real function, and the test would call Groq.

### Proof that no key is needed

```bash
GROQ_API_KEY=fake uv run pytest 03-fastapi-api
```

`load_dotenv()` does not change a variable that is already set, so the code sees `fake`. All 4 tests pass. This works because of section 2: importing the code creates no client.

The 4 tests cover `/health`, a good triage, an empty message (`422`) and Groq down (`503`). They do not cover `/chat`, `/chat/stream` or the `502`.

### Another way: dependency injection

**Dependency injection** means a function does not create what it needs; it receives it from outside. In FastAPI, an endpoint asks for something with `Depends(...)`:

```python
@app.post("/chat")
async def chat(
    request: ChatRequest,
    client: Annotated[AsyncOpenAI, Depends(get_async_client)],
) -> ChatResponse:
    ...
```

A test can then replace it by name, with `app.dependency_overrides[get_async_client] = ...`, and does not need to know where it was imported. Our API is small, so we do not use it yet. It becomes useful when many endpoints share a database or a logged-in user.

**Read more:** [FastAPI: testing](https://fastapi.tiangolo.com/tutorial/testing/) · [pytest: monkeypatch](https://docs.pytest.org/en/stable/how-to/monkeypatch.html) · [FastAPI: dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/) · [FastAPI: testing with overrides](https://fastapi.tiangolo.com/advanced/testing-dependencies/)

## 13. New Python in this topic

| TypeScript / Node | Python |
|---|---|
| `const app = express()` | `app = FastAPI()` |
| `app.get("/health", handler)` | `@app.get("/health")` above the function |
| `res.status(503).json({...})` | `raise HTTPException(status_code=503, detail="...")` |
| `z.string().min(1).max(2000)` (Zod) | `str = Field(min_length=1, max_length=2000)` |
| `for await (const c of stream)` | `async for c in stream:` |
| `async function*` with `yield` | `async def` with `yield` |
| `AsyncIterable<T>` | `AsyncIterable[T]` |
| `client ??= new OpenAI()` | `@cache` above a function that creates it |
| `npm link` | `uv sync` (editable install of our package) |
| `supertest(app)` | `TestClient(app)` |
| `jest.spyOn(...).mockImplementation(fake)` | `monkeypatch.setattr(module, "name", fake)` |

**Read more:** [yield expressions](https://docs.python.org/3/reference/expressions.html#yield-expressions) · [functools.cache](https://docs.python.org/3/library/functools.html#functools.cache)

## 14. Where each interview question is answered

Not sure about a question from the [README](README.md#interview-questions)? Read these sections again.

| Question | Sections |
|---|---|
| 1. Why stream LLM answers to the user? | [7](#7-why-we-stream), [10](#10-time-to-first-token) |
| 2. What is the difference between `def` and `async def` in FastAPI? | [6](#6-def-or-async-def) |
| 3. Server-Sent Events vs WebSockets: when do you use each? | [8](#8-server-sent-events) |
| 4. How do you handle an LLM provider that is slow or down? | [11](#11-when-the-llm-fails) |
| 5. How do you test an API that calls an LLM without paying for calls? | [12](#12-testing-without-an-api-key) |

---

**Next:** run the code in this folder (see the [README](README.md)), then revise with [NOTES.md](NOTES.md) and answer the interview questions.
