from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

sentences = [
    "How do I get a refund?",
    "I want my money back.",
    "When will my order arrive?",
    "How long does delivery take?",
    "How do I reset my password?",
    "Can I return my shoes?",
]

embeddings = model.encode(sentences)
print(embeddings.shape)
print(embeddings[0][:5])

scores = model.similarity(embeddings, embeddings)

for i in range(len(sentences)):
    for j in range(i + 1, len(sentences)):
        score = scores[i][j].item()
        print(f"{score:.2f}  {sentences[i]}  <->  {sentences[j]}")
