"""Test setup: a separate, empty test database for every test.

Uses TEST_DATABASE_URL if set; otherwise creates the database
`assistant_test` on the bundled local PostgreSQL server.
"""
import os

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg.conninfo import make_conninfo

from app.db import apply_sql_file, resolve_database_url
from app.main import create_app
from app.rag.embeddings import FakeEmbedder
from app.rag.llm import FakeLLM


@pytest.fixture(scope="session")
def db_url():
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        base = resolve_database_url()
        with psycopg.connect(base, autocommit=True) as conn:
            conn.execute("DROP DATABASE IF EXISTS assistant_test WITH (FORCE)")
            conn.execute("CREATE DATABASE assistant_test")
        url = make_conninfo(base, dbname="assistant_test")
    apply_sql_file(url, "001_schema.sql")
    return url


@pytest.fixture
def client(db_url):
    with psycopg.connect(db_url) as conn:  # start every test from empty tables
        conn.execute("TRUNCATE question_sources, questions, chunks, documents, collections RESTART IDENTITY CASCADE")
    with TestClient(create_app(db_url, embedder=FakeEmbedder(), llm=FakeLLM())) as c:
        yield c


@pytest.fixture
def collection(client):
    r = client.post("/api/collections", json={"name": "Handbook", "description": "test"})
    assert r.status_code == 201
    return r.json()


@pytest.fixture
def document(client, collection):
    r = client.post("/api/documents", json={
        "collection_id": collection["id"],
        "title": "Vacation and Leave",
        "source": "handbook/vacation.md",
        "content": "Full-time employees receive 26 days of paid vacation per year.",
    })
    assert r.status_code == 201
    return r.json()
