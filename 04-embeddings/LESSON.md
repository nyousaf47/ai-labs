# T04 — Embeddings and chunking: lesson

This lesson teaches how a computer finds the right piece of text by its meaning. It has two parts:

- **Part A: the concepts.** General ideas that are true for every model, database and company. **This is what an interviewer asks about.** Each section ends with a short answer to say out loud.
- **Part B: our project.** How we built it, with our model, our code and our results. Read it after Part A. In an interview, this is your example, not your definition.

You can learn the topic from this page alone. The **Read more** links go to the official docs.

**Before you start:** you have done [T00](../00-python-basics/LESSON.md) and [T01](../01-llm-basics/LESSON.md). You need no maths beyond multiply and add.

## Contents

**Part A: the concepts**

1. [The main idea: search by meaning](#1-the-main-idea-search-by-meaning)
2. [What is a vector?](#2-what-is-a-vector)
3. [What is an embedding?](#3-what-is-an-embedding)
4. [How do we compare two vectors?](#4-how-do-we-compare-two-vectors)
5. [What is a chunk?](#5-what-is-a-chunk)
6. [How do we cut a text into chunks?](#6-how-do-we-cut-a-text-into-chunks)
7. [How does semantic search work?](#7-how-does-semantic-search-work)
8. [Keyword, semantic and hybrid search](#8-keyword-semantic-and-hybrid-search)
9. [What is a vector database?](#9-what-is-a-vector-database)
10. [How is search fast with millions of vectors?](#10-how-is-search-fast-with-millions-of-vectors)
11. [Choosing and changing the embedding model](#11-choosing-and-changing-the-embedding-model)
12. [How do we know that search is good?](#12-how-do-we-know-that-search-is-good)

**Part B: our project**

13. [Our setup](#13-our-setup)
14. [Our code](#14-our-code)
15. [Our results](#15-our-results)
16. [New Python in this topic](#16-new-python-in-this-topic)

**Part C: the interview**

17. [Where each interview question is answered](#17-where-each-interview-question-is-answered)

---

# Part A: the concepts

## 1. The main idea: search by meaning

### A small story

We run an online shop. Our help center has three questions with answers:

1. How do I get a refund?
2. When will my order arrive?
3. How do I reset my password?

A customer writes: **"I want my money back."**

Which one should we show? You know at once: number 1. "Money back" and "refund" mean the same thing.

Now let a computer try. The simple way is to count the words that are the same:

| Help question | Same words as the customer | Count |
|---|---|---|
| How do I get a refund? | I | 1 |
| When will my order arrive? | my | 1 |
| How do I reset my password? | I, my | **2** ← the computer picks this |

The customer wants their money, and we show them how to reset a password. The computer compared the **words**. We compared the **meaning**.

**So the problem of this topic is: how can a computer compare meaning?**

### The idea: put every sentence on a map

Computers are bad at meaning, but good at numbers and distances. So we use a trick. Imagine a map where every sentence has a place, and **sentences with a similar meaning are close together**:

```
        ● When will my order arrive?



                                    ● How do I reset my password?

   ● How do I get a refund?
     ★ "I want my money back."          ★ = the customer
```

Now the hard question, "what does this mean?", becomes an easy one: **"which place is closest?"** A computer can measure that.

Who decides the places? An AI model does. It has read a huge number of sentences, so it knows that "refund" and "money back" belong together.

We tried this with a real model. It gives a score for how close two sentences are, and higher means closer:

| Help question | Score with "I want my money back." |
|---|---|
| How do I get a refund? | **0.56** ← the computer picks this |
| How do I reset my password? | 0.27 |
| When will my order arrive? | 0.10 |

This time the computer is right.

> **The whole topic in one sentence:** turn every text into a place on a map of meaning, then find the place closest to the question.

### The same idea with real articles

Our shop has 9 long help articles, not three short questions. One article talks about many things, so it has no single good place on the map. So first we cut the articles into small pieces. The full plan has four steps:

```
 BEFORE any customer comes
   1. Cut the articles into small pieces
   2. Give every piece a place on the map

 WHEN a customer asks
   3. Give the question a place on the same map
   4. Take the pieces that are closest to it
```

Everything else in this lesson explains one of these steps.

### Now the names

You know the ideas already. These are the words people use for them:

| The idea | Its name | Section |
|---|---|---|
| An ordered list of numbers, which can mark a place on a map | **Vector** | [2](#2-what-is-a-vector) |
| The vector a model gives a text, based on its meaning | **Embedding** | [3](#3-what-is-an-embedding) |
| A small piece of a longer text | **Chunk** | [5](#5-what-is-a-chunk) |
| Search by closest meaning | **Semantic search** | [7](#7-how-does-semantic-search-work) |
| Search by the same words | **Keyword search** | [8](#8-keyword-semantic-and-hybrid-search) |

### Why do we need this?

An LLM has never read our shop's articles. If we ask it about our refunds, it can only guess. But if we find the right piece first and give it to the LLM, it can answer from our real text. That is called **RAG**, and we build it in T05. This topic is the first half: **finding** the right piece.

**Remember:** same words is not the same as same meaning. We compare places on a map, not words.

**Read more:** [Sentence Transformers: semantic search](https://sbert.net/examples/sentence_transformer/applications/semantic-search/README.html) · [OpenAI: embeddings](https://developers.openai.com/api/docs/guides/embeddings)

## 2. What is a vector?

A **vector** is an ordered list of numbers with a fixed length.

```
[4, 3]              a vector with 2 numbers
[20, 0.5, 7]        a vector with 3 numbers
```

- **Ordered:** the position matters. `[4, 3]` and `[3, 4]` are different vectors.
- **Fixed length:** how many numbers it has is its **dimension**. `[4, 3]` has 2 dimensions.

In code it is only an array of numbers. So why does it have a special name? Because we can also draw it, as an arrow:

```
 3 │           ● [4, 3]        4 to the right, 3 up
 2 │        ↗
 1 │    ↗
 0 └──────────────
   0  1  2  3  4
```

An arrow has a **direction** and a **length**. So we can compare two vectors: do they point the same way? That is the reason vectors are useful for search.

You already use vectors in daily life. A place on a map is a vector with 2 numbers: latitude and longitude. Two places with close numbers are close to each other.

> **Say it in an interview:** "A vector is an ordered list of numbers with a fixed length. The number of values is called its dimension. We can think of it as a point or an arrow in space, so we can measure how close two vectors are."

**Read more:** [Google ML glossary](https://developers.google.com/machine-learning/glossary)

## 3. What is an embedding?

An **embedding** is a vector that stands for the **meaning** of something, like a sentence. A trained model makes it. Things with a similar meaning get vectors that are close together.

```
"How do I get a refund?"   ──► embedding model ──► [0.12, -0.48, 0.33, ...]  ┐ close
"I want my money back."    ──► embedding model ──► [0.10, -0.45, 0.30, ...]  ┘
"What is your address?"    ──► embedding model ──► [-0.60, 0.22, 0.05, ...]    far away
```

(Made-up numbers, to show the idea.)

### Vector or embedding?

This is a common interview question. **Every embedding is a vector, but not every vector is an embedding.**

| | Vector | Embedding |
|---|---|---|
| What it is | Any list of numbers | A vector that holds meaning |
| Where it comes from | Anywhere | A trained model |
| Example | `[4, 3]`: a point on a drawing | The numbers for "I want my money back." |

In daily work, people use both words for the same thing.

### How does the model know the meaning?

It learned from examples. In training, it sees a huge number of texts that belong together, like a question and its answer. It learns to give those texts close vectors, and to give other texts vectors that are far apart.

### Good to know

- **The size is fixed by the model, not by the text.** One word or one page: the same model always gives the same number of values. Common sizes are from a few hundred to a few thousand.
- **We cannot read the numbers.** Nobody can say "the third number means refund". Only the distance between two embeddings is useful.
- **There is no way back.** A search system cannot turn an embedding back into its text, so we always store the text too.
- **Not only text.** Some models make embeddings for images or audio.

### What are embeddings used for?

Search, finding similar items, recommendations, grouping texts by topic, and finding texts that do not fit the group. Search is the one we need for RAG.

> **Say it in an interview:** "An embedding is a vector that represents the meaning of a text. A trained model creates it. Texts with a similar meaning get vectors that are close together. For example, 'refund' and 'money back' are different words, but their embeddings are close. So we can search by meaning."

**Read more:** [Google ML crash course: embeddings](https://developers.google.com/machine-learning/crash-course/embeddings) · [Google ML glossary: embedding vector](https://developers.google.com/machine-learning/glossary#embedding-vector) · [OpenAI: embeddings](https://developers.openai.com/api/docs/guides/embeddings)

## 4. How do we compare two vectors?

We need one number that says how close two vectors are. The most common one for text is **cosine similarity**. It looks at the **angle** between two arrows:

| The two arrows | Score | Meaning |
|---|---|---|
| Point the same way | 1 | Very similar |
| 90° apart | 0 | Not related |
| Point in opposite directions | -1 | Opposite (rare for text) |

There are three common ways to compare. You only need the idea of each:

| Name | What it measures | Closest is |
|---|---|---|
| **Cosine similarity** | The angle: do they point the same way? | The **biggest** number |
| **Dot product** | The angle and the length together | The **biggest** number |
| **Euclidean distance (L2)** | The straight line between the two points | The **smallest** number |

**Why cosine for text?** We care about the direction, which holds the meaning, and not about the length of the arrow. Many models return vectors that all have length 1 (**normalized** vectors). Then all three ways give the same order of results.

### A tiny example

For arrows of length 1, multiply the numbers in the same position and add:

```
a = [1.0, 0.0]     b = [0.8, 0.6]     c = [0.0, 1.0]

a and b:  1.0 × 0.8  +  0.0 × 0.6  =  0.8     close
a and c:  1.0 × 0.0  +  0.0 × 1.0  =  0.0     not related
```

### What a score does not tell us

- **It is not a percentage.** 0.6 does not mean "60% the same". It only means closer than 0.4.
- **It is different for every model.** There is no score that is "good" everywhere.
- **There is always a closest one.** Even when no text has the answer, search returns something.

> **Say it in an interview:** "Cosine similarity compares the direction of two vectors. Near 1 means a similar meaning, and near 0 means unrelated. We use it for text because the direction holds the meaning. The score only helps to rank results. It is not a probability that the result is right."

**Read more:** [OpenAI: which distance function should I use?](https://developers.openai.com/api/docs/guides/embeddings) · [Google: similarity from embeddings](https://developers.google.com/machine-learning/clustering/dnn-clustering/supervised-similarity)

## 5. What is a chunk?

A **chunk** is a small piece of a longer text that we store and search on its own. Cutting a text into chunks is called **chunking**. Each chunk gets its own embedding.

```
one long article ──► chunk 1 ──► vector 1
                 ──► chunk 2 ──► vector 2
                 ──► chunk 3 ──► vector 3
```

A chunk is still **text**. The vector helps us find it. Then we read the text.

### Why not embed the whole document?

Think of a book. If someone asks one question, we do not give them the whole book. We give them the right page.

1. **One vector cannot hold many topics.** A long document talks about many things. Its vector is a mix of all of them, so it is not close to any single question.
2. **Models have an input limit.** Every embedding model reads only so many tokens. Text over the limit is cut off, or the call fails.
3. **The LLM gets less text.** In RAG, we send the found text to an LLM. Small pieces cost fewer tokens, and have less text that does not matter.

### How big should a chunk be?

| Too big | Too small |
|---|---|
| Mixes topics, so it is hard to find | Loses its context: "It costs 9.99." What does? |
| Costs more tokens in the LLM call | The answer may be split over two chunks |
| May go over the model's limit | More chunks to store and search |

There is **no perfect size**. It depends on the documents, the questions and the model's limit. A few hundred tokens is a common start. Then test with real questions and change it.

**The goal: one chunk, one topic, and it makes sense on its own.**

> **Say it in an interview:** "A chunk is a small piece of a document with its own embedding. We chunk because one vector for a long document mixes many topics, and models have an input limit. If a chunk is too big, it mixes topics. If it is too small, it loses context. I start with a few hundred tokens and test with real questions."

**Read more:** [Microsoft: chunk documents for vector search](https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-chunk-documents)

## 6. How do we cut a text into chunks?

| Way | How it works | Good | Bad |
|---|---|---|---|
| **Fixed size** | Cut every N words or tokens | Simple, works on any text | Cuts in the middle of a sentence or topic |
| **By sentence or paragraph** | Cut only where a sentence or paragraph ends | Never breaks a sentence | Uneven sizes |
| **By structure** | Cut at headings, sections or pages | One clean topic per chunk | Needs well-structured documents |
| **Semantic** | Cut where the meaning changes, found by a model | Follows the topics | Slower and costs more |

**Real systems often combine them:** cut by heading first, then split only the sections that are too long.

### Overlap

With fixed-size cuts, a sentence can be cut in half. **Overlap** means that each chunk repeats the last part of the chunk before it:

```
chunk 1:  ... you can return shoes. Items bought in
chunk 2:                            Items bought in a sale can be returned too. ...
                                    └── overlap ──┘
```

Now chunk 2 has the full sentence. The price: more text to store, and some text is found twice. A usual overlap is 10 to 25% of the chunk size.

### Give every chunk its context

A chunk alone can be hard to understand: "It takes 5 days." What takes 5 days? A simple fix is to add the document title or the heading to the start of the chunk: "**Refunds:** It takes 5 days."

We also store **metadata** next to the chunk: which document it came from, its date, its language. We use it to filter, and to show the customer the source.

> **Say it in an interview:** "The simplest way is fixed-size chunks with some overlap, so a sentence at the border is not lost. If the documents have headings, I cut by heading first, because each chunk is then one topic, and I split only the long sections. I also add the heading to each chunk, so it makes sense on its own."

**Read more:** [Microsoft: common chunking techniques](https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-chunk-documents) · [Content overlap](https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-chunk-documents#content-overlap-considerations)

## 7. How does semantic search work?

Now we connect everything. If you remember one picture from this lesson, take this one. There are two parts:

```
 PART 1: INGESTING (before any question, once per document)

   documents ──► chunks ──► embedding model ──► vectors ──► store: vector + text + metadata


 PART 2: SEARCHING (for every question)

   question ──► the same embedding model ──► vector ──► find the closest vectors ──► top chunks
```

Step by step:

1. **Cut** the documents into chunks.
2. **Embed** each chunk.
3. **Store** the vector with the text and the metadata.
4. A question comes. **Embed** it with the **same model**.
5. **Compare** it with the stored vectors, and take the closest ones. This is called **top k**: with k = 3 we take the best 3.
6. **Use the text** of those chunks: show it, or give it to an LLM. That last step makes it RAG.

**Why top 3 or 5, and not only the first?** The right chunk is often second or third. A bigger k finds the answer more often, but gives the LLM more text that does not matter.

**Why the same model?** Every model has its own map. A place on one map means nothing on another.

**What if a document changes?** Cut and embed that document again, and remove its old chunks. If we forget, search returns old answers.

> **Say it in an interview:** "There are two parts. First, ingesting: I split documents into chunks, create an embedding for each chunk, and store the vector with the text. Then, searching: I embed the question with the same model, find the closest vectors, and take the top few chunks. In RAG, those chunks go to the LLM to write the answer."

**Read more:** [Microsoft: vector search overview](https://learn.microsoft.com/en-us/azure/search/vector-search-overview) · [Sentence Transformers: semantic search](https://sbert.net/examples/sentence_transformer/applications/semantic-search/README.html)

## 8. Keyword, semantic and hybrid search

| | Keyword search | Semantic search |
|---|---|---|
| Finds | The same **words** | The same **meaning** |
| "money back" finds "refund"? | No | Yes |
| Good for | Names, product codes, error codes, exact terms | Questions in the customer's own words |
| Weak at | Other words with the same meaning | Exact codes, like "SKU-4471" |

Neither one is better. They fail in different places. So many real systems use **hybrid search**: run both, then merge the two result lists. T05 builds it.

> **Say it in an interview:** "Keyword search matches words, and semantic search matches meaning. Keyword search is better for exact things, like product codes. Semantic search is better when users ask in their own words. In production, I would often use hybrid search, which runs both and merges the results."

**Read more:** [Microsoft: hybrid search](https://learn.microsoft.com/en-us/azure/search/hybrid-search-overview)

## 9. What is a vector database?

A normal database answers: "which rows have **exactly** this value?" A **vector database** answers: "which rows are **closest** to this vector?" It stores vectors with their text and metadata, and finds the closest ones fast.

There are two kinds:

| | A normal database with vector support | A separate vector database |
|---|---|---|
| Example | PostgreSQL with the **pgvector** extension | A product made only for vectors |
| Good | One system to run, back up and secure. Vectors sit next to the other data | Made for very large or very busy vector search |
| Bad | Shares its server with the rest of the app | One more system to run, pay for and keep in sync |

**How to choose:** if we already use PostgreSQL and do not have a huge number of vectors, start with pgvector. Move only when we measure a real problem.

**Filtering** matters as much as the vectors. "Find the closest chunks, but only in English, and only for this customer." With many customers in one database, a missing filter can show one customer's data to another.

> **Say it in an interview:** "A vector database stores embeddings and finds the closest ones to a query vector. It can be a separate product, or an extension, like pgvector for PostgreSQL. I would start with pgvector if the team already uses Postgres: it is one system, and I can combine vector search with normal SQL filters. I would look at a separate one if scale becomes a problem."

**Read more:** [pgvector](https://github.com/pgvector/pgvector) · [Microsoft: vector search overview](https://learn.microsoft.com/en-us/azure/search/vector-search-overview)

## 10. How is search fast with millions of vectors?

The stored vector closest to the question is its **nearest neighbour**. There are two ways to find it:

| | Exact search | Approximate search (ANN) |
|---|---|---|
| How | Compares the question with **every** vector | Uses an index, and checks only **some** vectors |
| Result | Always the true closest | Almost always, but it can miss one |
| Speed | Slow with millions of vectors | Fast |
| Use it for | Small data | Big data |

**ANN** means **approximate nearest neighbour**. "Approximate" is the price we pay for speed.

An example: you look for the closest coffee shop. Exact search measures the way to every coffee shop in the country. Approximate search goes to your part of the city first, and checks only the shops there. It is much faster, and it may miss one just over the border.

### HNSW: the most asked index

**HNSW** connects close vectors in a graph with layers. It is like a trip by car:

```
top layer:      A ─────────────────────────► H        motorway: few points, long jumps
middle layer:   A ─────── D ─────── F ────── H        main roads
bottom layer:   A ─ B ─ C ─ D ─ E ─ F ─ G ─ H         small streets: all points
```

Search starts on the motorway, gets near the right area, goes down a layer, and looks more closely each time.

**IVF** (IVFFlat in pgvector) is another index. It puts the vectors into groups, and searches only the closest groups. It is built faster and uses less memory than HNSW, but has a worse balance of speed and accuracy.

### What do we give up?

- **Recall:** how many of the true closest results did we find? If we find 9 of the true top 10, recall is 90%.
- **Memory and build time:** the index takes space, and takes time to build.

Most indexes have a setting to search more carefully: better recall, but slower.

> **Say it in an interview:** "Exact search compares the query with every vector. It is always right, but slow at scale. Approximate nearest neighbour search uses an index, like HNSW, and checks only part of the data. It is much faster, but it can miss a true result, so we lose some recall. For small data, I would use exact search."

**Read more:** [pgvector: indexing](https://github.com/pgvector/pgvector#indexing) · [pgvector: HNSW](https://github.com/pgvector/pgvector#hnsw) · [Microsoft: exact and approximate search](https://learn.microsoft.com/en-us/azure/search/vector-search-ranking)

## 11. Choosing and changing the embedding model

### How to choose one

| Question | Why it matters |
|---|---|
| Does it know our language? | Many models are trained mostly on English |
| How much text can it read? | It sets the biggest chunk size |
| How many dimensions? | More numbers can hold more detail, but need more storage and memory |
| Hosted API or our own server? | An API is easy, but we pay per token and send our text out. Our own model keeps the text private, but we must run it |
| **Does it work on our questions?** | The most important one. Test it on real data |

### What if we change the model later?

**We must embed every chunk again.** Old and new vectors come from two different maps, so they cannot be compared.

The dangerous case is a new model with the **same** number of dimensions. The database gives no error. Search still runs, and the results are bad.

A safe change:

1. Embed all chunks with the new model, in a **new** column or table.
2. Test old and new with the same questions.
3. Switch the chunks and the questions **together**.
4. Delete the old vectors.

> **Say it in an interview:** "Embeddings from different models cannot be compared. So if I change the model, I must re-embed all chunks and rebuild the index. I would do it next to the old one, test both with the same questions, and then switch. I also always keep the original text, because I need it to re-embed."

**Read more:** [OpenAI: embedding models](https://developers.openai.com/api/docs/guides/embeddings#embedding-models) · [Sentence Transformers: pretrained models](https://sbert.net/docs/sentence_transformer/pretrained_models.html)

## 12. How do we know that search is good?

We do not guess. We make a small **test set**: real questions, and for each one the chunk that has the answer. Then we run search and count.

**Recall@k:** of the right chunks, how many are in the top k? With one right chunk per question, it is simple: 10 questions, and 8 times the right chunk is in the top 3, so recall@3 is 80%.

Run the same test after **every** change: chunk size, model, index, documents.

### When search gives a bad result

Check in this order:

1. **Is the answer in the documents at all?** If not, search cannot find it.
2. **Is the chunk good?** Cut in the middle, mixed topics, missing its heading?
3. **Is it found, but too low?** Try a bigger k, hybrid search, or a **reranker**, a second model that sorts the results again (T05).
4. **Does the question have exact codes or names?** Add keyword search.
5. **Is the data old?** Was the document embedded again after it changed?

> **Say it in an interview:** "I make a test set of real questions with the correct chunk for each. Then I measure recall at k: how often the correct chunk is in the top k. I run it after every change, so I can compare chunk sizes or models with numbers, not by feeling."

**Read more:** [Google ML glossary: recall at k](https://developers.google.com/machine-learning/glossary#recall-at-k-recallk)

---

# Part B: our project

Part A is the theory. This part is **our example** of it. An interviewer will not ask about our model or our numbers. But after a definition, a good answer often adds: "In my project, I ...". This is where that sentence comes from.

## 13. Our setup

The job: a customer asks a question, and we find the right piece of 9 help articles.

| Concept (Part A) | What we use |
|---|---|
| Embedding model | `all-MiniLM-L6-v2`: small and free, runs on our own computer |
| Dimension | 384 |
| Input limit | 256 **word pieces** (this model's name for tokens), about 150 to 200 words |
| Compare with | Cosine similarity |
| Chunks | By heading, long sections split at 100 words with 20 words overlap, heading added |
| Top k | 3 |
| Search | Exact, in memory: we have only 40 chunks |
| Vector database | None yet. T05 adds PostgreSQL with pgvector and an HNSW index |

**The limit is silent.** Our model drops everything after 256 word pieces, with no error. We tested it: we took a text over the limit and added one more sentence. Both gave the same vector. The model never saw the new sentence.

**Read more:** [all-MiniLM-L6-v2 model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)

## 14. Our code

### Make embeddings and compare them

From [`embed_test.py`](embed_test.py):

```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")     # load the model (first run: download, 90 MB)
embeddings = model.encode(sentences)                # one vector per sentence
scores = model.similarity(embeddings, embeddings)   # cosine similarity of every pair
```

### Cut the articles

From [`chunk_compare.py`](chunk_compare.py). Fixed size with overlap:

```python
def chunk_fixed(text: str, size: int = 100, overlap: int = 20) -> list[str]:
    words = text.split()
    step = size - overlap                           # move 80 words, so 20 repeat
    chunks = []
    for start in range(0, len(words), step):        # 0, 80, 160, ...
        chunk = words[start : start + size]
        chunks.append(" ".join(chunk))
        if start + size >= len(words):              # reached the end
            break
    return chunks
```

Then the combined way: by heading first, and `chunk_fixed` only makes a cut when a section is long.

```python
for heading, section in chunk_by_heading(text):
    for piece in chunk_fixed(section, size, overlap):
        chunks.append((heading, piece))
```

### Search

From [`search_compare.py`](search_compare.py). These are the two parts of section 7:

```python
# Ingesting: once
vectors = model.encode([text for _, text in chunks])

# Searching: for every question
question_vector = model.encode(question)
scores = model.similarity(question_vector, vectors)[0]     # one score per chunk
order = scores.argsort(descending=True).tolist()           # best chunk first
```

### The same search in PostgreSQL

T05 builds this. `<=>` is cosine **distance**, which is 1 minus the similarity. So the smallest is the closest:

```sql
CREATE TABLE chunks (id text PRIMARY KEY, heading text, text text, embedding vector(384));

SELECT text FROM chunks
ORDER BY embedding <=> $1          -- $1 is the question's vector
LIMIT 3;                           -- top k

CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops);
```

### Tests

[`test_chunks.py`](test_chunks.py) tests the cutting: the overlap repeats, a short text stays whole, and no words are lost. It needs no model, so it is fast.

**Read more:** [Sentence Transformers: quickstart](https://sbert.net/docs/quickstart.html) · [pgvector: querying](https://github.com/pgvector/pgvector#querying)

## 15. Our results

We cut the 9 articles in four ways, and asked the same 5 questions each time:

| Way | Chunks | Average size | Right chunk first | Right chunk in the top 3 |
|---|---|---|---|---|
| Fixed size, with overlap | 28 | 81 words | 4 of 5 | 5 of 5 |
| By heading | 39 | 42 | 3 of 5 | 4 of 5 |
| By heading, long sections split | 40 | 42 | 3 of 5 | 4 of 5 |
| **The same, with the heading added** | 40 | 42 + heading | **4 of 5** | **5 of 5** |

What we learned:

- **The heading matters.** One question said "my parcel says delivered". The word "delivered" was only in the heading. Without the heading, the right chunk was 4th. With it, 1st.
- **Simple fixed size did well too.** But its chunks were twice as long, and most of the best ones mixed two or more topics.
- **Search always finds something.** We asked about a student discount, which is not in our articles. The best chunk still scored 0.31. Questions with an answer scored 0.66 or more.
- **Five questions is a small test.** It can show a problem. It cannot prove which way is best.

**Your interview sentence:** "In my project, I compared four chunking methods with the same questions. Adding the heading to each chunk moved one answer from fourth place to first."

The full table with all scores is in the [README](README.md#results).

## 16. New Python in this topic

| TypeScript / Node | Python |
|---|---|
| `path.join(__dirname, "articles")` | `Path(__file__).parent / "articles"` |
| `fs.readFileSync(p, "utf8")` | `path.read_text()` |
| `path.parse(p).name` | `path.stem` |
| `text.split(/\s+/)` | `text.split()` |
| `words.slice(a, b)` | `words[a:b]` |
| `chunk.join(" ")` | `" ".join(chunk)` |
| `arr.push(...items)` | `arr += items` |
| `Object.values(obj)` | `obj.values()` |
| `[string, string]` | `tuple[str, str]` |
| `line.startsWith("# ") \|\| line.startsWith("## ")` | `line.startswith(("## ", "# "))` |
| `name.padEnd(9)` | `f"{name:<9}"` |
| `score.toFixed(2)` | `f"{score:.2f}"` |

- **`Path(__file__).parent`** is the folder of the current file. So the script finds `articles/` from any folder we run it in.
- **`for _, text in chunks`**: the name `_` means "there is a value here, and we do not use it".
- **`next(p for p, i in enumerate(order, 1) if ...)`** gives the first match, like `find()`. `enumerate(order, 1)` starts counting at 1.

**Read more:** [pathlib](https://docs.python.org/3/library/pathlib.html) · [Python tutorial: data structures](https://docs.python.org/3/tutorial/datastructures.html)

---

# Part C: the interview

## 17. Where each interview question is answered

Practise in three steps: read the section, close the file, and say the answer out loud. Then compare with the model answers in [NOTES.md](NOTES.md#model-answers).

**A good answer has three parts:** the definition, a simple example, and one trade-off or one thing from our project. Keep it under a minute.

| Question | Section |
|---|---|
| 1. What is an embedding, and why is it useful for search? | [3](#3-what-is-an-embedding) |
| 2. How do you choose a chunk size? | [5](#5-what-is-a-chunk), [6](#6-how-do-we-cut-a-text-into-chunks) |
| 3. Why use pgvector instead of a separate vector database? | [9](#9-what-is-a-vector-database) |
| 4. What is approximate nearest neighbour search, and what do you give up? | [10](#10-how-is-search-fast-with-millions-of-vectors) |
| 5. What happens if you change the embedding model after ingesting? | [11](#11-choosing-and-changing-the-embedding-model) |
| 6. What is a vector, and how is it different from an embedding? | [2](#2-what-is-a-vector), [3](#3-what-is-an-embedding) |
| 7. What is chunking, and why do we need it? | [5](#5-what-is-a-chunk) |
| 8. How does semantic search work, from document to result? | [7](#7-how-does-semantic-search-work) |
| 9. Keyword search or semantic search: when do you use which? | [8](#8-keyword-semantic-and-hybrid-search) |
| 10. How do you measure if search is good? | [12](#12-how-do-we-know-that-search-is-good) |

---

**Next:** run the code in this folder (see the [README](README.md)), then revise with [NOTES.md](NOTES.md).
