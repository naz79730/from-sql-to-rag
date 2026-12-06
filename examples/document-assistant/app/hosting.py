"""Everything a public, free-tier deployment needs on top of the local app.

* AUTO_INIT=1             create the schema, load the test data into an empty database and
                          index missing documents when the server starts (idempotent).
* RATE_LIMIT_PER_MINUTE   max. write/AI requests per client IP and minute (0 = off).
                          Protects the free AI quota of a public demo.
* MAX_DOCUMENTS           max. number of documents in the database (0 = no limit).
"""
from __future__ import annotations

import logging
import os
import time
from collections import defaultdict, deque

import psycopg
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .db import apply_sql_file
from .rag import retrieval
from .rag.embeddings import EmbeddingError

log = logging.getLogger("uvicorn.error")


def env_int(name: str, default: int = 0) -> int:
    try:
        return int(os.getenv(name, default))
    except ValueError:
        return default


# ------------------------------------------------------------------ start-up
def auto_init(app: FastAPI, conninfo: str) -> None:
    if os.getenv("AUTO_INIT", "0") != "1":
        return
    apply_sql_file(conninfo, "001_schema.sql")
    with psycopg.connect(conninfo) as conn:
        empty = conn.execute("SELECT NOT EXISTS (SELECT 1 FROM collections)").fetchone()[0]
    if empty:
        apply_sql_file(conninfo, "002_seed.sql")
        log.info("auto-init: test data loaded")
    with app.state.db.pool.connection() as db:
        try:
            ids = retrieval.documents_needing_index(db, app.state.embedder)
            for doc_id in ids:
                retrieval.index_document(db, app.state.embedder, doc_id)
                db.commit()
            log.info("auto-init: indexed %d document(s)", len(ids))
        except EmbeddingError as exc:  # the app still starts; documents can be indexed later
            log.warning("auto-init: indexing skipped: %s", exc)


# ------------------------------------------------------------------ limits
LIMITED = {("POST", "/api/ask"), ("POST", "/api/index"), ("POST", "/api/documents"),
           ("PUT", "/api/documents"), ("PATCH", "/api/documents"), ("POST", "/api/collections")}


def _limited(method: str, path: str) -> bool:
    if method == "POST" and path.endswith("/index"):
        return True
    base = "/" + "/".join(path.strip("/").split("/")[:2])  # /api/documents/5 → /api/documents
    return (method, base) in LIMITED


def install(app: FastAPI) -> None:
    per_minute = env_int("RATE_LIMIT_PER_MINUTE")
    max_docs = env_int("MAX_DOCUMENTS")
    hits: dict[str, deque] = defaultdict(deque)

    def error(status: int, code: str, message: str) -> JSONResponse:
        return JSONResponse({"error": {"status": status, "code": code, "message": message, "details": []}},
                            status_code=status)

    @app.middleware("http")
    async def limits(request: Request, call_next):
        if not _limited(request.method, request.url.path):
            return await call_next(request)
        if per_minute:
            ip = request.client.host if request.client else "unknown"
            now = time.monotonic()
            q = hits[ip]
            while q and now - q[0] > 60:
                q.popleft()
            if len(q) >= per_minute:
                resp = error(429, "rate_limited",
                             f"Too many requests: at most {per_minute} per minute. Please wait a moment.")
                resp.headers["Retry-After"] = "60"
                return resp
            q.append(now)
        if max_docs and request.method == "POST" and request.url.path == "/api/documents":
            with app.state.db.pool.connection() as db:
                n = db.execute("SELECT count(*) AS n FROM documents").fetchone()["n"]
            if n >= max_docs:
                return error(409, "limit_reached",
                             f"This public demo stores at most {max_docs} documents. Delete one first.")
        return await call_next(request)
