# T04 — Embeddings and chunking: notes

Revision notes for this topic. To learn it, read [LESSON.md](LESSON.md) first. The topic overview is in [README.md](README.md).

## Big ideas

- **A vector is an ordered list of numbers with a fixed length.** `[4, 3]` is one. We can see it as an arrow, with a direction and a length.
- **An embedding is a vector that holds meaning.** A model makes it from a text. Texts with a similar meaning get close vectors, even with different words.
- **A chunk is a small piece of a longer text, stored and searched on its own.** It gets its own vector. The vector finds it; its text is what we use.
- **The model fixes the dimension.** A short question and a long chunk get the same number of values, so we can compare them.
- **Every model has an input limit.** Longer text can be cut off with no error.
- **One chunk, one topic, and it makes sense on its own.** Cut by heading, split long sections, put the heading back.
- **Search always returns something.** A closest chunk is not always an answer.
- **Take the top few, not only the first.** The right chunk is often second or third.
- **Keyword search finds words, semantic search finds meaning.** Hybrid search uses both.
- **An index trades recall for speed.** Small data does not need one.
- **New model, new vectors.** Old and new cannot be compared.
- **Measure with recall@k:** how often the right chunk is in the top k.

## How search by meaning works

```
once:          articles ──► chunks ──► embedding model ─► vectors
                                                              │
each question: question ─────────────► the same model ──► vector ──► compare with every chunk
                                                              │      (cosine similarity)
                                                              ▼
                                                     top k chunks, best first
```

## Our project: key code

```python
model = SentenceTransformer("all-MiniLM-L6-v2")
vectors = model.encode([text for _, text in chunks])                 # one call for all chunks
scores = model.similarity(model.encode(question), vectors)[0]        # one score per chunk
order = scores.argsort(descending=True).tolist()                     # chunk numbers, best first

def chunk_combined(text, size=100, overlap=20):
    chunks = []
    for heading, section in chunk_by_heading(text):                  # one topic per section
        for piece in chunk_fixed(section, size, overlap):            # split only long ones
            chunks.append((heading, piece))
    return chunks

pieces = [f"{h}: {t}" for h, t in chunk_combined(text)]              # heading back in the text

len(model.tokenizer(text)["input_ids"])                              # word pieces: keep under 256
```

```sql
embedding vector(384)                                                -- same as the model's dimension
SELECT heading, 1 - (embedding <=> $1) AS similarity
FROM chunks ORDER BY embedding <=> $1 LIMIT 3;                       -- distance: smallest first
CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops);     -- matches <=>
```

## Our project: results

| What | Result |
|---|---|
| Order arrive ↔ delivery take | 0.64, no shared words |
| Refund ↔ money back | 0.56, only "I" shared |
| Refund ↔ reset password | 0.34, different topics, similar wording |
| Question with no answer in the articles | Best chunk still scored about 0.3 |

| Method | Chunks | Biggest | Answer in 1st place | Answer in the top 3 |
|---|---|---|---|---|
| fixed (100 words, 20 overlap) | 28 | 100 words | 4 of 5 | 5 of 5, but mixed topics |
| heading | 39 | 163 | 3 of 5 | 4 of 5 |
| combined | 40 | 100 | 3 of 5 | 4 of 5 |
| **context** (combined + heading in text) | 40 | 100 + heading | **4 of 5** | **5 of 5** |

The near miss: "How long until I get my money back?" found "After we receive it" first. The right section was third.

## Common traps

- Text over the limit gives a normal vector and no error. Count the word pieces.
- Removing the heading from a chunk removes the words customers search for.
- A score is not a percentage, and a good limit for one model is wrong for another.
- A high score can still be the wrong chunk. Check with questions whose answers we know.
- `<=>` is a distance: small is close. Similarity is `1 - distance`: big is close.
- `ORDER BY 1 - (embedding <=> $1) DESC` does not use the index. Order by the distance, with a `LIMIT`.
- The index must match the operator: `vector_cosine_ops` for `<=>`.
- A new model with the **same** dimension gives no error, only bad results.
- `overlap` must be smaller than `size`, or the chunker cannot move forward.
- Five questions can show a problem. They cannot prove which method is best.

