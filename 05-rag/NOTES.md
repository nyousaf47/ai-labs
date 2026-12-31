# T05 — RAG: notes

Revision notes for this topic. To learn it, read [LESSON.md](LESSON.md) first. The topic overview is in [README.md](README.md).

## Big ideas

- **RAG is an open-book exam.** First find the right text, then the LLM answers only from it.
- **RAG does not train the model.** It changes what is in the prompt.
- **We need RAG for four reasons:** private documents, new facts, less guessing, and sources.
- **Three pipelines:** ingestion prepares the documents, retrieval finds the chunks, generation writes the answer.
- **An answer can only be as good as the chunks we send.**
- **BM25 scores by words.** Rare words count more, and long texts get no free points.
- **Hybrid search runs keyword and vector search.** They fail in different places.
- **RRF merges by rank, not by score,** because the two scores have different scales.
- **A reranker reads the question and the chunk together.** More accurate, but slow, so only for a short list.
- **A reranker cannot bring back a chunk that search did not find.**
- **Stop made-up answers in layers:** good search, clear rules, a strict reply, a check in code, evals.
- **A citation is not proof.** The source can be right and a detail wrong.
- **Wrong answer? Look at the chunks first.** Not sent: retrieval. Sent: generation.
- **Vanilla RAG is one vector search, then the LLM.** Advanced adds steps, agentic lets an agent decide, GraphRAG uses connections.
- **RAG is for facts in documents.** Live data needs a tool, and behaviour needs the prompt or fine-tuning.

## The flow

```
question ─┬─► keyword search (BM25) ─ top 20 ─┐
          └─► vector search ───────── top 20 ─┴─► RRF ─► top 10 ─► rerank ─► top 3
                                                                               │
              answer + sources ◄── citation check ◄── LLM (only these 3) ◄─────┘
```

## Our project: key code

```python
# RRF: only the rank counts, not the score
for ranked in ranked_lists:
    for rank, (chunk, _) in enumerate(ranked, start=1):
        scores[chunk.id] = scores.get(chunk.id, 0.0) + 1 / (60 + rank)

# Rerank: question and chunk together, one score per pair
scores = get_reranker().predict([(question, chunk.text) for chunk in chunks])

# Citations: every source must be a chunk we sent
sent = {chunk.id for chunk in chunks}
unknown = [source for source in answer.sources if source not in sent]
```

```sql
-- Vector search: cosine distance, smallest first
SELECT id FROM chunks ORDER BY embedding <=> %(vector)s LIMIT 20;

-- BM25: <@> gives a negative score, smallest first
SELECT id FROM chunks
ORDER BY text <@> to_bm25query(%(question)s, 'chunks_text_bm25') LIMIT 20;
```

## Our project: results

| What | Result |
|---|---|
| Facts in the top 3, from 10 questions | Vector 9 of 9, hybrid 9 of 9, hybrid + rerank 9 of 9 |
| 7 questions with an answer | The needed facts and the right sources every time |
| 3 questions with no answer in the articles | "I don't know" for all three |
| Keyword search wins | "How do I get my money back?": the chunk has those words |
| Vector search wins | "I forgot my login details" → reset your password |
| Query plan for 40 rows | Sequential scan (21.22), cheaper than HNSW (44.30) |
| Two slips | "$9.99", but the article says "9.99"; "bank transfer", but the article says "your bank" |

## Common traps

- Adding a BM25 score to a cosine score. The scales are different: merge by rank.
- Reranking everything. It runs once per chunk, for every question.
- Reranking only 3 chunks to keep 3. It can change the order, but not which chunks are sent.
- Strict JSON checks the shape, not the truth. `"refunds-9"` is a valid string and may not exist.
- Not allowing "I don't know". Search always returns something, so the model tries to use it.
- Testing only questions that have an answer. Add some that do not.
- Forgetting to delete old chunks. The bot then cites a rule that changed.
- Putting access rules in the prompt. Filter in the search, before the text reaches the LLM.
- `<@>` in pg_textsearch gives a negative score: the smallest is the best match.
- BM25 with only 2 texts can give a word a weight of 0. Use a few more in a test.
- Not logging the chunks. Then nobody can say if a wrong answer was retrieval or generation.
- Adding a reranker without a test. It costs time, and it may change nothing.

## Terms

