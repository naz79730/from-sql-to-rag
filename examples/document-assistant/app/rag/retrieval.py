"""Ingestion (document → chunks → vectors) and retrieval (question → best chunks).

All retrieval happens in ONE SQL query per mode, so ordinary filters (collection),
joins (document title) and vector similarity are combined by PostgreSQL itself.
"""
from __future__ import annotations

from psycopg import Connection

from .chunking import chunk_text
from .embeddings import Embedder, to_pgvector


# ------------------------------------------------------------------ ingestion
def index_document(db: Connection, embedder: Embedder, document_id: int) -> int:
    """(Re)build the chunks of one document. Returns the number of chunks."""
    doc = db.execute("SELECT title, content FROM documents WHERE id = %s", (document_id,)).fetchone()
    chunks = chunk_text(doc["content"])
    # The title is embedded with every passage: "Vacation and Leave: 26 days ..."
    vectors = embedder.embed_documents([f"{doc['title']}: {c.content}" for c in chunks])
    db.execute("DELETE FROM chunks WHERE document_id = %s", (document_id,))
    with db.cursor() as cur:
        cur.executemany(
            """INSERT INTO chunks (document_id, chunk_index, content, embedding, embedding_model)
               VALUES (%s, %s, %s, %s::vector, %s)""",
            [(document_id, c.index, c.content, to_pgvector(v), embedder.name) for c, v in zip(chunks, vectors)],
        )
    return len(chunks)


def documents_needing_index(db: Connection, embedder: Embedder, collection_id: int | None = None) -> list[int]:
    """Documents without chunks, or embedded with a different model."""
    rows = db.execute(
        """
        SELECT d.id
        FROM documents d
        WHERE (%(cid)s::bigint IS NULL OR d.collection_id = %(cid)s)
          AND NOT EXISTS (SELECT 1 FROM chunks ch
                          WHERE ch.document_id = d.id AND ch.embedding_model = %(model)s)
        ORDER BY d.id
        """,
        {"cid": collection_id, "model": embedder.name},
    ).fetchall()
    return [r["id"] for r in rows]


# ------------------------------------------------------------------ retrieval
_COLUMNS = """ch.id AS chunk_id, ch.document_id, d.title, c.name AS collection,
              ch.chunk_index, ch.content"""

VECTOR_SQL = f"""
SELECT {_COLUMNS},
       1 - (ch.embedding <=> %(qv)s::vector) AS score,       -- cosine similarity
       1 - (ch.embedding <=> %(qv)s::vector) AS similarity
FROM chunks ch
JOIN documents d   ON d.id = ch.document_id
JOIN collections c ON c.id = d.collection_id
WHERE ch.embedding_model = %(model)s
  AND (%(cid)s::bigint IS NULL OR d.collection_id = %(cid)s)
ORDER BY ch.embedding <=> %(qv)s::vector                     -- nearest first (HNSW index)
LIMIT %(k)s
"""

KEYWORD_SQL = f"""
SELECT {_COLUMNS},
       ts_rank(ch.search, websearch_to_tsquery('english', %(q)s)) AS score,
       NULL::float AS similarity
FROM chunks ch
JOIN documents d   ON d.id = ch.document_id
JOIN collections c ON c.id = d.collection_id
WHERE ch.search @@ websearch_to_tsquery('english', %(q)s)
  AND ch.embedding_model = %(model)s
  AND (%(cid)s::bigint IS NULL OR d.collection_id = %(cid)s)
ORDER BY score DESC
LIMIT %(k)s
"""

# Hybrid search with Reciprocal Rank Fusion (RRF):
#   score = 1/(60 + rank in vector list) + 1/(60 + rank in keyword list)
# A passage found by both methods rises to the top; one found by only one still counts.
HYBRID_SQL = f"""
WITH vector AS (
    SELECT ch.id, row_number() OVER (ORDER BY ch.embedding <=> %(qv)s::vector) AS rank
    FROM chunks ch JOIN documents d ON d.id = ch.document_id
    WHERE ch.embedding_model = %(model)s
      AND (%(cid)s::bigint IS NULL OR d.collection_id = %(cid)s)
    ORDER BY ch.embedding <=> %(qv)s::vector
    LIMIT 20
),
keyword AS (
    SELECT ch.id, row_number() OVER (
               ORDER BY ts_rank(ch.search, websearch_to_tsquery('english', %(q)s)) DESC) AS rank
    FROM chunks ch JOIN documents d ON d.id = ch.document_id
    WHERE ch.search @@ websearch_to_tsquery('english', %(q)s)
      AND ch.embedding_model = %(model)s
      AND (%(cid)s::bigint IS NULL OR d.collection_id = %(cid)s)
    ORDER BY rank
    LIMIT 20
),
fused AS (
    SELECT coalesce(v.id, k.id) AS id,
           coalesce(1.0 / (60 + v.rank), 0) + coalesce(1.0 / (60 + k.rank), 0) AS score
    FROM vector v FULL OUTER JOIN keyword k ON k.id = v.id
)
SELECT {_COLUMNS}, f.score,
       1 - (ch.embedding <=> %(qv)s::vector) AS similarity   -- shown to the user
FROM fused f
JOIN chunks ch     ON ch.id = f.id
JOIN documents d   ON d.id = ch.document_id
JOIN collections c ON c.id = d.collection_id
ORDER BY f.score DESC
LIMIT %(k)s
"""


def search(db: Connection, embedder: Embedder, query: str, mode: str = "hybrid",
           k: int = 5, collection_id: int | None = None) -> list[dict]:
    params = {"q": query, "k": k, "cid": collection_id, "model": embedder.name}
    if mode == "keyword":
        return db.execute(KEYWORD_SQL, params).fetchall()
    params["qv"] = to_pgvector(embedder.embed_query(query))
    return db.execute(VECTOR_SQL if mode == "vector" else HYBRID_SQL, params).fetchall()
