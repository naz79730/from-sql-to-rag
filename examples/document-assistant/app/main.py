"""Document Assistant — FastAPI application.

Run locally:
    python -m scripts.init_db --seed      # create tables + test data
    uvicorn app.main:app --reload         # http://localhost:8000/docs
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles

from . import errors, hosting
from .db import Database, resolve_database_url
from .rag import llm as llm_mod
from .rag.embeddings import Embedder, from_env
from .routers import ask, collections, documents, search, system


def create_app(database_url: str | None = None, embedder: Embedder | None = None,
               llm: llm_mod.LLM | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        conninfo = database_url or resolve_database_url()
        app.state.db = Database(conninfo)
        app.state.db.open()
        app.state.embedder = embedder or from_env()
        app.state.llm = llm or llm_mod.from_env()
        hosting.auto_init(app, conninfo)
        yield
        app.state.db.close()

    app = FastAPI(
        title="Document Assistant API",
        version="1.0.0",
        description="From SQL to RAG — documents in PostgreSQL, semantic search with pgvector, answers with citations.",
        lifespan=lifespan,
        docs_url=None,  # replaced below by the Paper-styled version
    )
    origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:8000").split(",") if o.strip()]
    app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"])
    errors.install(app)
    hosting.install(app)
    app.include_router(system.router)
    app.include_router(collections.router)
    app.include_router(documents.router)
    app.include_router(search.router)
    app.include_router(ask.router)

    # The generated OpenAPI document lists FastAPI's default 422 for invalid input; our contract
    # (app/errors.py) answers 400 with {"error": {...}}. Document what the API really returns.
    def openapi_with_our_errors() -> dict:
        if app.openapi_schema:
            return app.openapi_schema
        from fastapi.openapi.utils import get_openapi
        schema = get_openapi(title=app.title, version=app.version, description=app.description, routes=app.routes)
        error = {"description": "Invalid input: {\"error\": {\"status\": 400, \"code\": \"validation_error\", "
                                "\"message\": …, \"details\": [{\"field\", \"problem\"}]}}"}
        for path in schema.get("paths", {}).values():
            for op in path.values():
                responses = op.get("responses", {})
                if responses.pop("422", None) is not None:
                    responses["400"] = error
        schema.get("components", {}).get("schemas", {}).pop("HTTPValidationError", None)
        schema.get("components", {}).get("schemas", {}).pop("ValidationError", None)
        app.openapi_schema = schema
        return schema

    app.openapi = openapi_with_our_errors

    static = Path(__file__).parent / "static"
    app.mount("/static", StaticFiles(directory=static), name="static")

    @app.get("/docs", include_in_schema=False)
    def docs() -> HTMLResponse:
        html = get_swagger_ui_html(
            openapi_url=app.openapi_url,
            title="Document Assistant API",
            swagger_ui_parameters={"defaultModelsExpandDepth": 0, "syntaxHighlight.theme": "monokai",
                                   "displayRequestDuration": True},
        ).body.decode()
        bar = (
            '<div class="paper-bar"><div class="dot"></div><b>Document Assistant</b>'
            "<span>From SQL to RAG · Sudenaz 79730 &amp; Salih 79732</span>"
            f'<a href="{os.getenv("REPO_URL", "https://github.com/")}">GitHub repository</a></div>'
        )
        html = html.replace("</head>", '<link rel="stylesheet" href="/static/swagger-paper.css"></head>')
        html = html.replace('<div id="swagger-ui">', bar + '<div id="swagger-ui">')
        return HTMLResponse(html)

    @app.get("/config.js", include_in_schema=False)
    def config_js() -> Response:
        # Front-end settings from the environment (same origin → apiBase stays empty).
        import json
        cfg = {"apiBase": "", "repoUrl": os.getenv("REPO_URL", "")}
        return Response(f"window.APP_CONFIG = {json.dumps(cfg)};", media_type="application/javascript")

    @app.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(static / "index.html")

    return app


app = create_app()
