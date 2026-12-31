# Rerank: a cross-encoder reads the question and each candidate chunk together
# and scores how relevant the chunk is. Run it to compare hybrid with reranked.

from functools import cache

from sentence_transformers import CrossEncoder

from ai_labs.knowledge import Results
from ai_labs.store import connect
from pg_search import db_index


# Load the reranker on first use, then reuse it. Disk first, download only if
# it is missing (same reason as get_embedder()).
@cache
def get_reranker() -> CrossEncoder:
    name = "cross-encoder/ms-marco-MiniLM-L6-v2"
    try:
        return CrossEncoder(name, local_files_only=True)
    except OSError:
        return CrossEncoder(name)


# Score every (question, chunk) pair and keep the best k. The scores are not
# 0 to 1, only their order matters.
def rerank(question: str, candidates: Results, k: int = 3) -> Results:
    if not candidates:
        return []
    chunks = [chunk for chunk, _ in candidates]
    scores = get_reranker().predict([(question, chunk.text) for chunk in chunks])
    ranked = sorted(
        zip(chunks, scores.tolist(), strict=True),
        key=lambda pair: pair[1],
        reverse=True,
    )
    return ranked[:k]


if __name__ == "__main__":
    index = db_index(connect())
    question = "How long until I get my money back?"
    candidates = index.search(question, 10)
    print(f"Q: {question}")
    print("  hybrid top 3: " + ", ".join(chunk.id for chunk, _ in candidates[:3]))
    for chunk, score in rerank(question, candidates):
        print(f"  reranked {score:6.2f}  {chunk.id}: {chunk.text[:50]}...")
