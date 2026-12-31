# Keyword search with BM25: score chunks by the question words they contain.
# Run it to compare keyword and vector search on the same questions.

import re

from rank_bm25 import BM25Okapi

from ai_labs.knowledge import Chunk, Results, load_chunks
from vector_search import VectorIndex


# BM25 does no cleaning, so we do it: lowercase, keep only letters and digits.
# The same function runs on chunks and questions, so they match.
def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class KeywordIndex:
    # Build the BM25 index from the words of every chunk.
    def __init__(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        self.bm25 = BM25Okapi([tokenize(chunk.text) for chunk in chunks])

    # Score every chunk, sort best first, keep the top k. A score of 0 means
    # no question word is in the chunk, so it is not a result.
    def search(self, question: str, k: int = 10) -> Results:
        scores = self.bm25.get_scores(tokenize(question))
        ranked = sorted(
            zip(self.chunks, scores, strict=True),
            key=lambda pair: pair[1],
            reverse=True,
        )
        return [(chunk, float(score)) for chunk, score in ranked[:k] if score > 0]


QUESTIONS = [
    "Do you take PayPal?",
    "How do I get my money back?",
    "My code for the pickup point",
    "I forgot my login details",
]


if __name__ == "__main__":
    chunks = load_chunks()
    keyword = KeywordIndex(chunks)
    vector = VectorIndex(chunks)

    # For each question, show the top 3 of each method.
    for question in QUESTIONS:
        print(f"\nQ: {question}")
        for name, index in [("keyword", keyword), ("vector", vector)]:
            top = ", ".join(
                f"{chunk.id} ({score:.2f})"
                for chunk, score in index.search(question, 3)
            )
            print(f"  {name:<8} {top or 'no match'}")
