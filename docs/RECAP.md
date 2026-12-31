# Recap

Everything covered so far, in one file: one or two lines per idea. Read it to revise quickly. Each topic title opens its full lesson.
A topic is added when it is done, newest last.

## [T00 — Python basics](../00-python-basics/LESSON.md)

| Idea | In short |
|---|---|
| **uv** | One tool for the project, packages and Python version. Like npm and nvm together |
| **Virtual environment** | A private folder of packages for one project (`.venv`). Like `node_modules` |
| **`pyproject.toml`, `uv.lock`** | The packages we chose, and the exact versions installed. `uv sync` installs them |
| **How a file runs** | Top to bottom. Importing a file runs it too |
| **`if __name__ == "__main__"`** | True only when the file is run directly, so an import does not start the program |
| **Indentation** | Replaces curly brackets: the lines indented under a colon belong to it |
| **Basic values** | `int`, `float`, `str`, `True`/`False`, `None`. Text with values inside: `f"Hello {name}"` |
| **List** | Ordered, can change: `[1, 2]`. Like an array. `items[-1]` is the last item, `items[1:3]` is a slice |
| **Tuple** | Ordered, cannot change: `(1, 2)`. For a small fixed group. Unpack it with `x, y = point` |
| **Dict** | Keys and values: `{"name": "pen"}`. `d["key"]` fails if the key is missing, `d.get("key")` gives `None` |
| **`if` / `elif` / `else`** | `elif` means "else if" |
| **Loops** | `for x in items`. `enumerate()` adds the index, `.items()` gives keys and values, `range(1, 6)` is 1 to 5 |
| **Comprehension** | `map` and `filter` in one line: `[p for p in prices if p < 10]` |
| **Functions** | `def label(name: str) -> str:`. A default value makes a parameter optional. `return` gives a value back, `print` only shows it |
| **Lambda** | A one-line function: `lambda p: p.price` is `p => p.price` |
| **Type hints** | Labels for the editor. Python does not check them when the code runs |
| **Classes** | `class B(A):` means B extends A |
| **Pydantic** | Checks data when an object is created, like Zod. Bad data raises `ValidationError` |
| **Required or optional field** | No default means required. `\| None` only allows the value `None` |
| **Lax and strict types** | By default, Pydantic turns the text `"10"` into `10.0`. With `strict=True` it rejects it |
| **async / await** | Lets other work run while we wait for a network or database. Does not help heavy CPU work |
| **Event loop** | Runs the async code. We start it with `asyncio.run()`; `asyncio.gather()` is `Promise.all` |
| **httpx** | HTTP calls, like `fetch`. `raise_for_status()` turns a 4xx or 5xx into an error |
| **pytest** | Runs the `test_*` functions. `assert` checks a value, `pytest.raises` expects an error |
| **Ruff** | Finds problems and formats code. Like ESLint and Prettier together |

## [T01 — LLM basics](../01-llm-basics/LESSON.md)

| Idea | In short |
|---|---|
| **Model and weights** | A function with learned numbers. The numbers are the weights |
| **Training and inference** | Training sets the weights. Inference uses them to answer. Our API calls are only inference |
| **LLM** | A model trained on a huge amount of text. It predicts the next token, one at a time |
| **Provider** | The company that runs the model and sells access by API. Ours is Groq |
| **API key and `.env`** | The key lives in `.env`, never in git. If it leaks, revoke it first |
| **OpenAI-compatible API** | Same requests and replies as OpenAI, so one SDK calls many providers. The provider is a setting |
| **Messages and roles** | `system` is our rules, `user` is the question, `assistant` is the model's answer |
| **The reply** | Text in `choices[0].message.content`, token counts in `usage` |
| **`finish_reason`** | Why the model stopped. `stop` is good, `length` means the answer was cut off |
| **Failed calls** | The SDK raises an error for each status: 401 bad key, 404 wrong model, 429 over a limit |
| **Token** | A small piece of text, about 4 characters. Cost and limits are counted in tokens |
| **Hidden tokens** | Formatting and reasoning tokens count too. Read `usage`, never guess |
| **Context window** | The most tokens one request can hold: prompt, history, question and answer together |
| **Temperature** | How random the answer is. 0 for the same answer, higher for ideas. It is not quality |
| **No memory** | Each call is separate. The app keeps the chat history and sends it every time |
| **Sliding window** | Keep the system message and the last few messages. Costs less, but older details are forgotten |
| **Rate limit** | How much we can use per minute or day. Over it, the API returns `429` |
| **Models change** | Providers retire models. Keep the model name in `.env`, not in the code |

