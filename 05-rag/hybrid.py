# Hybrid search: run keyword and vector search, then merge the two lists with
# reciprocal rank fusion (RRF). Works with any index: in memory or Postgres.
# Run it to see the merged top 5 from the in-memory indexes.

from ai_labs.knowledge import Chunk, Results, SearchIndex, load_chunks
from keyword_search import KeywordIndex
from vector_search import VectorIndex

RRF_K = 60
CANDIDATES = 20


# Merge ranked lists by position only, not score: each list adds
# 1 / (RRF_K + rank) to a chunk. Chunks liked by both lists rise to the top.
def rrf(*ranked_lists: Results, k: int = RRF_K) -> Results:
    scores: dict[str, float] = {}
    chunks: dict[str, Chunk] = {}
    for ranked in ranked_lists:
        for rank, (chunk, _) in enumerate(ranked, start=1):
            scores[chunk.id] = scores.get(chunk.id, 0.0) + 1 / (k + rank)
            chunks[chunk.id] = chunk
    best_first = sorted(scores, key=lambda chunk_id: scores[chunk_id], reverse=True)
    return [(chunks[chunk_id], scores[chunk_id]) for chunk_id in best_first]


class HybridIndex:
    def __init__(self, keyword: SearchIndex, vector: SearchIndex) -> None:
        self.keyword = keyword
        self.vector = vector

    # Take the top 20 of each search, merge them, keep the top k.
    def search(self, question: str, k: int = 10) -> Results:
        return rrf(
            self.keyword.search(question, CANDIDATES),
            self.vector.search(question, CANDIDATES),
        )[:k]


# Hybrid search over chunks kept in memory (BM25 with rank-bm25).
def memory_index(chunks: list[Chunk]) -> HybridIndex:
    return HybridIndex(KeywordIndex(chunks), VectorIndex(chunks))


if __name__ == "__main__":
    index = memory_index(load_chunks())
    question = "How long until I get my money back?"
    print(f"Q: {question}")
    for chunk, score in index.search(question, 5):
        print(f"  {score:.4f}  {chunk.id}: {chunk.text[:60]}...")
