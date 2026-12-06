"""One error format for the whole API.

Every error response looks like this:

    {"error": {"status": 404, "code": "not_found",
               "message": "Document 42 does not exist.", "details": []}}

so a client can always read error.code and error.message.
"""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from psycopg import errors as pg
from starlette.exceptions import HTTPException as StarletteHTTPException

from .rag.embeddings import EmbeddingError


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, details: list | None = None):
        self.status, self.code, self.message, self.details = status, code, message, details or []


def not_found(kind: str, id_: int) -> ApiError:
    return ApiError(404, "not_found", f"{kind} {id_} does not exist.")


def _body(status: int, code: str, message: str, details: list | None = None) -> dict:
    return {"error": {"status": status, "code": code, "message": message, "details": details or []}}


def install(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def _api_error(_: Request, exc: ApiError):
        return JSONResponse(_body(exc.status, exc.code, exc.message, exc.details), status_code=exc.status)

    @app.exception_handler(RequestValidationError)
    async def _validation(_: Request, exc: RequestValidationError):
        # FastAPI's default is 422; our API contract uses 400 for invalid input.
        details = [
            {"field": ".".join(str(p) for p in e["loc"] if p != "body"), "problem": e["msg"]}
            for e in exc.errors()
        ]
        return JSONResponse(
            _body(400, "validation_error", "The request contains invalid data.", details), status_code=400
        )

    @app.exception_handler(StarletteHTTPException)
    async def _http(_: Request, exc: StarletteHTTPException):
        code = {404: "not_found", 405: "method_not_allowed"}.get(exc.status_code, "http_error")
        return JSONResponse(_body(exc.status_code, code, str(exc.detail)), status_code=exc.status_code)

    @app.exception_handler(EmbeddingError)
    async def _embedding(_: Request, exc: EmbeddingError):
        return JSONResponse(_body(503, "model_unavailable", str(exc)), status_code=503)

    # Safety net: constraint violations that slipped past the API checks.
    @app.exception_handler(pg.UniqueViolation)
    async def _unique(_: Request, exc: pg.UniqueViolation):
        return JSONResponse(_body(409, "conflict", "A record with the same unique value already exists."), 409)

    @app.exception_handler(pg.ForeignKeyViolation)
    async def _fk(_: Request, exc: pg.ForeignKeyViolation):
        return JSONResponse(_body(409, "conflict", "The record is still referenced by other records."), 409)

    @app.exception_handler(pg.CheckViolation)
    async def _check(_: Request, exc: pg.CheckViolation):
        return JSONResponse(_body(400, "validation_error", "A database constraint rejected the data."), 400)
