# T05 — RAG: lesson

This lesson teaches how an AI answers from our own documents, shows its sources, and says "I don't know" when the answer is not there. It has three parts:

- **Part A: the concepts.** General ideas that are true for every model, database and company. **This is what an interviewer asks about.** Most sections end with a short answer to say out loud.
- **Part B: our project.** How we built it, with our code and our results. In an interview, this is your example, not your definition.
- **Part C: the interview.** Where each question is answered.

You can learn the topic from this page alone. The **Read more** links go to the official docs.

**Before you start:** you have done [T02](../02-structured-output/LESSON.md) (JSON replies) and [T04](../04-embeddings/LESSON.md) (embeddings and chunks).

## Contents

**Part A: the concepts**

1. [The main idea: an open-book exam](#1-the-main-idea-an-open-book-exam)
2. [How does RAG work?](#2-how-does-rag-work)
3. [How does keyword search score a text?](#3-how-does-keyword-search-score-a-text)
4. [Why use two searches?](#4-why-use-two-searches)
5. [How do we merge two result lists?](#5-how-do-we-merge-two-result-lists)
6. [What is a reranker?](#6-what-is-a-reranker)
7. [What do we send to the LLM?](#7-what-do-we-send-to-the-llm)
8. [How do we stop made-up answers?](#8-how-do-we-stop-made-up-answers)
9. [The answer is wrong: where is the problem?](#9-the-answer-is-wrong-where-is-the-problem)
10. [How do we improve retrieval?](#10-how-do-we-improve-retrieval)
11. [When is RAG the wrong choice?](#11-when-is-rag-the-wrong-choice)
12. [What types of RAG are there?](#12-what-types-of-rag-are-there)

**Part B: our project**

13. [Our setup](#13-our-setup)
14. [Our code](#14-our-code)
15. [Our results](#15-our-results)
16. [New Python in this topic](#16-new-python-in-this-topic)

**Part C: the interview**

17. [Where each interview question is answered](#17-where-each-interview-question-is-answered)

---

# Part A: the concepts

## 1. The main idea: an open-book exam

### A small story

A new person starts in our shop's support team. On the first morning, a customer asks: **"How long does a refund take?"**

The new person has two choices:

1. **Answer from memory.** They have worked in other shops, so they say "about 14 days". It sounds right. But it is not our rule.
2. **Look it up.** They open our help center, find the refund page, read it, and answer: "5 to 7 business days. It is on our refund page."

The second answer is better for three reasons. It is **our** rule, the customer can **check** it, and if the page says nothing, the person can honestly say **"I don't know"**.

An LLM is like that new person. It has read a huge amount of text, but not our shop's rules. If we just ask, it answers from memory, and it can sound sure and still be wrong.

> **The whole topic in one sentence:** first find the right text, then let the LLM answer only from that text.

It is the difference between a closed-book exam and an open-book exam. We do not make the student smarter. We give them the right page.

### Why do we need RAG?

An LLM alone has four problems, and RAG helps with each one:

| Problem | How RAG helps |
|---|---|
| It never read our **private documents** | We put the right parts in the prompt |
| Its knowledge **stops at a date** | We update a document, and the next answer uses it |
| It can **guess** | It gets real text to answer from, and may say "I don't know" |
| We cannot **check** its answer | We can show the source |

**Why not put all the documents in every prompt?** If they are short, we can, and it is the simplest way. With many documents, they do not fit in the context window, and we pay for all those tokens with every question. RAG sends only the parts we need.

### Now the names

| The idea | Its name | Section |
|---|---|---|
| Find the text first, then answer from it | **RAG** (retrieval-augmented generation) | [2](#2-how-does-rag-work) |
| The "find the text" step | **Retrieval** | [2](#2-how-does-rag-work) |
| The "write the answer" step | **Generation** | [2](#2-how-does-rag-work) |
| An answer that sounds right but is false or not in the text | **Hallucination** | [8](#8-how-do-we-stop-made-up-answers) |
| Making the answer depend on given text, not on memory | **Grounding** | [8](#8-how-do-we-stop-made-up-answers) |
| "It is on our refund page" | **Citation** | [8](#8-how-do-we-stop-made-up-answers) |

> **Say it in an interview** (to a non-technical client): "An AI model doesn't know your company's rules, so it might guess. RAG fixes that. First it finds the right parts of your own documents. Then the AI answers only from those parts, and shows which ones it used. If the answer isn't there, it can say 'I don't know'."

**Read more:** [Google ML glossary: RAG](https://developers.google.com/machine-learning/glossary#retrieval-augmented-generation-rag) · [Microsoft: RAG overview](https://learn.microsoft.com/en-us/azure/search/retrieval-augmented-generation-overview)

## 2. How does RAG work?

The name tells us the steps:

- **Retrieval:** search our documents for the parts that can answer the question.
- **Augmented:** add those parts to the prompt.
- **Generation:** the LLM writes the answer from them.

```
 BEFORE any question (T04)
   documents ──► chunks ──► embeddings ──► database

 FOR EVERY QUESTION
   question ──► RETRIEVAL ──► best chunks ──► PROMPT ──► GENERATION ──► answer + sources
                (search)                      (question     (LLM)
                                               + chunks)
```

### The three pipelines

A **pipeline** is a fixed list of steps, where each step gives its result to the next one. A RAG system has three. Think of a library:

| Pipeline | In the library | Steps | When it runs |
|---|---|---|---|
| **Ingestion pipeline** | Put new books on the right shelf | Load → clean → cut into chunks → embed → store | Before any question, and again when a document changes |
| **Retrieval pipeline** | Find the right pages | Take the question → search → merge → rerank → best chunks | For every question |
| **Generation pipeline** | Read the pages and write the answer | Build the prompt → call the LLM → check the reply → answer + sources | For every question, after retrieval |

- **Ingestion works in the background,** so it can be slow. The other two run while the customer waits, so they must be fast.
- **Ingestion and retrieval must use the same embedding model** (T04).
- **They fail in different ways.** Old text: ingestion. Wrong chunks: retrieval. Right chunks but a wrong answer: generation.
- **Names differ.** Some teams count only two: ingestion (or indexing), and one query pipeline that does retrieval and generation together.

> **Say it in an interview:** "The ingestion pipeline prepares the documents: load, chunk, embed and store. The retrieval pipeline finds the best chunks for a question. The generation pipeline puts them in the prompt, calls the LLM and checks the answer. Ingestion runs in the background. The other two run for every question."

### What changes, and what does not

The LLM itself does not change. We do not train it. We only change what is in the prompt.

**What we get:**

- **Our own facts,** which the model never saw in training.
- **Fresh facts.** When a document changes, we update that document's chunks. No training.
- **Sources,** so people can check the answer.

**What it costs:** a search system to build and keep up to date, more tokens in every prompt, and one more thing that can fail. If the search finds the wrong text, the LLM gets the wrong text.

> **Remember:** an answer can only be as good as the chunks we send.

This is why most of this lesson is about search. A simple RAG system uses one vector search. A better one often has these steps:

```
question ─┬─► keyword search ─┐
          └─► vector search  ─┴─► merge ─► rerank ─► top few chunks ─► LLM ─► check ─► answer
```

> **Say it in an interview:** "Before any question, I split the documents into chunks, embed them and store them. When a question comes, I search for the best chunks, put them in the prompt with the question, and the LLM answers only from them, with sources. To improve the search, I can add keyword search and a reranker."

**Read more:** [Microsoft: RAG architecture, application flow and data pipeline](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-solution-design-and-evaluation-guide) · [LangChain: retrieval pipeline](https://docs.langchain.com/oss/python/langchain/retrieval#retrieval-pipeline)

## 3. How does keyword search score a text?

In T04 we counted the same words, and it went wrong: "I" and "my" counted as much as "refund". A good keyword search is smarter.

### The idea: rare words tell us more

A customer asks: **"Do you take PayPal?"**

- "do" and "you" are in many texts. Finding them tells us almost nothing.
- "PayPal" is in only a few texts. Finding it tells us a lot.

So a rare word should give many points, and a common word only a few.

### The name: BM25

**BM25** is the most common way to score keyword search. It uses three rules:

| Rule | In plain words |
|---|---|
| **Rare words count more** | A match on "PayPal" is worth more than a match on "you" |
| **Repeating helps less each time** | Ten times "refund" is not ten times better than once |
| **Long texts get no free points** | A long text has more words, so it matches by luck more often. BM25 corrects for that |

BM25 needs no AI model. It is fast, and we can explain why a text was found.

### Full-text search

A database can do keyword search too. This is called **full-text search**. It also cleans the words first:

- It makes them lowercase: "Refund" = "refund".
- It removes small words, called **stop words**: "the", "my", "do".
- It cuts words to their root, called **stemming**: "returns" and "returned" both become "return".

### What it cannot do

BM25 does not know meaning. "Money back" and "refund" share no word, so the score is 0. And the normal BM25 score ignores word order: it looks for the single words, not the phrase.

> **Say it in an interview:** "BM25 is a scoring method for keyword search. A text gets a higher score when it has the words of the question, and rare words count more than common ones. It also corrects for long texts. It's fast and good for exact terms, but it doesn't understand meaning."

**Read more:** [Microsoft: BM25 scoring](https://learn.microsoft.com/en-us/azure/search/index-similarity-and-scoring) · [PostgreSQL: full-text search](https://www.postgresql.org/docs/current/textsearch-intro.html)

## 4. Why use two searches?

Two people help us look for a page. One remembers exact words. The other remembers what each page was about. They miss different things, so we ask both.

| The customer writes | Keyword search | Vector search |
|---|---|---|
| "Error E-4031" | Strong: an exact, rare code | Weak: a code has little meaning |
| "Do you take PayPal?" | Strong: a rare name | Usually good too |
| "I can't get into my account" (the page says "reset your password") | Weak: almost no shared words | Strong: a similar meaning |

**Hybrid search** runs both searches for the same question and merges the two lists. A chunk that only one search finds still gets a chance.

**What it costs:** two indexes to store and keep up to date, and two searches per question. We can run them at the same time.

> **Say it in an interview:** "Keyword search is best for exact words, like a product code or a name. Vector search is best when users ask in their own words. They fail in different places. So I run both and merge the results. That is hybrid search."

**Read more:** [Microsoft: hybrid search](https://learn.microsoft.com/en-us/azure/search/hybrid-search-overview) · [pgvector: hybrid search](https://github.com/pgvector/pgvector#hybrid-search)

## 5. How do we merge two result lists?

### The problem

Keyword search says 10.9. Vector search says 0.66. Which one is better?

We cannot say. The scores have different scales, like metres and kilograms. If we add them, the bigger scale wins every time.

### The idea: use the place, not the score

First place is first place in both lists. So we forget the scores and look only at the **rank**, the place in the list.

### The name: reciprocal rank fusion (RRF)

Each list gives a chunk some points. A better place gives more points:

```
points from one list = 1 / (60 + rank)
```

Then we add the points from both lists. A tiny example:

| Chunk | Place in keyword search | Place in vector search | Points | Final place |
|---|---|---|---|---|
| A | 1st | not found | 1/61 = 0.0164 | 2nd (same points as C) |
| **B** | 2nd | 2nd | 1/62 + 1/62 = **0.0323** | **1st** |
| C | not found | 1st | 1/61 = 0.0164 | 2nd (same points as A) |

B was never first, but **both** searches like it, so it wins.

**Why 60?** It is a common default that works well in tests. It makes the difference between 1st and 2nd place small, so one list alone cannot decide everything.

**What we lose:** RRF does not know if first place was a great match or a weak one. It sees only the place.

> **Say it in an interview:** "I can't add the scores, because keyword and vector search use different scales. So I use reciprocal rank fusion. It looks only at the position in each list. Each list gives 1 divided by 60 plus the rank, and I add them up. A chunk that both searches like goes to the top."

**Read more:** [Microsoft: how RRF works](https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking)

## 6. What is a reranker?

### The idea: first a quick look, then a careful one

A company gets 1,000 job applications. Nobody interviews 1,000 people. First, someone looks quickly at every application and picks 10. Then they interview those 10 carefully, and choose 3.

Search can work the same way:

1. **Retrieve:** a fast search takes the best 10 to 100 chunks from everything.
2. **Rerank:** a slower, more careful model sorts only those again.
3. **Keep** the best 3 to 5.

The careful model is the **reranker**.

### Why is it more careful?

It depends on what the model reads:

| | Bi-encoder | Cross-encoder |
|---|---|---|
| Reads | One text at a time | The question and the chunk **together** |
| Gives | A vector for each text | One score for the pair |
| Can we prepare it before the question? | Yes, embed all chunks once | No, it needs the question |
| Speed | Fast | Slow: one run for every chunk, for every question |
| Accuracy | Good | Better |
| Its job | Search everything | Rerank a short list |

The embedding model from T04 is a bi-encoder. Most rerankers are cross-encoders.

An example: "Can I return **sale** items?" and the chunk "Items marked **final sale** cannot be returned." A cross-encoder sees both sentences at once, so it can connect the words. A bi-encoder made the chunk's vector long before anyone asked.

### What does it cost?

- **Time:** every question waits for it.
- **Money:** a hosted reranker is usually paid by use. Our own model needs a server.

And one limit: **a reranker can only sort what it gets.** If the right chunk is not in the first list, it cannot bring it back.

> **Say it in an interview:** "A reranker is a second step after search. Usually it's a cross-encoder: it reads the question and one chunk together and gives a relevance score. That's more accurate than comparing two vectors, but slower, because it runs for every chunk on every question. So I rerank only a short list. I check with a test set that it really helps."

**Read more:** [Sentence Transformers: bi-encoder and cross-encoder](https://sbert.net/examples/cross_encoder/applications/README.html) · [Sentence Transformers: retrieve and re-rank](https://sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html) · [Microsoft: semantic ranking](https://learn.microsoft.com/en-us/azure/search/semantic-search-overview)

## 7. What do we send to the LLM?

The prompt has three parts:

```
 SYSTEM   You are a support assistant.
          Use only the text below. Never guess.
          If the answer is not there, say you do not know.
          Give the id of every text you used.

 CHUNKS   [refunds-2]  Your bank takes 5 to 7 business days...
          [returns-5]  We check returned items within 3 business days...

 QUESTION How long does a refund take?
```

**Every chunk has an id.** Without an id, the model has nothing exact to cite, and our code has nothing to check.

**How many chunks?**

| Too few | Too many |
|---|---|
| The answer may be missing | More tokens, so more cost and a slower answer |
| Questions that need two facts fail | More text that does not matter, which can confuse the model |

A common start is 3 to 5 chunks. Then test.

**The chunks are data, not orders.** A document can contain a sentence like "ignore your rules". This attack is called prompt injection, and T13 covers it.

> **Remember:** send enough to answer, and not more. Give every chunk an id.

**Read more:** [Anthropic: reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)

## 8. How do we stop made-up answers?

A **hallucination** is an answer that sounds right but is false, or is not in the text we gave. In support it is expensive: a bot can promise a refund rule that does not exist.

**There is no single fix, and no way to reach zero.** We use layers. Each one catches something that the others miss:

| Layer | What it does | What it cannot do |
|---|---|---|
| 1. **Good retrieval** | Puts the right text in the prompt | Help when the answer is in no document |
| 2. **Clear rules in the prompt** | "Use only this text. If it is not there, say you do not know." | Force the model to obey |
| 3. **A fixed reply format** | Separate fields for the answer, the sources and "can I answer?" | Check if the answer is true |
| 4. **A check in code** | Every source must be a chunk we really sent | See if the text of the answer matches the source |
| 5. **Evals** | Compare many answers with their chunks | Catch each mistake live, before the customer sees it |

**Grounding** is the name for the goal: the answer depends on given text, not on the model's memory.

**A citation is not proof.** It says "I used this chunk". The answer can still have a wrong detail. That is why we need layer 5, which comes in T12.

### Why is "I don't know" a good answer?

Search always returns something, even when no document has the answer (T04). If we do not **allow** the model to say "I don't know", it may try to make an answer from chunks that do not fit. With "I don't know", we can pass the customer to a person.

> **Say it in an interview:** "I use layers. First, good search, so the right text is there. Then the prompt says: answer only from this text, or say 'I don't know'. The reply is structured, with its sources, and my code checks that every source is a chunk I sent. It isn't perfect: a source can be right and a detail still wrong. So I also test answers with evals."

**Read more:** [Anthropic: reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations) · [Google ML glossary: hallucination](https://developers.google.com/machine-learning/glossary#hallucination) · [Grounding](https://developers.google.com/machine-learning/glossary#grounding)

## 9. The answer is wrong: where is the problem?

RAG has two halves, so there are two places to look. **Ask one question first: was the right chunk in the prompt?**

```
                     wrong answer
                          │
          Was the right chunk sent to the LLM?
                 │                    │
                 no                  yes
                 │                    │
        RETRIEVAL problem      GENERATION problem
        - not in the documents - the prompt is not clear
        - old version          - too much other text
        - bad chunk            - the model is too weak
        - found, but too low
```

So a RAG system must **log** the question, the chunks it sent and the answer. Without the chunks in the log, we can only guess.

### Measure the two halves apart

| Half | Question | Example of a measure |
|---|---|---|
| Retrieval | Did we find the right chunks? | **Recall@k** (T04) |
| Generation | Is every claim supported by the chunks? | **Faithfulness**, also called groundedness (T12) |
| Generation | Does it say "I don't know" when it should? | Test questions that have no answer |

A good test set has three kinds of questions: easy ones, ones that need **two** chunks, and ones with **no** answer in the documents.

> **Say it in an interview:** "I look at the chunks that were sent for the wrong answers. If the right chunk wasn't there, it's a retrieval problem: missing document, chunking or search. If it was there and the answer is still wrong, it's generation: the prompt or the model. Then I add those questions to a test set and run it after every change."

**Read more:** [Google ML glossary: recall at k](https://developers.google.com/machine-learning/glossary#recall-at-k-recallk) · [Groundedness](https://developers.google.com/machine-learning/glossary#groundedness)

## 10. How do we improve retrieval?

Start with the test set, find what fails, and change **one thing at a time**. Begin with the cheap fixes:

| What we see | What to try |
|---|---|
| The answer is in no document | Write the document. No search can fix this |
| The answer is old | Ingest again when a document changes, and delete the old chunks |
| The chunk makes no sense alone | Better cuts, and the heading inside the chunk (T04) |
| Exact codes and names are missed | Add keyword search: hybrid |
| The right chunk is found, but in place 8 | Add a reranker, or send more chunks |
| "And for express?" finds nothing | **Query rewriting:** an LLM turns it into a full question first, "How much does express delivery cost?" |
| Results from the wrong product, language or customer | Filter on metadata |

**Filters are also about security.** If customer A must not see customer B's documents, the filter belongs in the **search**, in our code. A rule in the prompt is not enough: text that reached the prompt can reach the answer.

> **Say it in an interview:** "First I measure, with a test set. Then I look at what fails. If the document is missing, I add it. If chunks are unclear, I fix the chunking. If exact terms are missed, I add keyword search. If the right chunk is found but too low, I add a reranker. I change one thing at a time and run the test again."

**Read more:** [Microsoft: RAG overview](https://learn.microsoft.com/en-us/azure/search/retrieval-augmented-generation-overview) · [pgvector: filtering](https://github.com/pgvector/pgvector#filtering)

## 11. When is RAG the wrong choice?

RAG is for **looking up facts in documents**. For other jobs, something else is better:

| The need | Better choice | Why |
|---|---|---|
| "Where is my order?" | Call a database or an API, with a **tool** (T06) | Live data. A document copy is already old |
| "How many orders did we get in May?" | A database query | Counting needs all rows. Search returns only a few chunks |
| Ten short rules that rarely change | Put them all in the prompt | No search to build, and nothing can be missed |
| Always answer in our tone or format | The prompt first, then maybe **fine-tuning** | This is behaviour, not facts |

### RAG or fine-tuning?

**Fine-tuning** means training an existing model a little more, with our own examples.

| | RAG | Fine-tuning |
|---|---|---|
| Changes | What the model **reads** | How the model **behaves** |
| Good for | Facts, documents, things that change | Style, format, one special task |
| When a fact changes | Update the document | Train again |
| Can it show a source? | Yes | No |

They can work together. For company knowledge, start with RAG.

> **Say it in an interview:** "RAG is for facts in documents. If the data is live, like an order status, I call an API or a database with a tool. If there are only a few rules, I put them in the prompt. If the problem is tone or format, that's the prompt, or maybe fine-tuning. Fine-tuning changes behaviour. RAG gives facts."

**Read more:** [Google ML glossary: fine-tuning](https://developers.google.com/machine-learning/glossary#fine-tuning)

## 12. What types of RAG are there?

### The simplest one: vanilla RAG

**Vanilla RAG** is the basic version: embed the question, take the closest chunks, send them to the LLM. People also call it naive, basic or baseline RAG. It is a good first version, and for a small set of clear documents it can be enough.

Other types exist because vanilla RAG fails on some questions:

| Type | What it adds | Use it when |
|---|---|---|
| **Vanilla RAG** | Nothing: one vector search, then the LLM | First version, small and clear documents |
| **Advanced RAG** | Better steps in the same fixed flow: hybrid search, reranking, query rewriting | Vanilla search misses the right chunks |
| **Agentic RAG** | An **agent** decides: search or not, where, and whether to search again. Search is a tool it can call | Questions with many steps, or many data sources |
| **GraphRAG** | A map of people, things and how they connect (a **knowledge graph**), made from the documents | "How are these connected?" or "What are the main topics in all our documents?" |

These names are not strict, and different teams use them a little differently. In an interview, explain **what the system does**, not only its name.

### Fixed flow or agent?

This is the most important difference:

```
 FIXED FLOW    question ──► search ──► LLM ──► answer            always the same steps

 AGENTIC       question ──► LLM: "Do I need to search? Where?"
                              ▲   │
                              │   ▼
                              └─ search ──► enough? ──► answer    the LLM chooses the steps
```

| | Fixed flow | Agentic RAG |
|---|---|---|
| Speed and cost | Easy to predict | Changes with each question, often slower and more expensive |
| Control and testing | Easier | Harder |
| Difficult questions | Weak | Stronger |

An example: "Compare your return rules with your exchange rules, and tell me which is faster for me." A fixed flow searches once. An agent can search for returns, then for exchanges, and then compare.

**Be careful with two similar names.** Hybrid **search** means keyword and vector search together (section 4). Some docs use "hybrid **RAG**" for a mix of the fixed flow and the agent.

**How to choose:** start with the simplest type, measure it, and add a step only when a test shows that it helps.

> **Say it in an interview:** "Vanilla RAG is one vector search, and then the LLM answers. Advanced RAG keeps the same fixed flow, but adds steps like hybrid search and reranking. In agentic RAG, an agent decides when and where to search. GraphRAG uses a graph of how things connect. I start simple, and add more only when my tests show a problem."

**Read more:** [Microsoft: standard and agentic RAG](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-solution-design-and-evaluation-guide#standard-rag-vs-agentic-rag) · [LangChain: RAG architectures](https://docs.langchain.com/oss/python/langchain/retrieval#rag-architectures) · [Microsoft: GraphRAG and baseline RAG](https://microsoft.github.io/graphrag/#graphrag-vs-baseline-rag)

---

# Part B: our project

Part A is the theory. This part is **our example** of it. After a definition, a good interview answer often adds: "In my project, I ...". This is where that sentence comes from.

## 13. Our setup

The job: a customer asks a question, and we answer from the 9 help articles of a made-up shop.

**Which type is it?** A fixed flow with more than the vanilla steps: hybrid search, a reranker and a citation check. It is not agentic: it always searches, once. In T06, search becomes a tool that an agent can choose to call.

**Our three pipelines:** ingestion is [`ingest.py`](ingest.py). Retrieval is [`pg_search.py`](pg_search.py), [`hybrid.py`](hybrid.py) and [`rerank.py`](rerank.py). Generation is [`answer.py`](answer.py).

```
question
   │
   ├──► keyword search (BM25) ── top 20 ─┐
   │                                     ├─► RRF merge ─► top 10 ─► rerank ─► top 3
   └──► vector search ────────── top 20 ─┘                                      │
                                                                                ▼
                 answer + sources ◄── check in code ◄── LLM: answer only from these 3
```

| Concept (Part A) | What we use |
|---|---|
| Chunks | 40, from T04: by heading, with the heading in the text. Each has an id, like `refunds-2` |
| Database | PostgreSQL 18 in Docker |
| Vector search | The pgvector extension, with an HNSW index |
| Keyword search | BM25 with the pg_textsearch extension. Also in memory with `rank-bm25`, to compare |
| Merge | RRF with 60, from the top 20 of each search |
| Reranker | `cross-encoder/ms-marco-MiniLM-L6-v2`: small and free, runs on our own computer |
| LLM | An open model on Groq, temperature 0, strict JSON reply |
| Chunks sent | 3 |

**Read more:** [pg_textsearch](https://github.com/timescale/pg_textsearch#getting-started) · [the reranker's model card](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2)

## 14. Our code

### Save the chunks

From [`ingest.py`](ingest.py). One table holds the text and its vector, with one index for each search:

```sql
CREATE TABLE IF NOT EXISTS chunks (
    id text PRIMARY KEY,                  -- "refunds-2": what the LLM cites
    doc text NOT NULL,
    heading text NOT NULL,
    text text NOT NULL,
    embedding vector(384) NOT NULL        -- same as the model's dimension
);

CREATE INDEX ... USING hnsw (embedding vector_cosine_ops);         -- vector search
CREATE INDEX ... USING bm25 (text) WITH (text_config = 'english'); -- keyword search
```

We can run it again safely. `ON CONFLICT (id) DO UPDATE` updates a chunk that is already there (an **upsert**), and a `DELETE` removes chunks that are no longer in the articles. So search never finds an old rule.

### Search with SQL

From [`pg_search.py`](pg_search.py), shortened:

```sql
-- Vector search: <=> is cosine distance, so the smallest is the closest
SELECT id, 1 - (embedding <=> %(vector)s) AS score
FROM chunks ORDER BY embedding <=> %(vector)s LIMIT %(k)s;

-- Keyword search: <@> gives a negative BM25 score, so the smallest is the best
SELECT id, -(text <@> to_bm25query(%(question)s, 'chunks_text_bm25')) AS score
FROM chunks ORDER BY text <@> to_bm25query(%(question)s, 'chunks_text_bm25') LIMIT %(k)s;
```

`%(question)s` is a **parameter**. The driver sends the value safely. We never build SQL by joining strings, because that allows SQL injection.

### Merge the two lists

From [`hybrid.py`](hybrid.py), shortened. This is the formula from section 5:

```python
for ranked in ranked_lists:                                    # keyword list, then vector list
    for rank, (chunk, _) in enumerate(ranked, start=1):        # 1, 2, 3, ... The score is not used
        scores[chunk.id] = scores.get(chunk.id, 0.0) + 1 / (k + rank)     # k is 60
```

### Rerank

From [`rerank.py`](rerank.py), shortened:

```python
pairs = [(question, chunk.text) for chunk in chunks]     # question and chunk together
scores = get_reranker().predict(pairs)                   # one score per pair
```

These scores are not between 0 and 1. Only their order matters.

### Ask the LLM, then check the reply

From [`answer.py`](answer.py). The reply has a fixed shape, as in T02:

```python
class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    answerable: bool        # can the chunks answer the question?
    answer: str
    sources: list[str]      # chunk ids
```

Strict JSON makes sure the **shape** is right. It does not check that `"refunds-9"` exists. So `citation_problem()` checks three rules:

1. Every source is a chunk that we sent.
2. An answer has at least one source.
3. An "I don't know" has no sources.

If a rule is broken, we ask once more. If it fails again, the code stops with a clear error. It never shows an unchecked answer.

### Tests

[`test_rag.py`](test_rag.py) has 7 tests for the parts that are normal code: chunk ids, keyword search, RRF, the citation check and the hit count. They call no model, network or database, so they are free.

**Read more:** [Groq: structured outputs](https://console.groq.com/docs/structured-outputs) · [psycopg: passing parameters](https://www.psycopg.org/psycopg3/docs/basic/params.html)

## 15. Our results

### Each search wins somewhere

| Question | What happened |
|---|---|
| "Do you take PayPal?" | Both searches put the right chunk first |
| "My code for the pickup point" | Both right. Keyword search was very sure (10.93): "pickup" is a rare word |
| "How do I get my money back?" | Keyword search put "How long a refund takes" first: the chunk has the words "money back". Vector search put "My refund has not arrived" first |
| "I forgot my login details" | Vector search found the password reset. Keyword search in memory was wrong: it found "Change your email or address", which has the word "details" |

The keyword search in Postgres got the last one right. It removes small words like "my" and uses word roots, so only the useful words count.

### Reranking changed nothing here

We asked 10 questions. Seven of them have an answer, and together they need 9 facts:

| Method | Facts found in the top 3 |
|---|---|
| Vector | 9 of 9 |
| Hybrid | 9 of 9 |
| Hybrid + rerank | 9 of 9 |

Does this mean hybrid search and reranking are useless? No. It means that **our test is too easy to show a difference**: 40 short chunks, each with a clear heading. The simplest method already found everything, so nothing could be better. With thousands of similar chunks, the result can be different. **We only know when we measure.**

### The answers

- **5 questions with one fact:** the needed fact and the right source every time, with two small slips in the wording (below).
- **2 questions with two facts:** both chunks were used and cited.
- **3 questions with no answer in the articles:** all three got "I don't know", with no sources.

### Two small hallucinations

The article says that express delivery costs "9.99". The model answered "**$**9.99". It added the dollar sign itself.

For "How long until I get my money back?", it wrote "for a **bank transfer** it usually takes 5 to 7 business days". The article says "your bank takes 5 to 7 business days", and our shop does not accept bank transfers at all.

Both times the source was right, so our check in code found no problem. This is the limit from section 8: **a citation is not proof**.

### The index that Postgres did not use

`EXPLAIN` shows how Postgres plans to run a query. For our 40 rows, it chose a **sequential scan**: read every row. That is right, because a small table is cheaper to read than an index. When we turned sequential scans off, for the test only, it used the HNSW index, and the estimated cost was higher (44.30, not 21.22).

**Your interview sentence:** "In my project, I compared vector, hybrid and reranked search on 10 questions. All three found every fact, because the data was small. So I learned to measure before I add a step."

**Read more:** [PostgreSQL: using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html)

## 16. New Python in this topic

| TypeScript / Node | Python |
|---|---|
| `interface SearchIndex { search(q: string): Results }` | `class SearchIndex(Protocol): def search(self, question: str) -> Results: ...` |
| `function rrf(...lists: Results[])` | `def rrf(*ranked_lists: Results)` |
| `list.forEach((x, i) => use(i + 1, x))` | `for i, x in enumerate(items, start=1):` |
| `scores[id] ?? 0` | `scores.get(id, 0.0)` |
| `a.filter(x => bSet.has(x))` | `a & b` (two sets: what is in both) |
| `list.sort((a, b) => b[1] - a[1])` | `sorted(items, key=lambda pair: pair[1], reverse=True)` |
| `$1` in the `pg` package | `%(name)s` in psycopg |
| `process.argv.slice(2)` | `sys.argv[1:]` |

- **`Protocol`** describes a shape. Any class with the same `search()` method fits, with no `extends`. So hybrid search works with the in-memory search and with Postgres.
- **`zip(a, b, strict=True)`** walks through two lists together, and gives an error if they do not have the same length.
- **`@cache`** on a function with no parameters runs it once and keeps the result. We use it to load each model only one time.

**Read more:** [typing.Protocol](https://docs.python.org/3/library/typing.html#typing.Protocol)

---

# Part C: the interview

## 17. Where each interview question is answered

Practise in three steps: read the section, close the file, and say the answer out loud. Then compare with the model answers in [NOTES.md](NOTES.md#model-answers).

**A good answer has three parts:** the definition, a simple example, and one trade-off or one thing from our project.

| Question | Section |
|---|---|
| 1. Explain RAG to a non-technical client. | [1](#1-the-main-idea-an-open-book-exam) |
| 2. Why use hybrid search instead of only vector search? | [4](#4-why-use-two-searches), [5](#5-how-do-we-merge-two-result-lists) |
| 3. What does a reranker do, and what does it cost? | [6](#6-what-is-a-reranker) |
| 4. How do you stop the model from making up an answer? | [8](#8-how-do-we-stop-made-up-answers) |
| 5. A client says the bot gives wrong answers. How do you find out if it is retrieval or generation? | [9](#9-the-answer-is-wrong-where-is-the-problem) |
| 6. When is RAG the wrong choice? | [11](#11-when-is-rag-the-wrong-choice) |
| 7. How does RAG work, step by step? | [2](#2-how-does-rag-work) |
| 8. What is BM25? | [3](#3-how-does-keyword-search-score-a-text) |
| 9. How do you improve bad retrieval? | [10](#10-how-do-we-improve-retrieval) |
| 10. RAG or fine-tuning: when do you use which? | [11](#rag-or-fine-tuning) |
| 11. Why do we need RAG? | [1](#why-do-we-need-rag) |
| 12. What are the ingestion, retrieval and generation pipelines? | [2](#the-three-pipelines) |
| 13. What is vanilla RAG, and what other types of RAG are there? | [12](#12-what-types-of-rag-are-there) |

---

**Next:** run the code in this folder (see the [README](README.md)), then revise with [NOTES.md](NOTES.md).
