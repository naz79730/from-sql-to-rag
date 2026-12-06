"""Run a .sql file statement by statement and print every result as a table.

    python -m scripts.run_sql sql/003_practical_queries.sql

Used to produce the query outputs shown in the presentation.
"""
import re
import sys
from pathlib import Path

import psycopg

from app.db import resolve_database_url


def statements(sql: str):
    buf, comments = [], []
    for line in sql.splitlines():
        stripped = line.strip()
        if not buf and stripped.startswith("--"):
            comments.append(line)
            continue
        if not stripped:
            continue
        buf.append(line)
        if re.sub(r"--.*$", "", stripped).rstrip().endswith(";"):
            yield "\n".join(comments), "\n".join(buf)
            buf, comments = [], []


def table(cur) -> str:
    cols = [d.name for d in cur.description]
    rows = [[("" if v is None else str(v)) for v in r] for r in cur.fetchall()]
    widths = [max([len(c)] + [len(r[i]) for r in rows]) for i, c in enumerate(cols)]
    fmt = lambda vals: " | ".join(v.ljust(w) for v, w in zip(vals, widths))
    out = [fmt(cols), "-+-".join("-" * w for w in widths)] + [fmt(r) for r in rows]
    out.append(f"({len(rows)} row{'s' if len(rows) != 1 else ''})")
    return "\n".join(out)


def main(path: str) -> None:
    with psycopg.connect(resolve_database_url(), autocommit=True) as conn:
        for comments, stmt in statements(Path(path).read_text(encoding="utf-8")):
            if comments.strip():
                print(comments)
            print(stmt)
            cur = conn.execute(stmt)
            print(table(cur) if cur.description else cur.statusmessage)
            print()


if __name__ == "__main__":
    main(sys.argv[1])
