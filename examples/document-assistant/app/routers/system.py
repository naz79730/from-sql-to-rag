"""/api/health and /api/stats."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from psycopg import Connection

from .collections import conn

router = APIRouter(prefix="/api", tags=["system"])


@router.get("/health")
def health(request: Request, db: Connection = Depends(conn)):
    row = db.execute(
        """SELECT current_setting('server_version') AS postgres,
                  (SELECT extversion FROM pg_extension WHERE extname = 'vector') AS pgvector"""
    ).fetchone()
    models = {"embeddings": request.app.state.embedder.name, "llm": request.app.state.llm.name}
    return {"status": "ok", "database": row, "models": models}


# Aggregating over two one-to-many joins at once would multiply rows
# (every document row repeated once per chunk). Aggregating each level in
# its own CTE first, then joining, keeps every number correct.
STATS_SQL = """
WITH doc_stats AS (
    SELECT collection_id,
           count(*)               AS documents,
           sum(length(content))   AS chars,
           max(updated_at)        AS last_update
    FROM documents
    GROUP BY collection_id
),
chunk_stats AS (
    SELECT d.collection_id,
           count(ch.id)           AS chunks,
           count(ch.embedding)    AS embedded_chunks
    FROM chunks ch
    JOIN documents d ON d.id = ch.document_id
    GROUP BY d.collection_id
)
SELECT c.id, c.name,
       coalesce(ds.documents, 0)::int        AS documents,
       coalesce(ds.chars, 0)::int            AS chars,
       coalesce(cs.chunks, 0)::int           AS chunks,
       coalesce(cs.embedded_chunks, 0)::int  AS embedded_chunks,
       ds.last_update
FROM collections c
LEFT JOIN doc_stats   ds ON ds.collection_id = c.id
LEFT JOIN chunk_stats cs ON cs.collection_id = c.id
ORDER BY c.name
"""


@router.get("/stats")
def stats(db: Connection = Depends(conn)):
    return {"collections": db.execute(STATS_SQL).fetchall()}