RAG, retrieval, keyword search, BM25, full-text search, hybrid search, reciprocal rank fusion, bi-encoder, cross-encoder, reranker, citation, grounding, hallucination, query rewriting, fine-tuning, query plan, sequential scan, vanilla RAG, advanced RAG, agentic RAG, GraphRAG, ingestion pipeline, retrieval pipeline, generation pipeline. Meanings: [glossary](../docs/GLOSSARY.md).

## Model answers

Try each question first: say or write the answer without looking, then compare. The questions alone are in the [README](README.md#interview-questions).

A good answer starts with the answer itself, gives one example, and ends with the trade-off or the last step.

**1. Explain RAG to a non-technical client.**

An AI model doesn't know your company's rules, so it might guess. RAG fixes that. It's like an open-book exam. First, the system finds the right parts of your own documents. Then the AI answers only from those parts, and shows which ones it used. If the answer isn't there, it can say "I don't know", and a person can help.

*Remember: it may guess → find first → answer with sources.*

<details>
<summary>More detail</summary>

- *What is the problem?* The model never read your documents. It can sound sure and still be wrong.
- *What does RAG do?* It searches your documents for every question, and gives the best parts to the AI.
- *What do you get?* Answers from your own rules, with sources. When a rule changes, you update the document, and nobody has to train the AI again.
- *My example:* I built this for a made-up shop with 9 help articles. Three test questions were not in the articles, and it said "I don't know" to all three.
</details>

**2. Why use hybrid search instead of only vector search?**

Vector search finds the same meaning, but it can miss exact words, like a product code. Keyword search is the opposite: it finds exact words, but not other words with the same meaning. So I run both and merge them. I can't add the scores, because the scales are different. I use reciprocal rank fusion, which looks only at the position in each list.

*Remember: exact words + meaning → merge by rank.*

<details>
<summary>More detail</summary>

- *Where does keyword search win?* Codes, names and rare words.
- *Where does vector search win?* When users ask in their own words.
- *How do you merge?* Each list gives 1 / (60 + rank). A chunk that both searches like goes to the top.
- *What does it cost?* Two indexes and two searches per question.
- *My example:* "I forgot my login details" found the password reset with vector search, but my in-memory keyword search found the wrong page. For "How do I get my money back?", keyword search had the better first result.
</details>

**3. What does a reranker do, and what does it cost?**

A reranker is a second step after search. It reads the question and one chunk together, and gives a relevance score. That's more accurate than comparing two vectors. But it's slower, because it runs for every chunk on every question. So I rerank only a short list, like the top 10, and keep the best 3.

*Remember: reads both together → accurate → slow → short list only.*

<details>
<summary>More detail</summary>

- *Why is it more accurate?* It is usually a cross-encoder: it sees both texts at once. An embedding model makes each vector alone.
- *Why not use it for everything?* Nothing can be prepared before the question comes.
- *What does it cost?* Time on every question. A hosted one also costs money by use.
- *What can it not do?* Bring back a chunk that search did not find.
- *My example:* with 40 chunks, it changed nothing: all methods found 9 of 9 facts. So I would test it before I add it.
</details>

**4. How do you stop the model from making up an answer?**

I use layers. First, good search, so the right text is in the prompt. Then the prompt says: answer only from this text, or say "I don't know". The reply is structured JSON with its sources, and my code checks that every source is a chunk I really sent. It's not perfect, because a detail can still be wrong. So I also need evals.

*Remember: search → rules → strict reply → code check → evals.*

<details>
<summary>More detail</summary>

- *What does the code check?* Every source was sent, an answer has a source, and "I don't know" has none. If the check fails, I retry once, then stop with an error.
- *Why is a citation not enough?* It shows which chunk was used, not that every word is right.
- *My example:* all three questions that weren't in the articles got "I don't know". But once the model wrote "$9.99", and the article only says "9.99". The source was right, so my check didn't catch it. I haven't built evals for this yet.
</details>

**5. A client says the bot gives wrong answers. How do you find out if it is retrieval or generation?**

I take the wrong answers and look at the chunks that were sent to the model. If the right chunk wasn't there, it's a retrieval problem: a missing document, chunking or search. If it was there and the answer is still wrong, it's generation: the prompt or the model. Then I add those questions to a test set and run it after every change.

*Remember: look at the chunks. Not sent = retrieval. Sent = generation.*

<details>
<summary>More detail</summary>

- *What do I need?* Logs with the question, the chunks and the answer.
- *What do I check first in retrieval?* Is the answer in the documents at all, and is it the newest version?
- *How do I measure?* The two halves apart: recall at k for retrieval, and whether the answer is supported by the chunks for generation.
- *My example:* each of my test questions lists the chunks it needs, so I can see at once if the search found them.
</details>

**6. When is RAG the wrong choice?**

RAG is for facts in documents. If the data is live, like an order status, I would call an API or a database instead. If there are only a few rules, I put them in the prompt, with no search. And if the problem is tone or format, that's the prompt's job, or maybe fine-tuning.

*Remember: live data → tool. Few rules → prompt. Behaviour → prompt or fine-tuning.*

<details>
<summary>More detail</summary>

- *Why not for live data?* The document copy is already old when the customer asks.
- *Why not for counting?* "How many orders in May?" needs all the rows. Search returns only a few chunks.
- *Can they work together?* Yes. A support bot can use RAG for the refund rules and a tool for the customer's order.
</details>

**7. How does RAG work, step by step?**

There are two parts. First, I prepare the documents: I split them into chunks, embed each chunk, and store it in a database. Then, for every question, I search for the best chunks, add them to the prompt, and the LLM answers only from them, with the sources. In a better version, I use hybrid search and a reranker before the LLM.

*Remember: chunk → embed → store. Then search → prompt → answer + sources.*

<details>
<summary>More detail</summary>

- *What does the name mean?* Retrieval is the search. Augmented means we add the text to the prompt. Generation is the LLM's answer.
- *Does the model learn our data?* No. It reads the text for this one question.
- *My example:* I take the top 20 from keyword and from vector search, merge them, rerank the top 10, and send 3 chunks. Then my code checks the citations.
</details>

**8. What is BM25?**

BM25 is a scoring method for keyword search. A text gets a higher score when it has the words of the question, and rare words count more than common ones. For example, "PayPal" tells us more than "you". It also corrects for long texts. It's fast and needs no AI model, but it doesn't understand meaning.

*Remember: same words, rare words count more, no meaning.*

<details>
<summary>More detail</summary>

- *What about repeated words?* They help, but less each time.
- *What do databases add?* They clean the words: lowercase, no small words, and word roots, so "returns" matches "returned".
- *My example:* "I forgot my login details" failed in my simple version, because it matched "details" on the wrong page. In Postgres, with word cleaning, it worked.
</details>

**9. How do you improve bad retrieval?**

First I measure, with a test set of real questions. Then I look at what fails. If the document is missing or old, I fix that first. If the chunks are unclear, I improve the chunking. If exact words are missed, I add keyword search. If the right chunk is found but too low, I add a reranker. I change one thing at a time and test again.

*Remember: measure → documents → chunks → hybrid → rerank. One change at a time.*

<details>
<summary>More detail</summary>

- *What about short follow-up questions?* "And for express?" has no context. An LLM can rewrite it into a full question before the search.
- *What about results for the wrong customer or language?* Filter on metadata in the search. This is also a security rule.
- *Why one change at a time?* If I change two things, I don't know which one helped.
- *My example:* adding the heading to each chunk moved one answer from fourth place to first. Adding a reranker changed nothing on my small data.
</details>

**10. RAG or fine-tuning: when do you use which?**

RAG changes what the model reads. Fine-tuning changes how the model behaves. So for facts, like company documents, I use RAG: I can update a document, and I can show the source. For a special style or format, I try the prompt first, and then maybe fine-tuning. For company knowledge, I start with RAG.

*Remember: facts → RAG. Behaviour → fine-tuning.*

<details>
<summary>More detail</summary>

- *What is fine-tuning?* Training an existing model a little more, with our own examples.
- *Why not for facts?* When a fact changes, I must train again, and the model can't show where the fact came from.
- *Can I use both?* Yes: fine-tuning for the style, RAG for the facts.
- *My experience:* I have built RAG. I haven't fine-tuned a model.
</details>

**11. Why do we need RAG?**

An LLM has never read our private documents, and its knowledge stops at a certain date. So it can guess or give an old answer. RAG gives it the right text with every question. The answer comes from our own documents, I can update it by changing a document, and I can show the source. If the documents are very short, I don't need RAG: I can put them in the prompt.

*Remember: private, new, less guessing, sources.*

<details>
<summary>More detail</summary>

- *Why not put all the documents in every prompt?* Many documents don't fit in the context window, and I pay for all the tokens with every question.
- *Why not train the model on them?* When a fact changes, I must train again, and the model can't show the source.
- *Does RAG stop all wrong answers?* No. It makes them less likely. I still need checks and tests.
</details>

**12. What are the ingestion, retrieval and generation pipelines?**

The ingestion pipeline prepares the documents: load, split into chunks, embed and store. The retrieval pipeline takes a question and finds the best chunks: search, merge and rerank. The generation pipeline puts those chunks in the prompt, calls the LLM and checks the answer. Ingestion runs in the background, when documents change. The other two run for every question, so they must be fast.

*Remember: ingestion prepares, retrieval finds, generation writes.*

<details>
<summary>More detail</summary>

- *What must be the same in ingestion and retrieval?* The embedding model. If not, the vectors can't be compared.
- *Why does it help to separate them?* I can find a problem faster. Old text is ingestion, wrong chunks are retrieval, and a wrong answer from the right chunks is generation.
- *What happens when a document changes?* Only ingestion runs again for that document, and its old chunks are deleted.
- *My example:* one script does the ingestion. It is safe to run again: it updates chunks and removes old ones. Search and reranking are the second part, and the LLM call with a citation check is the third.
</details>

**13. What is vanilla RAG, and what other types of RAG are there?**

Vanilla RAG is the basic version: one vector search, and then the LLM answers from the chunks. Advanced RAG keeps the same fixed flow, but adds better steps, like hybrid search and reranking. In agentic RAG, an agent decides if it must search, where, and if it must search again. GraphRAG uses a graph of how things connect. I start simple, and add more only when my tests show a problem.

*Remember: vanilla = one search. Advanced = better steps. Agentic = the LLM decides. Graph = connections.*

<details>
<summary>More detail</summary>

- *When is agentic RAG worth it?* For questions with many steps or many data sources. It is often slower, costs more and is harder to test.
- *When does GraphRAG help?* When the answer is in the connections between many documents, or in the main topics of all of them.
- *Are these names official?* No. Teams use them a little differently, so I explain what the system does.
- *My example:* I built a fixed flow with hybrid search, a reranker and a citation check. That is more than vanilla, but it is not agentic. I have not built GraphRAG.
</details>

## Practice questions

Answer each one out loud, then open the answer.

<details>
<summary><b>1. A chunk is 1st in keyword search and 3rd in vector search. Another is 2nd in both. Which one wins with RRF?</b></summary>

The first chunk gets 1/61 + 1/63 = 0.03227. The second gets 1/62 + 1/62 = 0.03226. The first one wins, by almost nothing. RRF makes the differences between the top places small.
</details>

<details>
<summary><b>2. Why can we embed the chunks before the question, but not rerank them?</b></summary>

An embedding needs only the chunk. A cross-encoder needs the question and the chunk together, and the question does not exist yet.
</details>

<details>
<summary><b>3. The right chunk is in place 15 after the merge. We rerank the top 10. What happens?</b></summary>

The reranker never sees it, so it cannot help. We can rerank more chunks, which is slower, or improve the first search.
</details>

<details>
<summary><b>4. The LLM returns valid JSON with the source <code>refunds-9</code>. What happens in our code?</b></summary>

Pydantic accepts it, because it is a string. Then `citation_problem()` sees that we never sent `refunds-9`. We ask once more. If the second reply is bad too, the code stops with an error.
</details>

<details>
<summary><b>5. All three methods found 9 of 9 facts. Can we say that they are equally good?</b></summary>

No. The test is too easy: 40 short chunks and 10 questions. When the simplest method has a perfect score, no other method can be better. We need more chunks and harder questions.
</details>

<details>
<summary><b>6. We built an HNSW index, and the query plan shows a sequential scan. Is something broken?</b></summary>

No. Postgres compares the estimated costs. For 40 rows, reading the whole table is cheaper. For a test, `SET enable_seqscan = off` shows that the index can be used.
</details>

<details>
<summary><b>7. A customer asks: "I sent a return back. How long until the money is in my bank?" Why is this harder than a normal question?</b></summary>

It needs two facts from two articles: we check the return within 3 business days, and then the bank takes 5 to 7 business days. If we send only one chunk, half of the answer is missing. That is one reason to send the top 3, and to put such questions in the test set.
</details>

<details>
<summary><b>8. Interview: one database holds the documents of many customers. How do you stop the bot from showing one customer's text to another?</b></summary>

I store the customer id with each chunk, and filter on it in the search query. The id comes from the login, never from the user's message. I don't leave this to the prompt: if the wrong text never reaches the LLM, it can't be in the answer. I also add a test that asks as customer A for something only customer B has.
</details>
