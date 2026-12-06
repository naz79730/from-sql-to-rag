"""Public-deployment helpers: auto-init, rate limit, document cap, front-end config."""
import psycopg
from fastapi.testclient import TestClient

from app.main import create_app
from app.rag.embeddings import FakeEmbedder
from app.rag.llm import FakeLLM


def make(db_url):
    return TestClient(create_app(db_url, embedder=FakeEmbedder(), llm=FakeLLM()))


def test_auto_init_seeds_and_indexes_an_empty_database(client, db_url, monkeypatch):
    monkeypatch.setenv("AUTO_INIT", "1")
    with make(db_url) as c:
        stats = c.get("/api/stats").json()["collections"]
    assert {s["name"] for s in stats} == {"Lumen Labs Handbook", "Database Notes"}
    assert all(s["documents"] > 0 and s["embedded_chunks"] > 0 for s in stats)
    # second start: nothing duplicated
    with make(db_url) as c:
        assert sum(s["documents"] for s in c.get("/api/stats").json()["collections"]) == 8


def test_rate_limit_returns_429(client, collection, db_url, monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_PER_MINUTE", "2")
    with make(db_url) as c:
        codes = [c.post("/api/ask", json={"question": "vacation days?"}).status_code for _ in range(3)]
        assert codes == [201, 201, 429]
        r = c.post("/api/ask", json={"question": "vacation days?"})
        assert r.json()["error"]["code"] == "rate_limited" and r.headers["retry-after"] == "60"
        assert c.get("/api/documents").status_code == 200  # reading is never limited


def test_document_cap(client, collection, db_url, monkeypatch):
    monkeypatch.setenv("MAX_DOCUMENTS", "1")
    with make(db_url) as c:
        body = {"collection_id": collection["id"], "title": "A", "content": "a"}
        assert c.post("/api/documents", json=body).status_code == 201
        r = c.post("/api/documents", json={**body, "title": "B"})
        assert r.status_code == 409 and r.json()["error"]["code"] == "limit_reached"


def test_front_end_config_comes_from_environment(client, monkeypatch):
    monkeypatch.setenv("REPO_URL", "https://github.com/example/from-sql-to-rag")
    r = client.get("/config.js")
    assert r.status_code == 200 and "https://github.com/example/from-sql-to-rag" in r.text
