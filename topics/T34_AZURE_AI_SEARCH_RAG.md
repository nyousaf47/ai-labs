# T34 — Azure AI Search and RAG

Status: DRAFT. Refreshed before the topic starts.

**Goal:** build the help-article RAG on Azure AI Search (now named Foundry IQ), and compare it with T05 and T24. Explain RAG on Azure in an interview.

**Hands-on only if T33's open check allowed it.** The Free tier of AI Search allows 1 service per subscription, 50 MB, 3 indexes, and may be deleted when unused.

## 1. Learn (1.5 h)

Read only the parts named.

- Foundry IQ (Azure AI Search) introduction: "What is classic search?", "What is agentic retrieval?", "How they compare": https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search
- RAG on Azure AI Search: "Classic RAG pattern for Foundry IQ", "Modern RAG with agentic retrieval", "Choose between agentic retrieval and classic RAG": https://learn.microsoft.com/en-us/azure/search/retrieval-augmented-generation-overview
- Pricing tiers: "Dedicated pricing model", "Feature availability by tier" (Free tier limits): https://learn.microsoft.com/en-us/azure/search/search-sku-tier
- Free services list (AI Search always-free limits): https://azure.microsoft.com/en-us/pricing/free-services

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `34-azure-search/`.

1. A Free tier search service. An index with text, vector and metadata fields.
2. Load the T04 chunks and their embeddings (or let Azure embed them). Note which you chose and why.
3. Queries: keyword, vector, and hybrid with the semantic ranker if Free allows it.
4. RAG: the top chunks plus the T33 model, with citations, as in T05.
5. Run the T12 test set. Table: Azure AI Search vs T05 (your own) vs T24 (Bedrock Knowledge Base).
6. Read how agentic retrieval differs; write when you would use it.
7. Delete the service.

If not hands-on: design the index and queries on paper from the docs, with the field list and settings.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`34-azure-search/README.md` (spoken, section by section):
- the index design
- keyword vs vector vs hybrid on Azure
- the three-way comparison table
- classic RAG vs agentic retrieval

## 4. Interview prep (45 min)

**Terms:** Azure AI Search, Foundry IQ, index, indexer, skillset, vector field, hybrid search, semantic ranker, agentic retrieval.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. How would you build RAG on Azure?
2. What does the semantic ranker do?
3. What is agentic retrieval, and when is it worth it?
4. How do you compare RAG systems on different clouds fairly?

## 5. Exam practice (45 min)

Domains "Implement generative AI and agentic solutions" (RAG parts) and "Implement information extraction solutions": Microsoft Learn practice questions. Note every wrong answer and why.

## Done when

- [ ] `34-azure-search/` pushed; no key or subscription id in any commit
- [ ] Comparison table (or paper design) in the README
- [ ] Search service deleted (if created)
- [ ] 4 questions answered out loud and checked against the model answers
- [ ] Notes for T34 written (`notes/T34_AZURE_AI_SEARCH_RAG.md`)