## [T02 — Prompts and structured output](../02-structured-output/LESSON.md)

| Idea | In short |
|---|---|
| **Structured output** | The answer comes back as data with set fields, so code can use it |
| **Clear prompt** | Role, rules, format, example. What we leave out, the model guesses |
| **System and user message** | Our instructions go in `system`, the customer's text in `user` |
| **Zero-shot, one-shot, few-shot** | No example, one example, a few examples. Each example adds input tokens |
| **Hallucination** | The model invents something and sounds sure. A narrow task and small output lower the risk |
| **JSON mode** | Always valid JSON, but the fields are not checked |
| **`Literal`** | Only these exact values: `Literal["low", "medium", "high"]`. Include `"other"` as a way out |
| **JSON schema** | A standard description of a JSON shape. Pydantic makes it with `model_json_schema()` |
| **Strict mode** | The provider forces the reply to match our schema. It is off unless we set `strict: True` |
| **Constrained decoding** | How strict mode works: tokens that would break the schema cannot be picked |
| **Strict schema rules** | Every field required, no extra fields. A value that can be missing is `str \| None`, with no default |
| **Schema and prompt** | The schema sets the shape. The prompt sets the meaning, like what "high" urgency is |
| **`model_validate_json()`** | Parses the reply and checks it in one step. We check even after strict mode |
| **Retry once** | Catch `ValidationError`, try once more, then raise a clear error |
| **Right format, wrong answer** | A reply can match the schema and still be wrong. No schema catches that |
| **Regression test** | Run the same samples after every prompt or model change, to see if something else broke |

## [T03 — AI API with FastAPI and streaming](../03-fastapi-api/LESSON.md)

| Idea | In short |
|---|---|
| **Web API and endpoint** | A program that answers HTTP requests. An endpoint is one method and address, like `POST /triage` |
| **Why an API in the middle** | A website can call it, and the API key stays on our server |
| **FastAPI** | Python web framework, like Express with Zod built in. It makes a `/docs` page for free |
| **Package** | Shared code in `src/ai_labs/`, imported by name. `uv sync` installs it, and changes work at once |
| **Client on first use** | Create it in a function with `@cache`, not at import. Then tests need no key |
| **Request body** | A Pydantic model as a parameter. Bad input gets a `422` before our code runs |
| **`async def`** | For an async client with `await`. The server helps other users while it waits |
| **Plain `def`** | For a sync client. FastAPI runs it in a separate thread |
| **Blocking the event loop** | A sync call inside `async def` makes every user wait. 5 requests of 1 second took 5 seconds, not 1 |
| **Streaming** | Send the answer in pieces as the model writes it. The model is not faster; the user starts reading sooner |
| **Time to first token** | How long the user waits before they see anything |
| **Server-Sent Events** | One-way messages from server to client over normal HTTP. Ours are `token`, `done` and `error` |
| **WebSocket** | Both sides can send at any time. For live voice, not needed for a simple chat answer |
| **`yield`** | Sends one item and keeps going. `return` ends the function |
| **Timeout** | The SDK waits 10 minutes by default. We set 30 seconds, for each try |
| **SDK retries** | Twice, for connection errors, `429` and `5xx`. Not for a wrong key or model name |
| **422, 502, 503** | Bad input, a bad answer from the LLM, the LLM is not available |
| **Error in a stream** | The status `200` is already sent, so we send an `error` event |
| **`TestClient`** | Calls the app in a test without starting a server. Like `supertest` |
| **`monkeypatch`** | Replaces the LLM call with a fake for one test. Replace it where it is used |
| **Dependency injection** | A function receives what it needs from outside. In FastAPI: `Depends()` |

