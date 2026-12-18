# T05 — RAG retrieval: hybrid search, reranking, citations

Status: LOCKED. Links checked 16 Dec 2026 (the Hugging Face page blocks scripts; open it in a browser).

**Goal:** answer customer questions from the T04 help articles, with sources, and say "I don't know" when the answer is not there. Explain RAG and how to improve retrieval in an interview.

## 1. Learn (1 h)

Read only the parts named.

- BM25 keyword search in Python: "Usage" (initialising, ranking documents): https://github.com/dorianbrown/rank_bm25
- pgvector: "Hybrid Search" (keyword + vector, merged with reciprocal rank fusion): https://github.com/pgvector/pgvector
- Sentence Transformers quickstart: "Cross Encoder": https://sbert.net/docs/quickstart.html
- Bi-encoder vs cross-encoder: "Cross-Encoder vs. Bi-Encoder", "When to use Cross- / Bi-Encoders?": https://sbert.net/examples/cross_encoder/applications/README.html
- Retrieve and rerank: "Retrieve & Re-Rank Pipeline", "Retrieval: Bi-Encoder", "Re-Ranker: Cross-Encoder": https://sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html
- The reranker model card: "Usage with SentenceTransformers": https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2
- BM25 inside Postgres: "Getting Started", "Querying", "Verifying Index Usage": https://github.com/timescale/pg_textsearch

## 2. Build (3 h)

Lab folder: `05-rag/`. Local PostgreSQL in Docker (`docker-compose.yml`): pgvector for vectors, pg_textsearch for BM25. The in-memory versions stay for comparison and tests. The answer step uses Groq (Free plan). The reranker model downloads once from Hugging Face.

1. Shared code: move the article loader and the T04 "context" chunker (combined, heading in the text) into `src/ai_labs/`, so `05-rag/` can import them. Give each chunk an id, like `refunds-2`.
2. `keyword_search.py`: BM25 keyword search in memory (`rank-bm25`). Find one question keyword search gets right and vector search gets wrong, and one the other way round.
3. `ingest.py` and `pg_search.py`: save the chunks with their vectors in Postgres, with an HNSW index and a BM25 index. Search both in SQL, and compare the query plan with and without the index (`EXPLAIN`, from T04).
4. `hybrid.py`: run both searches and merge the two lists with reciprocal rank fusion (RRF).
5. `rerank.py`: take the top 10 from hybrid search, rerank them with the cross-encoder, keep the top 3.
6. `answer.py`: send the top 3 chunks to the LLM with a system prompt: answer only from these chunks, cite the chunk ids, say "I don't know" if the answer is not there.
7. Check the citations in code: every cited id must be one of the chunks sent.
8. `questions.py`: 10 test questions (5 answerable, 3 not in the articles, 2 that need two chunks). Record retrieval hits for vector, hybrid and hybrid + rerank, and the answers.

**Product build later** (after T07, with spec 004): the same Postgres setup, and `POST /ask` returning the answer and its sources.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`05-rag/README.md` (section by section):
- the RAG flow: question → search → rerank → prompt → answer with sources
- keyword vs vector vs hybrid: your examples where each one wins
- what reranking changed in your 10 questions
- how the app says "I don't know", and why that matters

## 4. Interview prep (45 min)

**Terms:** RAG, retrieval, keyword search, BM25, full-text search, hybrid search, reciprocal rank fusion, reranker, cross-encoder, bi-encoder, citation, grounding, hallucination.

**Questions:** each one split into small questions, answered in 1–2 lines, then one short answer.
1. Explain RAG to a non-technical client.
2. Why use hybrid search instead of only vector search?
3. What does a reranker do, and what does it cost?
4. How do you stop the model from making up an answer?
5. A client says the bot gives wrong answers. How do you find out if it is retrieval or generation?
6. When is RAG the wrong choice?

## Done when

- [ ] `05-rag/` pushed; no key in any commit
- [ ] 10 test questions run for all three methods, results in the README
- [ ] Answers cite only chunks that were sent, and say "I don't know" for the 3 questions not in the articles
- [ ] Folder README written
- [ ] 6 questions practised; model answers in the notes
- [ ] Notes for T05 written (`notes/T05_RAG_RETRIEVAL.md`)
