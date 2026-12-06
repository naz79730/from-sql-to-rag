"""/api/documents — CRUD for documents, with paging, filtering and keyword search."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query, Request, Response, status
from psycopg import Connection

from ..errors import ApiError, not_found
from ..schemas import Document, DocumentCreate, DocumentPage, DocumentUpdate
from .collections import conn

router = APIRouter(prefix="/api/documents", tags=["documents"])

SELECT_DOCUMENT = """
    SELECT d.id, d.collection_id, c.name AS collection_name, d.title, d.source,
           d.content, length(d.content) AS chars, d.created_at, d.updated_at,
           (SELECT count(*) FROM chunks ch WHERE ch.document_id = d.id)::int AS chunk_count
    FROM documents d
    JOIN collections c ON c.id = d.collection_id
"""


def fetch_document(db: Connection, document_id: int) -> dict:
    row = db.execute(SELECT_DOCUMENT + " WHERE d.id = %s", (document_id,)).fetchone()
    if row is None:
        raise not_found("Document", document_id)
    return row


def check_references(db: Connection, collection_id: int, title: str, except_id: int | None = None) -> None:
    """Turn database rules into clear API errors before writing."""
    if db.execute("SELECT 1 FROM collections WHERE id = %s", (collection_id,)).fetchone() is None:
        raise ApiError(
            400, "validation_error", f"collection_id {collection_id} does not exist.",
            [{"field": "collection_id", "problem": "unknown collection"}],
        )
    duplicate = db.execute(
        "SELECT 1 FROM documents WHERE collection_id = %s AND title = %s AND id IS DISTINCT FROM %s",
        (collection_id, title, except_id),
    ).fetchone()
    if duplicate:
        raise ApiError(409, "conflict", f"This collection already has a document titled '{title}'.")


def drop_stale_chunks(db: Connection, document_id: int) -> None:
    """The text changed, so the old passages and vectors are wrong: remove them.
    The document is re-indexed by POST /api/documents/{id}/index."""
    db.execute("DELETE FROM chunks WHERE document_id = %s", (document_id,))


@router.get("", response_model=DocumentPage)
def list_documents(
    db: Connection = Depends(conn),
    collection_id: Optional[int] = Query(None, gt=0, description="Only documents of this collection"),
    q: Optional[str] = Query(None, min_length=2, max_length=200, description="Keyword search"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    # Build WHERE from optional filters; values are always passed as parameters.
    where, params = [], {"limit": limit, "offset": offset}
    if collection_id is not None:
        where.append("d.collection_id = %(collection_id)s")
        params["collection_id"] = collection_id
    order = "d.updated_at DESC, d.id DESC"
    if q:
        where.append("d.search @@ websearch_to_tsquery('english', %(q)s)")
        order = "ts_rank(d.search, websearch_to_tsquery('english', %(q)s)) DESC, d.id"
        params["q"] = q
    sql = f"""
        SELECT d.id, d.collection_id, c.name AS collection_name, d.title, d.source,
               length(d.content) AS chars, d.created_at, d.updated_at,
               (SELECT count(*) FROM chunks ch WHERE ch.document_id = d.id)::int AS chunk_count,
               count(*) OVER () AS total          -- total rows before LIMIT, for paging
        FROM documents d
        JOIN collections c ON c.id = d.collection_id
        {"WHERE " + " AND ".join(where) if where else ""}
        ORDER BY {order}
        LIMIT %(limit)s OFFSET %(offset)s
    """
    rows = db.execute(sql, params).fetchall()
    total = rows[0]["total"] if rows else _count(db, where, params)
    return {"items": rows, "total": total, "limit": limit, "offset": offset}


def _count(db: Connection, where: list[str], params: dict) -> int:
    # Only needed when the requested page is empty (e.g. offset past the end).
    sql = "SELECT count(*) AS n FROM documents d " + ("WHERE " + " AND ".join(where) if where else "")
    return db.execute(sql, params).fetchone()["n"]


@router.get("/{document_id}", response_model=Document)
def get_document(document_id: int, db: Connection = Depends(conn)):
    return fetch_document(db, document_id)


@router.post("", response_model=Document, status_code=status.HTTP_201_CREATED)
def create_document(body: DocumentCreate, response: Response, db: Connection = Depends(conn)):
    check_references(db, body.collection_id, body.title)
    new_id = db.execute(
        """INSERT INTO documents (collection_id, title, source, content)
           VALUES (%s, %s, %s, %s) RETURNING id""",
        (body.collection_id, body.title, body.source, body.content),
    ).fetchone()["id"]
    db.commit()
    response.headers["Location"] = f"/api/documents/{new_id}"
    return fetch_document(db, new_id)


@router.put("/{document_id}", response_model=Document)
def replace_document(document_id: int, body: DocumentCreate, db: Connection = Depends(conn)):
    """PUT replaces the whole document: every field must be sent."""
    fetch_document(db, document_id)
    check_references(db, body.collection_id, body.title, except_id=document_id)
    db.execute(
        """UPDATE documents
           SET collection_id = %s, title = %s, source = %s, content = %s
           WHERE id = %s""",
        (body.collection_id, body.title, body.source, body.content, document_id),
    )
    drop_stale_chunks(db, document_id)
    db.commit()
    return fetch_document(db, document_id)


@router.patch("/{document_id}", response_model=Document)
def update_document(document_id: int, body: DocumentUpdate, db: Connection = Depends(conn)):
    """PATCH changes only the fields that are sent."""
    changes = body.model_dump(exclude_unset=True)
    if not changes:
        raise ApiError(400, "validation_error", "Send at least one field to change.")
    for required in ("collection_id", "title", "content"):
        if required in changes and changes[required] is None:
            raise ApiError(400, "validation_error", f"{required} cannot be null.",
                           [{"field": required, "problem": "must not be null"}])
    current = fetch_document(db, document_id)
    check_references(
        db, changes.get("collection_id", current["collection_id"]),
        changes.get("title", current["title"]), except_id=document_id,
    )
    assignments = ", ".join(f"{col} = %({col})s" for col in changes)
    db.execute(f"UPDATE documents SET {assignments} WHERE id = %(id)s", {**changes, "id": document_id})
    if "title" in changes or "content" in changes:
        drop_stale_chunks(db, document_id)
    db.commit()
    return fetch_document(db, document_id)


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: int, db: Connection = Depends(conn)):
    # RETURNING tells us in one statement whether a row was deleted.
    deleted = db.execute("DELETE FROM documents WHERE id = %s RETURNING id", (document_id,)).fetchone()
    if deleted is None:
        raise not_found("Document", document_id)
    db.commit()  # its chunks are removed too (ON DELETE CASCADE)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
