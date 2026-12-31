# Ingest: create the chunks table and its two indexes, then embed every chunk
# and save it. Safe to run again: same ids are updated, removed chunks deleted.

from ai_labs.knowledge import load_chunks
from ai_labs.store import connect
from vector_search import get_embedder

SCHEMA = """
CREATE TABLE IF NOT EXISTS chunks (
    id text PRIMARY KEY,
    doc text NOT NULL,
    heading text NOT NULL,
    text text NOT NULL,
    embedding vector(384) NOT NULL
)
"""

# HNSW for vector search with cosine distance (<=>), BM25 for keyword search.
INDEXES = [
    """
    CREATE INDEX IF NOT EXISTS chunks_embedding_hnsw
    ON chunks USING hnsw (embedding vector_cosine_ops)
    """,
    """
    CREATE INDEX IF NOT EXISTS chunks_text_bm25
    ON chunks USING bm25 (text) WITH (text_config = 'english')
    """,
]

# Insert a chunk, or update it if its id is already there (no duplicates).
UPSERT = """
INSERT INTO chunks (id, doc, heading, text, embedding)
VALUES (%s, %s, %s, %s, %s)
ON CONFLICT (id) DO UPDATE SET
    doc = EXCLUDED.doc,
    heading = EXCLUDED.heading,
    text = EXCLUDED.text,
    embedding = EXCLUDED.embedding
"""


if __name__ == "__main__":
    conn = connect()
    conn.execute(SCHEMA)
    for sql in INDEXES:
        conn.execute(sql)

    # Embed all chunks in one call, then save them in one batch.
    chunks = load_chunks()
    vectors = get_embedder().encode([chunk.text for chunk in chunks])
    rows = [
        (chunk.id, chunk.doc, chunk.heading, chunk.text, vector)
        for chunk, vector in zip(chunks, vectors, strict=True)
    ]
    with conn.cursor() as cursor:
        cursor.executemany(UPSERT, rows)

    # Remove chunks that no longer exist in the articles.
    conn.execute(
        "DELETE FROM chunks WHERE NOT (id = ANY(%s))", ([chunk.id for chunk in chunks],)
    )
    count = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
    print(f"Saved {len(rows)} chunks. The table now has {count} rows.")
