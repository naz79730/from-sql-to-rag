"""/api/collections — CRUD for document collections."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request, Response, status
from psycopg import Connection

from ..errors import ApiError, not_found
from ..schemas import Collection, CollectionCreate, CollectionUpdate

router = APIRouter(prefix="/api/collections", tags=["collections"])


def conn(request: Request):
    yield from request.app.state.db.connection()


# LEFT JOIN + GROUP BY: also returns collections without any documents.
SELECT_COLLECTIONS = """
    SELECT c.id, c.name, c.description, c.created_at,
           count(d.id)::int AS document_count
    FROM collections c
    LEFT JOIN documents d ON d.collection_id = c.id
"""


def fetch_collection(db: Connection, collection_id: int) -> dict:
    row = db.execute(
        SELECT_COLLECTIONS + " WHERE c.id = %s GROUP BY c.id", (collection_id,)
    ).fetchone()
    if row is None:
        raise not_found("Collection", collection_id)
    return row


def ensure_name_free(db: Connection, name: str, except_id: int | None = None) -> None:
    taken = db.execute(
        "SELECT 1 FROM collections WHERE lower(name) = lower(%s) AND id IS DISTINCT FROM %s",
        (name, except_id),
    ).fetchone()
    if taken:
        raise ApiError(409, "conflict", f"A collection named '{name}' already exists.")


@router.get("", response_model=list[Collection])
def list_collections(db: Connection = Depends(conn)):
    return db.execute(SELECT_COLLECTIONS + " GROUP BY c.id ORDER BY c.name").fetchall()


@router.get("/{collection_id}", response_model=Collection)
def get_collection(collection_id: int, db: Connection = Depends(conn)):
    return fetch_collection(db, collection_id)


@router.post("", response_model=Collection, status_code=status.HTTP_201_CREATED)
def create_collection(body: CollectionCreate, response: Response, db: Connection = Depends(conn)):
    ensure_name_free(db, body.name)
    new_id = db.execute(
        "INSERT INTO collections (name, description) VALUES (%s, %s) RETURNING id",
        (body.name, body.description),
    ).fetchone()["id"]
    db.commit()
    response.headers["Location"] = f"/api/collections/{new_id}"
    return fetch_collection(db, new_id)


@router.patch("/{collection_id}", response_model=Collection)
def update_collection(collection_id: int, body: CollectionUpdate, db: Connection = Depends(conn)):
    changes = body.model_dump(exclude_unset=True)
    if not changes:
        raise ApiError(400, "validation_error", "Send at least one field to change.")
    for field, value in changes.items():
        if value is None:
            raise ApiError(400, "validation_error", f"{field} cannot be null.",
                           [{"field": field, "problem": "must not be null"}])
    fetch_collection(db, collection_id)  # 404 if missing
    if "name" in changes:
        ensure_name_free(db, changes["name"], except_id=collection_id)
    # Column names come from our own model (never from user input), values are parameters.
    assignments = ", ".join(f"{col} = %({col})s" for col in changes)
    db.execute(f"UPDATE collections SET {assignments} WHERE id = %(id)s", {**changes, "id": collection_id})
    db.commit()
    return fetch_collection(db, collection_id)


@router.delete("/{collection_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_collection(collection_id: int, db: Connection = Depends(conn)):
    row = fetch_collection(db, collection_id)
    if row["document_count"] > 0:
        # The foreign key (ON DELETE RESTRICT) would refuse it anyway; we explain why.
        raise ApiError(
            409, "conflict",
            f"Collection {collection_id} still contains {row['document_count']} document(s). Delete them first.",
        )
    db.execute("DELETE FROM collections WHERE id = %s", (collection_id,))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
