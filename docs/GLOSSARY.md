# Glossary

Terms learned in the topics, in plain English. One line each, tied to what was built.
Added when a topic is done. Grouped by topic, newest last.

| Term | Meaning (plain English) | Topic | Where we used it |
|---|---|---|---|
| uv | Python tool that creates the project, installs packages, makes the virtual environment and runs code. Like npm and nvm in one | T00 | `uv init`, `uv add`, `uv run` |
| pyproject.toml | The project file: name, Python version, packages, tool settings. Like `package.json` | T00 | Repo root |
| Virtual environment | A private folder of packages for one project (`.venv`). Like `node_modules`. Without it, Python installs packages for the whole computer | T00 | `.venv/`, made by uv |
| Lock file | Records the exact version of every package, so every install is the same. Like `package-lock.json` | T00 | `uv.lock` |
| Dev dependencies | Packages only for building, not for running the app. Like `devDependencies` | T00 | pytest and ruff (`uv add --dev`) |
| Type hints | Labels for types, like `price: float`. Python does not check them when the code runs; the editor can warn | T00 | Every function in `fetch.py` |
| Runtime | The time when the code is running, not when it is written | T00 | Pydantic checks data at runtime |
| Pydantic | Library that checks data when an object is created. Like Zod | T00 | `Product` model in `models.py` |
| ValidationError | The error Pydantic raises when data breaks a rule. Shows the field, the reason and the bad value | T00 | `price=-1`, missing `in_stock` |
| Lax mode | Pydantic's default: it converts safe values, like the text `"10"` to `10.0` | T00 | `test_price_text_is_converted` |
| Strict mode (Pydantic) | Pydantic setting that turns off conversion: `"10"` for a float is an error. `Field(strict=True)` or `ConfigDict(strict=True)` | T00 | Lesson section 7 |
| async / await | Lets the program wait for slow outside work, like an API call, without blocking other work | T00 | `fetch_products()` with httpx |
| Event loop | The part that runs async code. In Python you start it yourself with `asyncio.run()`; Node starts it for you | T00 | `asyncio.run(main())` |
| Blocking call | A call that stops everything until it finishes, like `time.sleep()`. Inside async code, it stops the event loop | T00 | Interview question 3 |
| Entry point | The file and function where the program starts: `main()` plus `if __name__ == "__main__":` | T00 | Bottom of `fetch.py` |
| pytest | Python test runner. Finds `test_` files and functions and runs them. Like Jest | T00 | `test_models.py` |
| assert | Built-in check in a test. Fails the test if the condition is false. Like `expect(...).toBe(...)` | T00 | `test_valid_product` |
| Linter | Tool that finds code problems and style issues. Ruff does linting and formatting. Like ESLint + Prettier | T00 | `uv run ruff check` |
| Docstring | A `"""text"""` note on the first line of a file, function or class. Like JSDoc | T00 | Every file and function |
| Comprehension | A one-line loop that builds a list. Like `map()` and `filter()` | T00 | `cheap = [p for p in prices if p < 10]` |
| Tuple | A list that cannot change after it is made: `(10, 20)`. Like a readonly TS tuple | T00 | `point` in `practice.py` |
| Model | A program that makes a prediction from an input. Its rules are learned from examples, not written by hand | T01 | `openai/gpt-oss-20b` |
| Weights | The numbers inside a model that it multiplies its input by. Learned in training; they decide every answer | T01 | Lesson section 1: the house price example |
| Parameters | A model's weights and biases together. The size of a model is counted in parameters | T01 | gpt-oss-20b: about 21 billion |
| Training | Showing a model many examples and nudging its weights after each one, so its guesses get better. Done by the model maker | T01 | Lesson section 1; we never train |
| Open-weight model | A model whose weights are published, so anyone can download and run it | T01 | gpt-oss-20b, run by Groq |
| LLM | Large Language Model. An AI model that reads text and writes the next tokens. It runs on the provider's servers, not on our computer | T01 | `openai/gpt-oss-20b` on Groq |
| Provider | The company that runs the model and sells API access. Groq hosts models made by others; OpenAI hosts its own | T01 | Groq and OpenAI in `.env` |
| Inference | Running a trained model to get an answer. Every API call is one inference | T01 | Each `chat.completions.create` call |
| SDK | A ready-made package that makes the API calls for you. You call a function; it sends the request | T01 | `openai` Python package |
| API key | The password that tells the provider who is calling. Kept in `.env`, never in code | T01 | `GROQ_API_KEY`, `OPENAI_API_KEY` |
| python-dotenv | Package that reads `.env` into environment variables. Like the `dotenv` npm package. Used on a developer's machine; production sets real environment variables | T01 | `load_dotenv()` in every file |
| Token | A small piece of text the model reads and writes. About 4 characters, or ¾ of a word | T01 | `response.usage` |
| Input / output tokens | Input: what we send (prompt, history). Output: what the model writes. Both are charged; output usually costs more | T01 | 97 input / 110 output on Groq |
| Reasoning tokens | Hidden thinking tokens a reasoning model writes before the answer. Not shown, but charged as output | T01 | 46 on Groq, 25 on OpenAI |
| finish_reason | The field that says why the model stopped: `stop` (done), `length` (cut off at the token limit), `tool_calls`, `content_filter` | T01 | `choices[0].finish_reason` in `response_shape.py` |
| usage | The part of the reply with the token counts: input, output, total, and sometimes reasoning | T01 | `response.usage` in `chat.py` |
| Context window | The most tokens a model can handle in one request: system prompt, history, question and answer together | T01 | Why `chat_loop.py` trims history |
| Temperature | Controls how random the answer is. 0: the same answer for the same input. Higher: more varied | T01 | `temperature.py`: Bean & Bliss 3 times at 0 |
| System prompt | The developer's rules for the model, sent as the `system` message. The user does not see it | T01 | "Answer in 2 short sentences" |
| Chat history | The list of earlier messages the app resends on every call, because the model has no memory | T01 | `messages` list in `chat_loop.py` |
| Stateless | Each API call stands alone: the model keeps nothing between calls. The app must send everything it needs every time | T01 | Why `chat_loop.py` resends `messages` |
| Sliding window | Keep the system prompt plus only the last few messages, so tokens and cost stay under control. The model forgets older details | T01 | `MAX_HISTORY = 4` |
| Rate limit | How many requests or tokens the provider allows per minute or per day (RPM, RPD, TPM, TPD) | T01 | Groq Free plan limits |
| OpenAI-compatible API | An API that accepts the same requests and sends back the same response shape as OpenAI's, so the OpenAI SDK can call it | T01 | Groq through `base_url` |
| Revoke | Turn an API key off in the provider's dashboard, so nobody can use it. First step if a key leaks | T01 | Interview question 6 |
| Prompt | The text we send to the model: instructions plus the input. The model's answer depends on how clear it is | T02 | `prompt_test.py`: vague vs clear |
| Zero-shot | A prompt with no example. Works when the task is simple or a schema sets the format | T02 | `triage.py` system prompt |
| One-shot / few-shot | A prompt with one example / a few examples of the expected output. Showing, not only telling. Each example adds input tokens | T02 | Clear prompt in `prompt_test.py` (one-shot) |
| Hallucination | The model invents facts that are not in the input or not true, and says them with confidence | T02 | Vague prompt invented an email and a phone number |
| Structured output | Getting the model's answer in a fixed shape (like JSON with set fields) that code can use | T02 | `Triage` reply in `triage.py` |
| JSON schema | A standard description of a JSON shape: fields, types, allowed values, required fields | T02 | `Triage.model_json_schema()` |
| JSON mode | `response_format` type `json_object`: the reply is always valid JSON, but the fields are not checked | T02 | Read in Groq docs; not tested |
| Strict mode | `json_schema` with `strict: true`: the provider forces the reply to match the schema exactly while the model writes | T02 | `triage.py` on `gpt-oss-20b` |
| Constrained decoding | How strict mode works: at each step, the provider removes the tokens that would break the schema before one is picked | T02 | Strict mode in `triage.py` |
| Best-effort mode | `json_schema` with `strict: false`, the default: the model tries to follow the schema, but can miss it or return a `400` error | T02 | Read in Groq docs; we use strict mode |
| Validation | Checking data against rules in our own code. Pydantic's `model_validate_json()` parses and checks in one step | T02 | Every reply in `triage()` |
| Retry | Trying a failed call again. We retry once, then stop with a clear error, because each call costs time and tokens | T02 | `for attempt in range(2)` |
| Regression test | A test that checks a change did not break something that worked before. For prompts: rerun the same samples after every change | T02 | `samples.py` before and after the urgency rules |
| Endpoint | One address of an API together with its HTTP method | T03 | `POST /triage` in `main.py` |
| FastAPI | Python web framework that checks data with Pydantic and builds a `/docs` page. Like Express with Zod built in | T03 | `main.py` |
| Decorator | A line starting with `@` above a function that adds something to it | T03 | `@app.get("/health")`, `@cache` |
| Request body | The data a client sends with a `POST` request, usually JSON | T03 | `TriageRequest`, `ChatRequest` |
| Status code | The number in an HTTP response that says how it went: `2xx` good, `4xx` the client's problem, `5xx` the server's problem | T03 | `422`, `502` and `503` |
| Threadpool | A group of threads that run blocking code next to the event loop, so the server stays free. FastAPI uses it for plain `def` endpoints | T03 | `/triage` |
| Streaming | Sending the answer in small pieces while the model writes it | T03 | `/chat/stream` |
| Stream chunk | One small piece of a streamed answer. The new text is in `delta.content` | T03 | `async for chunk in stream` |
| Server-Sent Events (SSE) | A standard for sending many messages from server to client over one HTTP response | T03 | `EventSourceResponse` |
| WebSocket | A connection that stays open where both sides can send at any time | T03 | Read in docs; not used yet |
| Time to first token (TTFT) | How long the user waits before the first piece of the answer appears | T03 | `ttft.py`: 0.48 s on average |
| Generator | A function with `yield`: it gives back items one at a time and keeps going | T03 | `chat_stream()` |
| Package | A folder of Python files that other code imports by name | T03 | `src/ai_labs/` |
| src layout | Keeping the package inside a `src/` folder | T03 | `src/ai_labs/` |
| Editable install | Installing our own package so that changes in its files work at once. Like `npm link` | T03 | `uv sync` |
| Timeout | The longest time we wait for a reply before we stop with an error | T03 | `timeout=30.0` in `llm.py` |
| Mock | A fake that replaces a real part in a test, like the LLM call | T03 | `fake_triage` in `test_api.py` |
| Dependency injection | A function receives what it needs from outside and does not create it. Easy to replace in tests | T03 | Read in docs (`Depends()`); not used yet |
| Vector | An ordered list of numbers with a fixed length, like `[4, 3]`. It can be seen as an arrow with a direction and a length | T04 | Shape `(6, 384)` |
| Embedding | A vector that a model makes from a text, so that texts with a similar meaning get close vectors. Every embedding is a vector, not every vector is an embedding | T04 | `model.encode()` in `embed_test.py` |
| Dimension | How many numbers a vector has. Fixed by the model, not by the text | T04 | all-MiniLM-L6-v2: 384 |
| Cosine similarity | A score for how close two vectors point: near 1 is the same meaning, near 0 is unrelated | T04 | `model.similarity()`: refund ↔ money back 0.56 |
| Semantic search | Search by meaning: embed the question and find the closest chunks | T04 | `search_compare.py` |
| Keyword search | Search by the same words. Misses a match when the words differ | T04 | "refund" vs "money back" |
| Word piece | A word or part of a word, the unit a model reads. Our model reads at most 256; longer text is cut off silently | T04 | Why chunks stay at 100 words |
| Chunk | A small piece of a longer text, stored and searched on its own, with its own vector. Best when it is about one thing | T04 | `chunk_compare.py` |
| Chunk overlap | Words repeated at the start of the next chunk, so a sentence cut in the middle is not lost | T04 | 20 words in `chunk_fixed()` |
| Vector database | A database that stores vectors and finds the closest ones to a query | T04 | Ours is PostgreSQL with pgvector, built in T05 |
| pgvector | Postgres extension that adds a `vector` column type and vector search (`<=>` for cosine distance) | T04 | `vector(384)` column; built in T05 |
| Nearest neighbour | The stored vector closest to the query vector | T04 | First item of `order` in `search_compare.py` |
| Approximate nearest neighbour (ANN) | Search that checks only part of the data to be fast, and can sometimes miss the true closest one | T04 | HNSW in pgvector |
| HNSW index | An ANN index: a graph in layers that the search jumps through, from long jumps to short ones | T04 | `USING hnsw (embedding vector_cosine_ops)`; built in T05 |
| Recall | Of the true closest results, how many the search found | T04 | The cost of an ANN index |
| Top k | The k best results of a search. With k = 3, the best 3 | T04 | We take 3 |
| Recall@k | How often the right chunk is in the top k results. Measured with test questions | T04 | `search_compare.py`: 5 of 5 in the top 3 |
| Ingesting | Preparing documents for search: cut, embed and store them, before any question | T04 | Embedding all chunks once in `search_compare.py` |
| RAG | Retrieval-augmented generation: find the right document chunks first, then the LLM answers only from them | T05 | `answer.py`: hybrid → rerank → top 3 → Groq |
| Retrieval | The search step of RAG: finding the chunks that can answer the question | T05 | `HybridIndex.search()` |
| BM25 | Keyword scoring: a chunk scores higher when it has the question's words, especially rare ones | T05 | `rank-bm25` in memory; pg_textsearch in Postgres |
| Full-text search | Search by words inside a database, with word cleaning (lowercase, roots, no small words) | T05 | pg_textsearch with `text_config='english'` |
| pg_textsearch | Postgres extension (Tiger Data) for BM25 ranking: `ORDER BY text <@> 'query'` | T05 | `chunks_text_bm25` index |
| Hybrid search | Run keyword and vector search, then merge the two lists | T05 | `hybrid.py` |
| Reciprocal rank fusion (RRF) | Merge ranked lists by position: each list adds 1 / (60 + rank) to a chunk | T05 | `rrf()` in `hybrid.py` |
| Bi-encoder | A model that turns one text into one vector; texts are embedded separately and compared | T05 | all-MiniLM-L6-v2 (T04) |
| Cross-encoder | A model that reads two texts together and gives one relevance score; accurate but slow | T05 | ms-marco-MiniLM-L6-v2 |
| Reranker | A second, more accurate step that re-sorts the top few search results | T05 | `rerank()`: top 10 → top 3 |
| Citation | The id of a chunk the answer used, so the answer can be checked | T05 | `sources` in the `Answer` reply |
| Grounding | Making the model answer only from given facts, not from memory | T05 | System prompt + citation check |
| Query plan | How Postgres will run a query: which index, which scan. `EXPLAIN` shows it | T05 | `vector_plan()` in `pg_search.py` |
| Sequential scan | Postgres reads every row. Cheaper than an index for small tables | T05 | 40 rows: Seq Scan cost 21.22 vs HNSW 44.30 |
| Query rewriting | An LLM turns a short or unclear question into a full one before the search: "And for express?" becomes "How much does express delivery cost?" | T05 | Lesson section 10; not built yet |
| Fine-tuning | Training an existing model a little more with our own examples. It changes how the model behaves; RAG changes what it reads | T05 | Lesson section 11; not used |
| Pipeline | A fixed list of steps, where each step gives its result to the next one | T05 | Lesson section 2 |
| Ingestion pipeline | Prepares documents before any question: load, cut, embed, store. Runs again when a document changes | T05 | `ingest.py` |
| Retrieval pipeline | Finds the best chunks for a question: search, merge, rerank | T05 | `pg_search.py`, `hybrid.py`, `rerank.py` |
| Generation pipeline | Builds the prompt from the chunks, calls the LLM and checks the reply | T05 | `answer.py` |
| Vanilla RAG | The basic version: one vector search, then the LLM. Also called naive or baseline RAG | T05 | Lesson section 12 |
| Advanced RAG | The same fixed flow with better steps, like hybrid search and reranking | T05 | What we built |
| Agentic RAG | An agent decides if, where and how often to search. Search is a tool it can call | T05 | Not built yet; search becomes a tool in T06 |
| GraphRAG | RAG that uses a graph of people and things and how they connect, made from the documents | T05 | Lesson section 12; not built |
