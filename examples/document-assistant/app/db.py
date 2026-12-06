"""Database access: one connection pool, plain SQL, no ORM.

We deliberately write SQL by hand so every query shown in the presentation is
exactly the query the application runs.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Iterator

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

APP_DIR = Path(__file__).resolve().parents[1]
SQL_DIR = APP_DIR / "sql"


def resolve_database_url() -> str:
    """DATABASE_URL from the environment, or a bundled local PostgreSQL server.

    The fallback uses `pgserver`, which ships PostgreSQL 16 + pgvector as a
    Python package, so the demo runs on a laptop without installing anything.
    """
    url = os.getenv("DATABASE_URL", "").strip()
    if url:
        return url
    try:
        import pgserver
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("Set DATABASE_URL or `pip install pgserver`.") from exc
    data_dir = os.getenv("PGSERVER_DATA", str(APP_DIR / ".pgdata"))
    return pgserver.get_server(data_dir, cleanup_mode=None).get_uri()


def apply_sql_file(conninfo: str, filename: str) -> None:
    """Run one of the files in sql/ (schema or seed) in a single transaction."""
    sql = (SQL_DIR / filename).read_text(encoding="utf-8")
    with psycopg.connect(conninfo, prepare_threshold=None) as conn:
        conn.execute(sql)


class Database:
    def __init__(self, conninfo: str):
        self.pool = ConnectionPool(
            conninfo,
            min_size=1,
            max_size=5,
            # rows come back as dicts; no server-side prepared statements, so the app also
            # works behind connection poolers such as Supabase's (PgBouncer / Supavisor)
            kwargs={"row_factory": dict_row, "prepare_threshold": None},
            open=False,
        )

    def open(self) -> None:
        self.pool.open(wait=True)

    def close(self) -> None:
        self.pool.close()

    def connection(self) -> Iterator[psycopg.Connection]:
        """FastAPI dependency: one transaction per request.

        Leaving the `with` block commits; an exception rolls back.
        """
        with self.pool.connection() as conn:
            yield conn