## [T04 — Embeddings and chunking](../04-embeddings/LESSON.md)

| Idea | In short |
|---|---|
| **Vector** | An ordered list of numbers with a fixed length, like `[4, 3]`. Think of an arrow with a direction and a length |
| **Embedding** | A vector that a model makes from a text. Similar meaning, close vectors |
| **Dimension** | How many numbers a vector has. Fixed by the model, not by the text |
| **Keyword, semantic, hybrid** | Keyword search finds the same words, semantic search the same meaning. Hybrid uses both |
| **Ingest, then search** | Ingest once: cut, embed, store. Search: embed the question with the same model, take the closest |
| **Cosine similarity** | How close two vectors point: near 1 is the same meaning, near 0 is unrelated. Not a percentage |
| **Search always finds something** | There is always a closest chunk, even when no chunk has the answer |
| **Input limit** | Every embedding model reads only so many tokens. Longer text can be cut off with no error |
| **Chunk** | A small piece of a longer text, stored and searched on its own, with its own vector. Best with one topic |
| **Overlap** | The last words repeat in the next chunk, so a sentence cut in the middle is not lost |
| **Heading in the chunk** | Cut by heading, split long sections, put the heading back. Customers often use the heading's words |
| **Top k** | Take the best few chunks, not only the first. The right one is often second or third |
| **pgvector** | Vectors inside PostgreSQL. `<=>` is cosine distance: smallest first |
| **Exact and approximate search** | Exact checks every row. Approximate checks some: faster, but it can miss a close one |
| **HNSW** | An approximate index: a graph in layers, from long jumps to short steps |
| **Recall, recall@k** | Of the right results, how many we found. Recall@k: how often the right chunk is in the top k |
| **Changing the model** | Embed everything again. Old and new vectors cannot be compared |

## [T05 — RAG: hybrid search, reranking, citations](../05-rag/LESSON.md)

| Idea | In short |
|---|---|
| **RAG** | Find the right text first, then the LLM answers only from it. An open-book exam |
| **Why RAG** | Private documents, new facts, less guessing, and sources. Very short documents can go straight into the prompt |
| **Three pipelines** | Ingestion prepares the documents, in the background. Retrieval finds the chunks and generation writes the answer, for every question |
| **Retrieval and generation** | The search half and the answer half. An answer can only be as good as the chunks we send |
| **BM25** | Keyword scoring: rare words count more, repeating a word helps less each time, long texts get no free points |
| **Full-text search** | Keyword search in a database, with clean words: lowercase, no small words, word roots |
| **Hybrid search** | Run keyword and vector search, then merge. Exact words and meaning |
| **Reciprocal rank fusion** | Merge by place, not by score: each list gives 1 / (60 + rank) |
| **Bi-encoder and cross-encoder** | One reads each text alone and is fast. The other reads both texts together and is more accurate, but slow |
| **Reranker** | Sorts a short list again, more carefully. It cannot bring back a chunk that search missed |
| **Chunk ids and citations** | Every chunk we send has an id. The model cites it, and code checks that we really sent it |
| **A citation is not proof** | The source can be right and a detail still wrong. That needs evals |
| **"I don't know"** | Allow it in the prompt, and test it with questions that have no answer |
| **Wrong answer** | Look at the chunks. Not sent: retrieval. Sent: generation |
| **Better retrieval** | Measure, then fix documents, chunks, hybrid, reranker. One change at a time |
| **When not RAG** | Live data: a tool. A few rules: the prompt. Behaviour: the prompt or fine-tuning |
| **Types of RAG** | Vanilla: one vector search. Advanced: better steps. Agentic: an agent decides when to search. GraphRAG: uses connections |
| **Query plan** | `EXPLAIN` shows how Postgres runs a query. For small tables it reads every row, and that is right |
