# Vector search (T04): embed every chunk once, then find the chunks whose
# vectors are closest to the question's vector.

from functools import cache

from sentence_transformers import SentenceTransformer

from ai_labs.knowledge import Chunk, Results


# Load the embedding model on first use, then reuse it. Try the copy already
# on disk first, so a normal run makes no call to Hugging Face (which rate
# limits anonymous calls). Download only if it is not there yet.
@cache
def get_embedder() -> SentenceTransformer:
    try:
        return SentenceTransformer("all-MiniLM-L6-v2", local_files_only=True)
    except OSError:
        return SentenceTransformer("all-MiniLM-L6-v2")


class VectorIndex:
    # Embed all chunks in one call and keep the vectors.
    def __init__(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        self.vectors = get_embedder().encode([chunk.text for chunk in chunks])

    # Score the question against every chunk (cosine similarity), keep the top k.
    def search(self, question: str, k: int = 10) -> Results:
        model = get_embedder()
        scores = model.similarity(model.encode(question), self.vectors)[0]
        top = scores.topk(min(k, len(self.chunks)))
        return [
            (self.chunks[i], score)
            for score, i in zip(top.values.tolist(), top.indices.tolist(), strict=True)
        ]
