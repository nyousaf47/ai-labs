# T04 — Embeddings and chunking (pgvector)

Status: LOCKED. Links checked 15 Dec 2026 (the Hugging Face page blocks scripts; open it in a browser).

**Goal:** turn help articles into vectors, store them in PostgreSQL with pgvector, and find the closest chunks to a question. Explain embeddings, chunking and vector search in an interview.

## 1. Learn (1 h)

Read only the parts named.

- Sentence Transformers quickstart: "Sentence Transformer": https://sbert.net/docs/quickstart.html
- The embedding model card: "Usage (Sentence-Transformers)", "Intended uses" (384 numbers per text; long text is cut at 256 word pieces): https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2
- pgvector: "Getting Started", "Storing", "Querying", "Indexing", "HNSW": https://github.com/pgvector/pgvector
- pgvector for Python: "Psycopg 3": https://github.com/pgvector/pgvector-python

## 2. Build (3–4 h)

Runs on the Mac: Docker Desktop, no API key. The model downloads once from Hugging Face (about 90 MB).

**Order changed (16 Dec 2026):** the lab steps (2–3) are done in T04. Postgres, ingest, search and the HNSW test (steps 4, 8–10) are built in the T05 lab. The product steps are built after T07, together with T05–T07.

**Spec first.** In the product repo, use the `new-spec` skill: `docs/specs/004-knowledge-search/` with `intent.md` (your words), `spec.md`, `plan.md`. Build only from the approved plan.

**Lab folder** `04-embeddings/` (experiments):

1. Add the product to ai-labs as an editable package, so lab scripts can import it.
2. `embed_test.py`: embed 5 sentences and print the similarity between pairs. Check that "refund" and "money back" score close.
3. `chunk_compare.py`: chunk the articles two ways, fixed size with overlap and by heading. Print chunk counts and one sample of each.

**Product repo** (`src/`, `tests/`; final names come from the plan):

4. `docker-compose.yml`: PostgreSQL with pgvector (`pgvector/pgvector` image). A `make db` target. `CREATE EXTENSION vector`.
5. `data/help/`: 8–10 short help articles for the made-up shop (delivery, returns, refunds, accounts, payments). You write them; they are the knowledge base for T05–T07.
6. `DATABASE_URL` in `config.py`. Dependencies: `sentence-transformers`, `pgvector`, `psycopg[binary]`.
7. A knowledge package: the chunker you chose in step 3, an embedder (model loaded on first use, like the LLM client), and a store for the `chunks` table (`id`, `doc`, `heading`, `text`, `embedding vector(384)`).
8. Ingest: a `make ingest` target that embeds and inserts every chunk; running it twice gives no duplicates.
9. Search: embed a question and return the top 3 chunks by cosine distance, with scores.
10. Add an HNSW index. Compare `EXPLAIN` before and after.
11. Tests: the chunker (no text lost, no empty chunks, overlap kept). No database or model needed in `make test`.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`04-embeddings/README.md` (spoken, section by section):
- what an embedding is, in your own words
- your two chunking methods and which found better chunks
- why the vector has 384 numbers, and what happens to long text
- what the HNSW index changes

## 4. Interview prep (45 min)

**Terms:** embedding, vector, dimension, cosine similarity, chunk, chunk overlap, vector database, pgvector, nearest neighbour, HNSW index.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. What is an embedding, and why is it useful for search?
2. How do you choose a chunk size?
3. Why use pgvector instead of a separate vector database?
4. What is approximate nearest neighbour search, and what do you give up?
5. What happens if you change the embedding model after ingesting?

## Done when

- [ ] Spec 004 approved and built; `make check` passes
- [ ] All articles ingested, and search returns sensible chunks for 5 test questions
- [ ] `04-embeddings/` and the product changes pushed; no key in any commit
- [ ] Folder README written
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T04 written (`notes/T04_EMBEDDINGS_CHUNKING.md`)
