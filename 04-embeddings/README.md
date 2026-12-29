# 04 — Embeddings and chunking

**Goal:** turn help articles into vectors, find the chunk that answers a question by its meaning, and explain embeddings, chunking and vector search in an interview.

**Read in this order:** the [plan](../topics/T04_EMBEDDINGS_CHUNKING.md), [LESSON.md](LESSON.md) to learn, the code in this folder to practise, then [NOTES.md](NOTES.md) to revise.

The job in this topic: a customer asks a question in their own words, and we find the part of our 9 help articles that answers it. The database part (pgvector, HNSW) is explained in the lesson and built in T05.

## What you learn

1. **Vectors and embeddings:** a model turns text into a list of numbers, and texts with a similar meaning get close numbers.
2. **Cosine similarity:** one score for how close two texts are, and what that score does not tell us.
3. **Chunking:** why we cut long texts, how big a chunk should be, and the common ways to cut.
4. **Semantic search:** the full flow from document to result, and how it differs from keyword search.
5. **Vector databases:** pgvector, exact and approximate search, and the HNSW index.
6. **Testing search:** the same questions after every change, with known answers.

## Files

| File | What it is |
|---|---|
| [`LESSON.md`](LESSON.md) | The lesson: the concepts first (Part A), then how we built them (Part B) |
| [`NOTES.md`](NOTES.md) | Revision: the key code, common traps, and model answers to the interview questions |
| [`articles/`](articles/) | 9 help articles for a made-up shop. T05 uses them too |
| [`embed_test.py`](embed_test.py) | Embeds 6 sentences and prints the score of every pair |
| [`chunk_compare.py`](chunk_compare.py) | Three ways to cut the articles, with the number and size of the chunks |
| [`search_compare.py`](search_compare.py) | Asks 5 questions with four chunking methods, and shows where the answer came |
| [`test_chunks.py`](test_chunks.py) | 5 tests for the chunkers: overlap, short text, headings, long sections, no lost words |

## How to run

From the repo root. No API key is needed:

```bash
uv sync                                          # install packages from uv.lock
uv run python 04-embeddings/embed_test.py        # scores for 6 sentences
uv run python 04-embeddings/chunk_compare.py     # chunk counts and sizes (no model needed)
uv run python 04-embeddings/search_compare.py    # 5 questions, 4 methods
uv run pytest 04-embeddings                      # run the tests (no model needed)
```

The first run of `embed_test.py` or `search_compare.py` downloads the model from Hugging Face, about 90 MB.

## Results

**Similarity:** some of the pairs from `embed_test.py`.

| Pair | Score |
|---|---|
| "When will my order arrive?" and "How long does delivery take?" | 0.64 |
| "How do I get a refund?" and "I want my money back." | 0.56 |
| "How do I get a refund?" and "How do I reset my password?" | 0.34 |
| "How long does delivery take?" and "How do I reset my password?" | -0.05 |

**Chunk sizes, in words:**

| Method | Chunks | Smallest | Biggest | Average |
|---|---|---|---|---|
| fixed: 100 words, 20 overlap | 28 | 21 | 100 | 81 |
| heading: one chunk per section | 39 | 16 | 163 | 42 |
| combined: by heading, long sections split | 40 | 16 | 100 | 42 |

The fourth method, **context**, is combined with the heading put back at the start of each chunk.

**Search:** the score of the best chunk, and the place of the chunk that has the answer.

| Question | fixed | heading | combined | context |
|---|---|---|---|---|
| Can I return something I bought in the sale? | 0.67 · 2nd | 0.70 · 1st | 0.72 · 1st | 0.75 · 1st |
| I was charged twice for one order | 0.57 · 1st | 0.67 · 1st | 0.67 · 1st | 0.81 · 1st |
| How much does express delivery cost? | 0.67 · 1st | 0.78 · 1st | 0.78 · 1st | 0.78 · 1st |
| My parcel says delivered but it is not here | 0.73 · 1st | 0.69 · 4th | 0.69 · 4th | 0.71 · 1st |
| How long until I get my money back? | 0.53 · 1st | 0.64 · 3rd | 0.64 · 3rd | 0.66 · 3rd |
| **Answer in the top 3** | 5 of 5 | 4 of 5 | 4 of 5 | 5 of 5 |

We use **context** in T05. It finds as many answers as fixed, and its chunks are about half as long and hold one topic each.

`pytest` passes all 5 tests.

## What surprised us

- Removing the heading made search worse. The words the customer used were often only in the heading.
- The simple fixed method found as many answers as our best method. Its weak point is what is in the chunk: mixed topics.
- "Refund" and "reset my password" scored 0.34. The model also picks up how a sentence is written, not only what it means.
- Search always returns something. "Do you offer a student discount?" is not in our articles, and still got a best chunk, with 0.31.

## Interview questions

Answer each one out loud, then compare with the model answers in [NOTES.md](NOTES.md#model-answers).

1. What is an embedding, and why is it useful for search?
2. How do you choose a chunk size?
3. Why use pgvector instead of a separate vector database?
4. What is approximate nearest neighbour search, and what do you give up?
5. What happens if you change the embedding model after ingesting?
6. What is a vector, and how is it different from an embedding?
7. What is chunking, and why do we need it?
8. How does semantic search work, from document to result?
9. Keyword search or semantic search: when do you use which?
10. How do you measure if search is good?

**Terms to explain:** embedding, vector, dimension, cosine similarity, semantic search, keyword search, word piece, chunk, chunk overlap, vector database, pgvector, nearest neighbour, approximate nearest neighbour, HNSW index, recall, recall@k, top k, hybrid search. Meanings are in the [glossary](../docs/GLOSSARY.md).
