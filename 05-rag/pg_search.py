# Search in Postgres: pgvector for vector search, pg_textsearch for BM25.
# Run it to see both searches, and how the query plan uses the HNSW index.

import re

import psycopg

from ai_labs.knowledge import Chunk, Results
from ai_labs.store import connect
from hybrid import HybridIndex
from vector_search import get_embedder

# Closest vectors first. <=> is cosine distance, so 1 - distance = similarity.
VECTOR_SQL = """
SELECT id, doc, heading, text, 1 - (embedding <=> %(vector)s) AS score
FROM chunks
ORDER BY embedding <=> %(vector)s
LIMIT %(k)s
"""

# Best BM25 match first. <@> gives a negative BM25 score (lower is better),
# so we flip the sign to show a normal score.
KEYWORD_SQL = """
SELECT id, doc, heading, text,
       -(text <@> to_bm25query(%(question)s, 'chunks_text_bm25')) AS score
FROM chunks
ORDER BY text <@> to_bm25query(%(question)s, 'chunks_text_bm25')
LIMIT %(k)s
"""


def to_results(rows: list[tuple]) -> Results:
    return [
        (Chunk(id=row[0], doc=row[1], heading=row[2], text=row[3]), float(row[4]))
        for row in rows
    ]


class PgVectorIndex:
    def __init__(self, conn: psycopg.Connection) -> None:
        self.conn = conn

    # Embed the question in Python, let Postgres find the closest chunks.
    def search(self, question: str, k: int = 10) -> Results:
        vector = get_embedder().encode(question)
        rows = self.conn.execute(VECTOR_SQL, {"vector": vector, "k": k}).fetchall()
        return to_results(rows)


class PgKeywordIndex:
    def __init__(self, conn: psycopg.Connection) -> None:
        self.conn = conn

    # A score of 0 means no question word is in the chunk, so it is dropped.
    def search(self, question: str, k: int = 10) -> Results:
        rows = self.conn.execute(KEYWORD_SQL, {"question": question, "k": k}).fetchall()
        return [(chunk, score) for chunk, score in to_results(rows) if score > 0]


# Hybrid search with both searches in Postgres.
def db_index(conn: psycopg.Connection) -> HybridIndex:
    return HybridIndex(PgKeywordIndex(conn), PgVectorIndex(conn))


# The plan Postgres picks for the vector query. Client-side binding puts the
# values into the SQL text, which EXPLAIN needs.
def vector_plan(conn: psycopg.Connection, question: str) -> str:
    params = {"vector": get_embedder().encode(question), "k": 3}
    with psycopg.ClientCursor(conn) as cursor:
        cursor.execute("EXPLAIN " + VECTOR_SQL, params)
        plan = "\n".join(f"    {row[0]}" for row in cursor.fetchall())
    # The plan repeats all 384 numbers of the vector; show "[...]" instead.
    return re.sub(r"'\[[^\]]*\]'", "'[...]'", plan)


if __name__ == "__main__":
    conn = connect()
    question = "I forgot my login details"
    print(f"Q: {question}")
    for name, index in [
        ("keyword", PgKeywordIndex(conn)),
        ("vector", PgVectorIndex(conn)),
    ]:
        top = ", ".join(
            f"{chunk.id} ({score:.2f})" for chunk, score in index.search(question, 3)
        )
        print(f"  {name:<8} {top or 'no match'}")

    # With only 40 rows, Postgres reads the whole table: it is cheaper than the
    # index. Turning sequential scans off shows the plan that uses HNSW.
    print("\nPlan, normal:")
    print(vector_plan(conn, question))
    conn.execute("SET enable_seqscan = off")
    print("\nPlan, sequential scan off:")
    print(vector_plan(conn, question))