## Terms

Embedding, vector, dimension, cosine similarity, semantic search, keyword search, word piece, chunk, chunk overlap, vector database, pgvector, nearest neighbour, approximate nearest neighbour, HNSW index, recall. Meanings: [glossary](../docs/GLOSSARY.md).

## Model answers

Try each question first: say or write the answer without looking, then compare. The questions alone are in the [README](README.md#interview-questions).

A good answer starts with the answer itself, gives one example, and ends with the trade-off or the last step.

**1. What is an embedding, and why is it useful for search?**

An embedding is a vector that a model generates to represent the meaning of a text. It lets us search by meaning, not only by words. Keyword search matches the same words. So if a customer writes "money back" and our article says "refund", it can miss the article. With semantic search, we store an embedding for each text. Then we embed the question with the same model and find the closest vectors. "Money back" and "refund" have a similar meaning, so their vectors are close, and we find the right article.

*Remember: different words, same meaning, close vectors.*

<details>
<summary>More detail</summary>

An embedding is a vector that represents the meaning of a text. A trained model creates it. Texts with a similar meaning get vectors that are close together. For example, "refund" and "money back" are different words, but their embeddings are close. This is useful because keyword search only finds the same words. With embeddings, customers can ask in their own words, and we still find the right text. We embed the documents once, embed each question, and find the closest ones. One thing to watch: search always returns something, even when we have no answer. *My example:* in my project, "How do I get a refund?" and "I want my money back" got a high score, and unrelated sentences scored near zero.
</details>

**2. How do you choose a chunk size?**

There is no perfect size. If chunks are too big, they mix many topics, so it's hard to find the right one, and they cost more when we send them to the LLM. If they are too small, they lose context, and we don't know what the text is about. So I check the model's input limit, start with a few hundred tokens and some overlap, and test with real questions. The goal is one topic per chunk, and it should make sense on its own.

*Remember: no perfect size → too big → too small → test.*

<details>
<summary>More detail</summary>

There is no perfect size, so I look at three things: the model's input limit, the documents and the questions. If a chunk is too big, it mixes topics, so it is hard to find, and it costs more tokens in the LLM call. If it is too small, it loses context. The goal is one topic per chunk, and it should make sense on its own. I start with a few hundred tokens and some overlap, then test with real questions. If the documents have headings, I cut by heading first and split only the long sections. *My example:* I compared four ways with the same questions. Adding the heading to each chunk moved one answer from fourth place to first.
</details>

**3. Why use pgvector instead of a separate vector database?**

A vector database stores embeddings and quickly finds the ones closest to a query vector. pgvector is an extension that adds this to PostgreSQL. So if the team already uses PostgreSQL, I would start with pgvector: there is one system to run and secure, and I can combine vector search with normal SQL filters, like language or customer. If I saw a real scaling problem later, I would look at a separate vector database.

*Remember: store + find the closest. One system + SQL filters.*

<details>
<summary>More detail</summary>

pgvector is an extension that adds vector search to PostgreSQL. If the team already uses Postgres, it is one system to run, back up and secure. And one SQL query can search by meaning and filter by normal columns, like language or customer. A separate vector database can make sense at very big scale, or when vector search is so busy that it slows down the rest of the app. But it is one more system to run and keep in sync. So I start simple, and move only when I measure a real problem. *My example:* I chose pgvector for my project because the data is small. I haven't worked at very big scale.
</details>

**4. What is approximate nearest neighbour search, and what do you give up?**

Exact search compares the question with every vector. It's always right, but slow with millions of vectors. Approximate nearest neighbour search uses an index, like HNSW, and checks only part of the data. HNSW is a graph with layers. It's like finding a coffee shop: first the city, then the area, then the street. It's much faster, but it can miss a true closest result, so we lose some recall. The index also needs more memory. With few vectors, I would use exact search.

*Remember: exact = always right, slow. Approximate = fast, can miss.*

<details>
<summary>More detail</summary>

Exact search compares the question with every vector. It is always right, but slow with millions of vectors. Approximate nearest neighbour search uses an index and checks only part of the data, so it is much faster. The most common example is HNSW. It is a graph with layers: the search starts with long jumps, then takes shorter steps near the answer. What I give up is recall: sometimes it misses a true closest result. The index also needs memory and time to build. I can set it to search more carefully, but then it is slower. For small data, I use exact search. *My example:* my project has only 40 chunks, so it does not need an index.
</details>

**5. What happens if you change the embedding model after ingesting?**

Every model has its own map of meaning, so old and new embeddings can't be compared. I have to re-embed all the chunks with the new model. If the dimension is different, the database gives an error. But if it's the same, there's no error, only wrong results, and that's more dangerous. So I put the new embeddings in a new table, build the index, and test both with the same questions. Then I switch the chunks and the questions together. I always store the original text, because I can't get it back from an embedding.

*Remember: new table → re-embed → test → switch together → delete old.*

<details>
<summary>More detail</summary>

Embeddings from different models can't be compared, so I must embed every chunk again and rebuild the index. If the new model has another dimension, the database gives an error, so I notice. The dangerous case is the same dimension: there is no error, only bad results. To do it safely, I put the new vectors in a new column or table. I test old and new with the same questions. Then I switch the chunks and the questions together. I always keep the original text, because I can't get it back from a vector.
</details>

**6. What is a vector, and how is it different from an embedding?**

A vector is an ordered list of numbers with a fixed length. An embedding is a special vector: a model generates it, and it represents the meaning of a text. Texts with a similar meaning get vectors that are close together. So every embedding is a vector, but not every vector is an embedding. For example, latitude and longitude is a vector, but not an embedding.

*Remember: vector = list of numbers. Embedding = vector + meaning.*

<details>
<summary>More detail</summary>

A vector is an ordered list of numbers with a fixed length. The number of values is its dimension. We can think of it as a point or an arrow in space, so we can measure how close two vectors are. An embedding is a special vector: a trained model makes it, and it represents the meaning of a text. So every embedding is a vector, but not every vector is an embedding. For example, a latitude and longitude is a vector, but it is not an embedding.
</details>

**7. What is chunking, and why do we need it?**

Chunking means dividing a long text into small pieces, and each piece gets its own embedding. We need it for three reasons. First, one vector for a long text mixes many topics, so it's hard to find the right result. Second, embedding models have an input limit. Third, in RAG we send the found text to an LLM, so small pieces cost less. A common way is to cut by heading, then split the long sections by fixed size.

*Remember: mixed topics → input limit → LLM cost.*

<details>
<summary>More detail</summary>

Chunking means cutting a long document into small pieces. Each piece gets its own embedding. We need it for three reasons. First, one vector for a long document mixes many topics, so it is not close to any single question. Second, embedding models have an input limit. Third, in RAG we send the found text to an LLM, and small pieces cost less and have less noise. It is like giving someone the right page, not the whole book.
</details>

**8. How does semantic search work, from document to result?**

There are two parts. First, we prepare the documents: we cut them into chunks, create an embedding for each chunk, and store the vector with its text in a vector database, like pgvector. Second, when a customer asks a question, we embed it with the same model, compare it with the stored vectors using cosine similarity, and take the top few chunks. In RAG, we then send those chunks to the LLM to write the answer.

*Remember: chunk → embed → store. Then embed the question → compare → top k → LLM.*

<details>
<summary>More detail</summary>

There are two parts. The first is ingesting. I split the documents into chunks, create an embedding for each chunk, and store the vector with the text and metadata. The second is searching. I embed the question with the same model, find the closest vectors, usually with cosine similarity, and take the top few chunks. I take more than one, because the right chunk is often second or third. In RAG, those chunks then go to the LLM, and it writes the answer from them.
</details>

**9. Keyword search or semantic search: when do you use which?**

I use keyword search for exact things, like a product code, an order ID or a name. I use semantic search when customers ask in their own words. For example, the customer writes "when will I get my money back", but our article says "refund". The words are different, but the meaning is similar. In a real system, users do both, so I would often use hybrid search: it runs both searches and merges the results.

*Remember: exact things → keyword. Own words → semantic. Both → hybrid.*

<details>
<summary>More detail</summary>

Keyword search matches words. It is good for exact things, like product codes, names and error codes. Semantic search matches meaning. It is good when users ask in their own words. They fail in different places: keyword search misses "refund" when the user writes "money back", and semantic search can miss an exact code. So for many real systems I would use hybrid search. It runs both and merges the results.
</details>

**10. How do you measure if search is good?**

I create a test set of real questions, and for each one I write down the correct chunk. Then I check how often the correct chunk is in the top 3 results. If it's there for 8 of 10 questions, recall at 3 is 80%. I run the same test after every change, so I compare with numbers, not by feeling.

*Remember: test set → correct chunk → top k → recall@k → after every change.*

<details>
<summary>More detail</summary>

I make a test set: real questions, and the correct chunk for each one. Then I measure recall at k: how often the correct chunk is in the top k results. For example, if it is in the top 3 for 8 of 10 questions, recall at 3 is 80 percent. I run the same test after every change, like a new chunk size or a new model. So I compare with numbers, not by feeling. *My example:* I tested four chunking methods with five questions. That is small, so for a real product I would use many more.
</details>

## Practice questions

Answer each one out loud, then open the answer.

<details>
<summary><b>1. Walk through what happens from "How much does express delivery cost?" to the right chunk.</b></summary>

Before any question, the articles are cut into 40 chunks, and each chunk is embedded once. When the question comes, the same model turns it into 384 numbers. We compute the cosine similarity between that vector and all 40 chunk vectors, and sort them. The best is "Express delivery: Express delivery takes 1 to 2 business days. It costs 9.99...", with 0.78. We take the top 3.
</details>

<details>
<summary><b>2. Why can a 5-word question be compared with a 100-word chunk?</b></summary>

The dimension is fixed by the model, not by the text. Both become 384 numbers, on the same "map". The score compares the direction of the two vectors.
</details>

<details>
<summary><b>3. What does overlap do? Show a case where it helped.</b></summary>

Each chunk repeats the last words of the one before, so a sentence cut in the middle is complete in one of the two. In the returns article, the first 100 words end with "Items bought". The next chunk starts 20 words earlier, so it has the full sentence "Items bought in a sale can be returned like any other item".
</details>

<details>
<summary><b>4. Why did the heading and combined methods miss "My parcel says delivered but it is not here"?</b></summary>

The key words were in the heading, "The tracking says delivered, but I do not have it", and these methods embed only the text under it. So a chunk about missing items scored higher, and the answer was fourth. With the heading back in the chunk, the answer was first.
</details>

<details>
<summary><b>5. The best chunk scored 0.31. What do you do?</b></summary>

I do not trust it only because it is first: search always returns something. In my test, questions that the articles answer scored 0.66 or more, and two questions with no answer scored about 0.3. So a low score is a hint. But the right limit depends on the model and the texts, so I would choose it with many test questions. The LLM also needs a rule to say "I don't know" when the chunks do not have the answer.
</details>

<details>
<summary><b>6. What is the difference between cosine similarity and <code>&lt;=&gt;</code> in pgvector?</b></summary>

`<=>` is the cosine distance: 1 minus the similarity. For distance, small is close, so we sort from smallest to biggest. For similarity, big is close. Ordering by the plain distance with a `LIMIT` also lets Postgres use the index.
</details>

<details>
<summary><b>7. We added an HNSW index, and one search now misses a chunk it found before. Is it a bug?</b></summary>

Probably not. HNSW is approximate: it checks only part of the rows, so it can miss a true closest one. I compare its results with exact search to measure recall. If recall is too low, I raise `hnsw.ef_search`. For a small table, I can remove the index and use exact search.
</details>

<details>
<summary><b>8. Interview: customers say the bot cannot find an answer that is in the help center. What do you check?</b></summary>

I take the real question and look at the top 10 chunks with their scores. First, is the answer in the table at all? Maybe the article was never ingested, or it changed after ingesting. Then, is the text complete, or was a long chunk cut off at the model's limit? Then the chunk itself: does it mix topics, or miss its heading? If the right chunk is in place 4 and we send 3, I look at k, or a better order. I also check that the question and the chunks use the same model. After the fix, I add the question to my test set and rerun all of them.
</details>
