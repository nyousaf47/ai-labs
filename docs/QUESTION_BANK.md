# Question Bank

Interview questions from each topic. IDs: `T01-Q1`, `T01-Q2`…
Model answers are in each topic's `NOTES.md`, under "Model answers".

| ID | Question | Model answer |
|---|---|---|
| T00-Q1 | Why use a virtual environment? | [notes](../00-python-basics/NOTES.md#model-answers) |
| T00-Q2 | What does Pydantic give you that type hints alone do not? | [notes](../00-python-basics/NOTES.md#model-answers) |
| T00-Q3 | When is `async` useful in Python, and when does it not help? | [notes](../00-python-basics/NOTES.md#model-answers) |
| T00-Q4 | How do you structure a small Python service so it is easy to test? | [notes](../00-python-basics/NOTES.md#model-answers) |
| T00-Q5 | How is Python dependency management different from npm? | [notes](../00-python-basics/NOTES.md#model-answers) |
| T01-Q1 | What is a token, and why does it matter for cost? | [notes](../01-llm-basics/NOTES.md#model-answers) |
| T01-Q2 | What is a context window? What happens when a chat is longer than it? | [notes](../01-llm-basics/NOTES.md#model-answers) |
| T01-Q3 | When do you set temperature to 0? | [notes](../01-llm-basics/NOTES.md#model-answers) |
| T01-Q4 | Does an LLM remember earlier chats? How does a chatbot "remember"? | [notes](../01-llm-basics/NOTES.md#model-answers) |
| T01-Q5 | How would you design an app so you can switch LLM providers easily? | [notes](../01-llm-basics/NOTES.md#model-answers) |
| T01-Q6 | Where do you keep API keys, and what do you do if one is committed by mistake? | [notes](../01-llm-basics/NOTES.md#model-answers) |
| T02-Q1 | What makes a good system prompt? | [notes](../02-structured-output/NOTES.md#model-answers) |
| T02-Q2 | What is the difference between zero-shot and few-shot prompting? | [notes](../02-structured-output/NOTES.md#model-answers) |
| T02-Q3 | How do you get reliable JSON out of an LLM? | [notes](../02-structured-output/NOTES.md#model-answers) |
| T02-Q4 | Strict mode guarantees the schema. Why validate again in your code? | [notes](../02-structured-output/NOTES.md#model-answers) |
| T02-Q5 | What do you do when the model returns bad output? | [notes](../02-structured-output/NOTES.md#model-answers) |
| T02-Q6 | How would you test that a prompt still works after you change it? | [notes](../02-structured-output/NOTES.md#model-answers) |
| T03-Q1 | Why stream LLM answers to the user? | [notes](../03-fastapi-api/NOTES.md#model-answers) |
| T03-Q2 | What is the difference between `def` and `async def` in FastAPI? | [notes](../03-fastapi-api/NOTES.md#model-answers) |
| T03-Q3 | Server-Sent Events vs WebSockets: when do you use each? | [notes](../03-fastapi-api/NOTES.md#model-answers) |
| T03-Q4 | How do you handle an LLM provider that is slow or down? | [notes](../03-fastapi-api/NOTES.md#model-answers) |
| T03-Q5 | How do you test an API that calls an LLM without paying for calls? | [notes](../03-fastapi-api/NOTES.md#model-answers) |
| T04-Q1 | What is an embedding, and why is it useful for search? | [notes](../04-embeddings/NOTES.md#model-answers) |
| T04-Q2 | How do you choose a chunk size? | [notes](../04-embeddings/NOTES.md#model-answers) |
| T04-Q3 | Why use pgvector instead of a separate vector database? | [notes](../04-embeddings/NOTES.md#model-answers) |
| T04-Q4 | What is approximate nearest neighbour search, and what do you give up? | [notes](../04-embeddings/NOTES.md#model-answers) |
| T04-Q5 | What happens if you change the embedding model after ingesting? | [notes](../04-embeddings/NOTES.md#model-answers) |
| T04-Q6 | What is a vector, and how is it different from an embedding? | [notes](../04-embeddings/NOTES.md#model-answers) |
| T04-Q7 | What is chunking, and why do we need it? | [notes](../04-embeddings/NOTES.md#model-answers) |
| T04-Q8 | How does semantic search work, from document to result? | [notes](../04-embeddings/NOTES.md#model-answers) |
| T04-Q9 | Keyword search or semantic search: when do you use which? | [notes](../04-embeddings/NOTES.md#model-answers) |
| T04-Q10 | How do you measure if search is good? | [notes](../04-embeddings/NOTES.md#model-answers) |
| T05-Q1 | Explain RAG to a non-technical client. | [notes](../05-rag/NOTES.md#model-answers) |
| T05-Q2 | Why use hybrid search instead of only vector search? | [notes](../05-rag/NOTES.md#model-answers) |
| T05-Q3 | What does a reranker do, and what does it cost? | [notes](../05-rag/NOTES.md#model-answers) |
| T05-Q4 | How do you stop the model from making up an answer? | [notes](../05-rag/NOTES.md#model-answers) |
| T05-Q5 | A client says the bot gives wrong answers. How do you find out if it is retrieval or generation? | [notes](../05-rag/NOTES.md#model-answers) |
| T05-Q6 | When is RAG the wrong choice? | [notes](../05-rag/NOTES.md#model-answers) |
| T05-Q7 | How does RAG work, step by step? | [notes](../05-rag/NOTES.md#model-answers) |
| T05-Q8 | What is BM25? | [notes](../05-rag/NOTES.md#model-answers) |
| T05-Q9 | How do you improve bad retrieval? | [notes](../05-rag/NOTES.md#model-answers) |
| T05-Q10 | RAG or fine-tuning: when do you use which? | [notes](../05-rag/NOTES.md#model-answers) |
| T05-Q11 | Why do we need RAG? | [notes](../05-rag/NOTES.md#model-answers) |
| T05-Q12 | What are the ingestion, retrieval and generation pipelines? | [notes](../05-rag/NOTES.md#model-answers) |
| T05-Q13 | What is vanilla RAG, and what other types of RAG are there? | [notes](../05-rag/NOTES.md#model-answers) |
