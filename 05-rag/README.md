# 05 — RAG: hybrid search, reranking, citations

**Goal:** answer customer questions from our own help articles, with sources, and say "I don't know" when the answer is not there. Explain RAG, and how to improve it, in an interview.

**Read in this order:** the [plan](../topics/T05_RAG_RETRIEVAL.md), [LESSON.md](LESSON.md) to learn, the code in this folder to practise, then [NOTES.md](NOTES.md) to revise.

[T04](../04-embeddings/README.md) found the right piece of text. This topic improves that search and adds the answer:

```
question
   │
   ├──► keyword search (BM25) ── top 20 ─┐
   │                                     ├─► RRF merge ─► top 10 ─► rerank ─► top 3
   └──► vector search ────────── top 20 ─┘                                      │
                                                                                ▼
                 answer + sources ◄── check in code ◄── LLM: answer only from these 3
```

## What you learn

1. **RAG:** find the right text first, then let the LLM answer only from it.
2. **Keyword search with BM25:** why rare words count more.
3. **Hybrid search:** run keyword and vector search, and merge them by rank (RRF).
4. **Reranking:** a slower, more careful model sorts the short list again.
5. **Grounded answers:** rules in the prompt, a strict reply, and a citation check in code.
6. **Finding the problem:** is a wrong answer caused by the search or by the LLM?
7. **Pipelines and types:** ingestion, retrieval and generation, and how vanilla, advanced, agentic and graph RAG differ.

## Files

| File | What it is |
|---|---|
| [`LESSON.md`](LESSON.md) | The lesson: the concepts first (Part A), then how we built them (Part B) |
| [`NOTES.md`](NOTES.md) | Revision: the key code, common traps, and model answers to the interview questions |
| [`keyword_search.py`](keyword_search.py) | BM25 in memory, compared with vector search on 4 questions |
| [`vector_search.py`](vector_search.py) | The T04 vector search in memory. Other files import it |
| [`ingest.py`](ingest.py) | Creates the table and its two indexes, and saves the 40 chunks with their vectors |
| [`pg_search.py`](pg_search.py) | Both searches in SQL, and the query plan with and without the index |
| [`hybrid.py`](hybrid.py) | Merges the two result lists with RRF |
| [`rerank.py`](rerank.py) | Reranks the top 10 and keeps 3 |
| [`answer.py`](answer.py) | The full flow: search, rerank, ask the LLM, check the citations |
| [`questions.py`](questions.py) | 10 test questions: what each search found, and the answers |
| [`test_rag.py`](test_rag.py) | 7 tests for chunk ids, keyword search, RRF, citations and the hit count |

Shared code: [`knowledge.py`](../src/ai_labs/knowledge.py) loads and cuts the [T04 articles](../04-embeddings/articles/), and [`store.py`](../src/ai_labs/store.py) connects to the database.

## How to run

From the repo root. The database runs in Docker, so start Docker Desktop first. `answer.py` and `questions.py` also need a Groq key in `.env`.

```bash
uv sync                                       # install packages from uv.lock
uv run pytest 05-rag                          # run the tests (no key or database)
uv run python 05-rag/keyword_search.py        # keyword vs vector, in memory
uv run python 05-rag/hybrid.py                # the merged top 5, in memory

make db-up                                    # start PostgreSQL in Docker
make ingest                                   # save the chunks (run again after a change)
uv run python 05-rag/pg_search.py             # both searches in SQL, and the query plans
uv run python 05-rag/rerank.py                # hybrid order and reranked order

uv run python 05-rag/answer.py "Do you take PayPal?"     # ask your own question
uv run python 05-rag/questions.py             # all 10 test questions
make db-down                                  # stop the database (the data is kept)
```

The first run downloads the embedding model and the reranker from Hugging Face. The first `make db-up` builds the database image.

## Results

**Keyword or vector search:** the first result of each, in memory.

| Question | Keyword | Vector | Better |
|---|---|---|---|
| Do you take PayPal? | `payment-methods-1` | `payment-methods-1` | Both right |
| My code for the pickup point | `delivery-options-4` | `delivery-options-4` | Both right |
| How do I get my money back? | `refunds-2` (has the words "money back") | `refunds-5` | Keyword |
| I forgot my login details | `account-and-password-4` (has the word "details") | `account-and-password-2` (reset your password) | Vector |

**Retrieval:** 7 of the 10 test questions have an answer in the articles. Together they need 9 facts.

| Method | Facts found in the top 3 |
|---|---|
| Vector | 9 of 9 |
| Hybrid | 9 of 9 |
| Hybrid + rerank | 9 of 9 |

**Answers:**

| Questions | Result |
|---|---|
| 5 that need one fact | The needed fact and the right source every time; two small wording slips (below) |
| 2 that need two facts | All right, both chunks cited |
| 3 that are not in the articles | "I don't know" for all three, with no sources |

**Query plan for the vector search:**

| Plan | Estimated cost |
|---|---|
| Sequential scan (what Postgres chose for 40 rows) | 21.22 |
| HNSW index (sequential scans turned off) | 44.30 |

`pytest` passes all 7 tests.

## What surprised us

- Reranking changed nothing. With 40 short chunks, simple vector search already found every fact, so our test cannot show which method is best.
- Postgres did not use our vector index. For 40 rows, reading the whole table is cheaper.
- Keyword search in Postgres did better than in memory on "I forgot my login details". It removes small words like "my" and uses word roots.
- The model wrote "$9.99", but the article says "9.99". It also wrote "bank transfer", but the article only says "your bank". The sources were right, so our citation check could not catch either one. Checking the text of an answer needs evals (T12).

## Interview questions

Answer each one out loud, then compare with the model answers in [NOTES.md](NOTES.md#model-answers).

1. Explain RAG to a non-technical client.
2. Why use hybrid search instead of only vector search?
3. What does a reranker do, and what does it cost?
4. How do you stop the model from making up an answer?
5. A client says the bot gives wrong answers. How do you find out if it is retrieval or generation?
6. When is RAG the wrong choice?
7. How does RAG work, step by step?
8. What is BM25?
9. How do you improve bad retrieval?
10. RAG or fine-tuning: when do you use which?
11. Why do we need RAG?
12. What are the ingestion, retrieval and generation pipelines?
13. What is vanilla RAG, and what other types of RAG are there?

**Terms to explain:** RAG, retrieval, keyword search, BM25, full-text search, hybrid search, reciprocal rank fusion, reranker, cross-encoder, bi-encoder, citation, grounding, hallucination, query rewriting, fine-tuning, query plan, sequential scan, vanilla RAG, advanced RAG, agentic RAG, GraphRAG, ingestion pipeline, retrieval pipeline, generation pipeline. Meanings are in the [glossary](../docs/GLOSSARY.md).
