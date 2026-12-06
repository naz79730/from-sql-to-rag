"""Create the schema (and optionally load test data).

    python -m scripts.init_db            # tables, indexes, trigger
    python -m scripts.init_db --seed     # + test data
    python -m scripts.init_db --reset --seed   # drop everything first (local only!)
"""
import argparse

import psycopg

from app.db import apply_sql_file, resolve_database_url


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", action="store_true", help="load sql/002_seed.sql")
    ap.add_argument("--reset", action="store_true", help="drop all tables first")
    args = ap.parse_args()

    url = resolve_database_url()
    if args.reset:
        with psycopg.connect(url) as conn:
            conn.execute("DROP TABLE IF EXISTS question_sources, questions, chunks, documents, collections CASCADE")
        print("dropped tables")
    apply_sql_file(url, "001_schema.sql")
    print("schema ready")
    if args.seed:
        apply_sql_file(url, "002_seed.sql")
        print("test data loaded")
    with psycopg.connect(url) as conn:
        for t in ("collections", "documents", "chunks", "questions"):
            print(f"  {t:<12} {conn.execute(f'SELECT count(*) FROM {t}').fetchone()[0]:>4} rows")


if __name__ == "__main__":
    main()
