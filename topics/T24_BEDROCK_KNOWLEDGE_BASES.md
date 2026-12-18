# T24 — Bedrock Knowledge Bases

Status: DRAFT. Refreshed before the topic starts.

**Goal:** build the help-article RAG as a managed Bedrock Knowledge Base, and compare it with your own T05 RAG using the T12 evals. Explain managed vs custom RAG in an interview.

**Check at refresh:** the cost of each vector store. S3 Vectors needs no infrastructure; Aurora PostgreSQL reuses T19. OpenSearch Serverless may have a minimum charge; avoid it unless the cost is clear.

## 1. Learn (1.5 h)

Read only the parts named.

- Knowledge Bases: "How knowledge bases work", "Build a knowledge base with vector stores", "Test your knowledge base": https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html
- Vector store setup: the "Amazon S3 Vectors" and "Amazon Aurora (RDS)" tabs: https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-setup.html
- Aurora as a knowledge base: "Preparing Aurora PostgreSQL to be used as a Knowledge Base for Amazon Bedrock": https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraPostgreSQL.VectorDB.html
- Bedrock pricing: "Knowledge Bases": https://aws.amazon.com/bedrock/pricing/

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `24-knowledge-bases/`; Terraform in the product repo's `infra/` where it supports it.

1. Data source: the T18 S3 bucket with the help articles.
2. Knowledge base with S3 Vectors (or Aurora from T19). Pick an embedding model and a chunking strategy; write down both.
3. Sync, then test in the console with 5 questions.
4. Code: `Retrieve` (chunks only) and `RetrieveAndGenerate` (answer with citations) from Python.
5. Run the T12 test set: recall@k and faithfulness for the Knowledge Base vs your T05 hybrid + rerank.
6. Change one setting (chunk size, number of results, or reranking if offered) and run again.
7. Re-sync after changing an article. Compare with your T20 event flow.
8. Delete the knowledge base and vector store; check the budget.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`24-knowledge-bases/README.md` (spoken, section by section):
- how a Knowledge Base works, step by step
- your choices: vector store, embedding model, chunking
- managed vs your own RAG: the eval table
- when you would pick each for a client

## 4. Interview prep (45 min)

**Terms:** Bedrock Knowledge Base, data source, sync, vector store, S3 Vectors, Retrieve API, RetrieveAndGenerate API, chunking strategy, metadata filtering.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. Managed RAG (Knowledge Bases) vs building your own: how do you decide?
2. Which vector store would you pick for a Knowledge Base, and why?
3. How do you keep a Knowledge Base in sync with changing documents?
4. How do you limit results to one customer's or one team's documents?
5. How do you prove the managed RAG is as good as the custom one?

## 5. Exam practice (45 min)

Domains 1 and 2: Knowledge Bases, vector stores and data questions. Note every wrong answer and why.

## Done when

- [ ] `24-knowledge-bases/` pushed; no key or account id in any commit
- [ ] Eval table (Knowledge Base vs T05) in the README
- [ ] Knowledge base and vector store deleted; budget checked
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T24 written (`notes/T24_BEDROCK_KNOWLEDGE_BASES.md`)
