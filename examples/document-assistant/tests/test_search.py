"""Indexing and search through the API (with the deterministic FakeEmbedder)."""
import pytest


@pytest.fixture
def handbook(client, collection):
    docs = {
        "Vacation and Leave": "Employees receive 26 days of paid vacation. Unused vacation days carry over.",
        "Expense Reimbursement": "Submit receipts within 30 days. Meals are reimbursed up to 45 EUR per day.",
        "Information Security": "Report phishing within one hour. Passwords need 14 characters.",
    }
    ids = {}
    for title, content in docs.items():
        r = client.post("/api/documents", json={"collection_id": collection["id"], "title": title, "content": content})
        ids[title] = r.json()["id"]
    return ids


def test_index_all_then_documents_report_chunks(client, handbook):
    r = client.post("/api/index")
    assert r.status_code == 200
    body = r.json()
    assert sorted(body["documents"]) == sorted(handbook.values()) and body["chunks"] == 3
    assert body["model"] == "fake/hashing"
    doc = client.get(f"/api/documents/{handbook['Vacation and Leave']}").json()
    assert doc["chunk_count"] == 1
    # nothing left to do the second time
    assert client.post("/api/index").json()["documents"] == []


def test_chunks_endpoint(client, handbook):
    doc_id = handbook["Expense Reimbursement"]
    client.post(f"/api/documents/{doc_id}/index")
    chunks = client.get(f"/api/documents/{doc_id}/chunks").json()
    assert chunks[0]["chunk_index"] == 0 and chunks[0]["embedding_model"] == "fake/hashing"
    assert client.get("/api/documents/999/chunks").status_code == 404
    assert client.post("/api/documents/999/index").status_code == 404


@pytest.mark.parametrize("mode", ["vector", "keyword", "hybrid"])
def test_search_finds_the_right_document(client, handbook, mode):
    client.post("/api/index")
    r = client.get("/api/search", params={"q": "vacation days", "mode": mode, "k": 2})
    assert r.status_code == 200
    hits = r.json()["hits"]
    assert hits and hits[0]["title"] == "Vacation and Leave"


def test_changing_the_text_removes_stale_chunks(client, handbook):
    doc_id = handbook["Information Security"]
    client.post(f"/api/documents/{doc_id}/index")
    client.patch(f"/api/documents/{doc_id}", json={"content": "MFA is mandatory."})
    assert client.get(f"/api/documents/{doc_id}").json()["chunk_count"] == 0
    assert client.post("/api/index").json()["documents"] == sorted(handbook.values())


def test_search_validation(client):
    assert client.get("/api/search", params={"q": "x"}).status_code == 400          # too short
    assert client.get("/api/search", params={"q": "abc", "mode": "magic"}).status_code == 400
    assert client.get("/api/search", params={"q": "abc", "k": 50}).status_code == 400


def test_model_outage_returns_503(db_url):
    from fastapi.testclient import TestClient
    from app.main import create_app
    from app.rag.embeddings import OllamaEmbedder
    from app.rag.llm import FakeLLM
    broken = OllamaEmbedder(url="http://127.0.0.1:9")  # nothing listens on port 9
    with TestClient(create_app(db_url, embedder=broken, llm=FakeLLM())) as c:
        r = c.get("/api/search", params={"q": "vacation", "mode": "vector"})
    assert r.status_code == 503 and r.json()["error"]["code"] == "model_unavailable"
