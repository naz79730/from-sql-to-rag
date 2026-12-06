"""Indexing (chunks + embeddings) and semantic search."""
from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, Depends, Query, Request
from psycopg import Connection

from ..errors import not_found
from ..rag import retrieval
from ..schemas import Chunk, IndexResult, SearchResult
from .collections import conn

router = APIRouter(prefix="/api", tags=["search"])


def embedder(request: Request):
    return request.app.state.embedder


@router.post("/documents/{document_id}/index", response_model=IndexResult)
def index_one(document_id: int, db: Connection = Depends(conn), emb=Depends(embedder)):
    """Split one document into chunks and store their embeddings."""
    if db.execute("SELECT 1 FROM documents WHERE id = %s", (document_id,)).fetchone() is None:
        raise not_found("Document", document_id)
    n = retrieval.index_document(db, emb, document_id)
    db.commit()
    return {"model": emb.name, "documents": [document_id], "chunks": n}


@router.post("/index", response_model=IndexResult)
def index_missing(collection_id: Optional[int] = Query(None, gt=0),
                  db: Connection = Depends(conn), emb=Depends(embedder)):
    """Index every document that has no chunks yet for the current embedding model."""
    ids = retrieval.documents_needing_index(db, emb, collection_id)
    total = 0
    for doc_id in ids:
        total += retrieval.index_document(db, emb, doc_id)
        db.commit()  # commit per document: progress survives a failure half-way
    return {"model": emb.name, "documents": ids, "chunks": total}


@router.get("/documents/{document_id}/chunks", response_model=list[Chunk])
def list_chunks(document_id: int, db: Connection = Depends(conn)):
    if db.execute("SELECT 1 FROM documents WHERE id = %s", (document_id,)).fetchone() is None:
        raise not_found("Document", document_id)
    return db.execute(
        """SELECT id, chunk_index, content, length(content) AS chars, embedding_model
           FROM chunks WHERE document_id = %s ORDER BY chunk_index""",
        (document_id,),
    ).fetchall()


@router.get("/search", response_model=SearchResult)
def search(
    q: str = Query(..., min_length=2, max_length=500, description="Question or keywords"),
    mode: Literal["hybrid", "vector", "keyword"] = "hybrid",
    k: int = Query(5, ge=1, le=20),
    collection_id: Optional[int] = Query(None, gt=0),
    db: Connection = Depends(conn),
    emb=Depends(embedder),
):
    hits = retrieval.search(db, emb, q, mode=mode, k=k, collection_id=collection_id)
    return {"query": q, "mode": mode, "model": emb.name, "hits": hits}
