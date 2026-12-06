"""Automated API tests: the full CRUD life cycle and every error case of the contract.

    pytest -v
"""


# ---------------------------------------------------------------- happy path
def test_document_crud_life_cycle(client, collection):
    # CREATE → 201 + Location header
    r = client.post("/api/documents", json={
        "collection_id": collection["id"],
        "title": "  Remote Work Policy  ",             # surrounding spaces are trimmed
        "content": "Employees may work remotely up to three days per week.",
    })
    assert r.status_code == 201
    doc = r.json()
    assert doc["title"] == "Remote Work Policy"
    assert doc["collection_name"] == "Handbook"
    assert r.headers["location"] == f"/api/documents/{doc['id']}"

    # READ one → 200
    r = client.get(f"/api/documents/{doc['id']}")
    assert r.status_code == 200
    assert r.json()["content"].startswith("Employees may work remotely")

    # READ list → 200, contains the document, paging metadata present
    r = client.get("/api/documents", params={"collection_id": collection["id"]})
    assert r.status_code == 200
    page = r.json()
    assert page["total"] == 1 and page["items"][0]["id"] == doc["id"]

    # UPDATE (PATCH) → 200, only the sent field changes, updated_at moves forward
    r = client.patch(f"/api/documents/{doc['id']}", json={"source": "handbook/remote.md"})
    assert r.status_code == 200
    patched = r.json()
    assert patched["source"] == "handbook/remote.md"
    assert patched["title"] == "Remote Work Policy"
    assert patched["updated_at"] > doc["updated_at"]

    # REPLACE (PUT) → 200
    r = client.put(f"/api/documents/{doc['id']}", json={
        "collection_id": collection["id"], "title": "Hybrid Work Policy", "content": "New text.",
    })
    assert r.status_code == 200
    assert r.json()["title"] == "Hybrid Work Policy" and r.json()["source"] is None

    # DELETE → 204, then the document is gone → 404
    assert client.delete(f"/api/documents/{doc['id']}").status_code == 204
    assert client.get(f"/api/documents/{doc['id']}").status_code == 404


def test_data_is_persisted_in_the_database(client, document, db_url):
    """The API really writes to PostgreSQL (not to memory)."""
    import psycopg
    with psycopg.connect(db_url) as conn:
        title = conn.execute("SELECT title FROM documents WHERE id = %s", (document["id"],)).fetchone()[0]
    assert title == "Vacation and Leave"


def test_keyword_search_and_paging(client, collection):
    for i in range(5):
        client.post("/api/documents", json={
            "collection_id": collection["id"], "title": f"Doc {i}",
            "content": "expense receipts" if i % 2 == 0 else "security training",
        })
    r = client.get("/api/documents", params={"q": "receipt", "limit": 2})
    body = r.json()
    assert r.status_code == 200
    assert body["total"] == 3 and len(body["items"]) == 2  # stemming: receipt ≈ receipts
    r = client.get("/api/documents", params={"q": "receipt", "limit": 2, "offset": 10})
    assert r.json()["items"] == [] and r.json()["total"] == 3


def test_collection_lists_document_count(client, document, collection):
    r = client.get(f"/api/collections/{collection['id']}")
    assert r.status_code == 200 and r.json()["document_count"] == 1


# ---------------------------------------------------------------- error cases
def test_missing_document_returns_404_with_error_body(client):
    r = client.get("/api/documents/999")
    assert r.status_code == 404
    assert r.json() == {"error": {"status": 404, "code": "not_found",
                                  "message": "Document 999 does not exist.", "details": []}}
    assert client.patch("/api/documents/999", json={"title": "x"}).status_code == 404
    assert client.delete("/api/documents/999").status_code == 404


def test_validation_errors_return_400(client, collection):
    r = client.post("/api/documents", json={"collection_id": collection["id"], "title": "   ", "content": ""})
    assert r.status_code == 400
    err = r.json()["error"]
    assert err["code"] == "validation_error"
    assert {d["field"] for d in err["details"]} == {"title", "content"}

    # unknown field, wrong type, empty PATCH, invalid paging parameter
    assert client.post("/api/collections", json={"name": "A", "color": "red"}).status_code == 400
    assert client.post("/api/documents", json={"collection_id": "abc", "title": "t", "content": "c"}).status_code == 400
    assert client.patch(f"/api/collections/{collection['id']}", json={}).status_code == 400
    assert client.get("/api/documents", params={"limit": 0}).status_code == 400


def test_unknown_collection_is_rejected(client):
    r = client.post("/api/documents", json={"collection_id": 42, "title": "t", "content": "c"})
    assert r.status_code == 400
    assert r.json()["error"]["details"][0]["field"] == "collection_id"


def test_duplicates_return_409(client, collection, document):
    assert client.post("/api/collections", json={"name": "handbook"}).status_code == 409  # case-insensitive
    r = client.post("/api/documents", json={
        "collection_id": collection["id"], "title": "Vacation and Leave", "content": "copy"})
    assert r.status_code == 409


def test_cannot_delete_collection_that_has_documents(client, collection, document):
    r = client.delete(f"/api/collections/{collection['id']}")
    assert r.status_code == 409
    assert "still contains 1 document" in r.json()["error"]["message"]
    # after deleting the document the collection can be deleted
    assert client.delete(f"/api/documents/{document['id']}").status_code == 204
    assert client.delete(f"/api/collections/{collection['id']}").status_code == 204


def test_deleting_a_document_cascades_to_its_chunks(client, document, db_url):
    import psycopg
    with psycopg.connect(db_url) as conn:
        conn.execute("INSERT INTO chunks (document_id, chunk_index, content) VALUES (%s, 0, 'part')",
                     (document["id"],))
    assert client.delete(f"/api/documents/{document['id']}").status_code == 204
    with psycopg.connect(db_url) as conn:
        assert conn.execute("SELECT count(*) FROM chunks").fetchone()[0] == 0


def test_health_reports_pgvector(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json()["database"]["pgvector"]


def test_web_interface_and_styled_docs_are_served(client):
    r = client.get("/")
    assert r.status_code == 200 and "Document Assistant" in r.text
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/static/theme.css").text.count("--blue") >= 1
    docs = client.get("/docs")
    assert docs.status_code == 200 and "swagger-paper.css" in docs.text
    health = client.get("/api/health").json()
    assert health["models"] == {"embeddings": "fake/hashing", "llm": "fake/rules"}
