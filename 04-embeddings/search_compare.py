# Compare chunking methods by search: embed every chunk, ask test questions,
# and show the best chunk each method finds, with its score and the place of the
# chunk that has the answer (1 = found first).

from sentence_transformers import SentenceTransformer

from chunk_compare import chunk_by_heading, chunk_combined, chunk_fixed, load_articles

METHODS = ["fixed", "heading", "combined", "context"]

# Each question comes with a few words from the sentence that answers it.
QUESTIONS = [
    (
        "Can I return something I bought in the sale?",
        "Items bought in a sale can be returned",
    ),
    (
        "I was charged twice for one order",
        "Holds disappear on their own within 5 business days",
    ),
    ("How much does express delivery cost?", "It costs 9.99"),
    ("My parcel says delivered but it is not here", "Check with your neighbours"),
    ("How long until I get my money back?", "5 to 7 business days"),
]

model = SentenceTransformer("all-MiniLM-L6-v2")
articles = load_articles()


# Cut every article with one method. Returns (article name, chunk text) pairs.
# "context" is "combined" with the section heading put back at the start.
def get_chunks(method: str) -> list[tuple[str, str]]:
    chunks = []
    for name, text in articles.items():
        if method == "fixed":
            pieces = chunk_fixed(text)
        elif method == "heading":
            pieces = [t for _, t in chunk_by_heading(text)]
        elif method == "combined":
            pieces = [t for _, t in chunk_combined(text)]
        elif method == "context":
            pieces = [f"{h}: {t}" for h, t in chunk_combined(text)]
        else:
            raise ValueError(f"unknown method: {method}")
        for piece in pieces:
            chunks.append((name, piece))
    return chunks


if __name__ == "__main__":
    # Embed the chunks of each method once, and keep them with their vectors.
    index = {}
    for method in METHODS:
        chunks = get_chunks(method)
        vectors = model.encode([text for _, text in chunks])
        index[method] = (chunks, vectors)

    # For each question, score every chunk and sort them, best first. Print the
    # best chunk, and the place of the first chunk that has the answer.
    for question, answer in QUESTIONS:
        print(f"\nQ: {question}")
        question_vector = model.encode(question)
        for method, (chunks, vectors) in index.items():
            scores = model.similarity(question_vector, vectors)[0]
            order = scores.argsort(descending=True).tolist()
            best = order[0]
            name, text = chunks[best]
            score = scores[best].item()
            place = next(p for p, i in enumerate(order, 1) if answer in chunks[i][1])
            print(
                f"  {method:<9} {score:.2f}  answer at {place}  {name}: {text[:50]}..."
            )
