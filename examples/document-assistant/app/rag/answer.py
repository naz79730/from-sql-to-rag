"""The RAG step: retrieve → build the prompt → generate → check citations → store.

    question ──► search (top-k passages) ──► prompt with numbered passages
             ──► language model ──► answer with [1], [2] ──► citations + history
"""
from __future__ import annotations

import re
import time

from psycopg import Connection

from . import retrieval
from .embeddings import Embedder
from .llm import LLM, REFUSAL

SYSTEM_PROMPT = f"""You are a careful assistant that answers questions about a company's documents.

Rules:
1. Use ONLY the numbered passages provided by the user. Never use outside knowledge.
2. After every sentence that uses a passage, cite it with its number in square brackets, e.g. [1] or [2][3].
3. If the passages do not contain the answer, reply with exactly: {REFUSAL}
4. Answer in two or three short sentences. Quote numbers, dates and limits exactly as written."""


def build_prompt(question: str, passages: list[dict]) -> str:
    blocks = [f"[{i}] {p['title']}\n{p['content']}" for i, p in enumerate(passages, 1)]
    return "Passages:\n\n" + "\n\n".join(blocks) + f"\n\nQuestion: {question}"


CITATION = re.compile(r"\[(\d+)\]")


def is_refusal(answer: str) -> bool:
    return answer.lower().startswith(("i don't know", "i do not know", "i don’t know"))


def ask(db: Connection, embedder: Embedder, llm: LLM, question: str,
        k: int = 4, collection_id: int | None = None, mode: str = "hybrid") -> dict:
    started = time.perf_counter()
    passages = retrieval.search(db, embedder, question, mode=mode, k=k, collection_id=collection_id)

    if passages:
        answer = llm.generate(SYSTEM_PROMPT, build_prompt(question, passages))
    else:
        answer = REFUSAL  # nothing indexed / nothing found: no need to call the model

    refused = is_refusal(answer)
    if refused:
        answer = REFUSAL  # normalise ("I don't know based on the documents. However, ..." → refusal only)
    # Keep only citation numbers that really exist; a model may invent [7] with 4 passages.
    cited = sorted({int(n) for n in CITATION.findall(answer) if 1 <= int(n) <= len(passages)})
    if refused:
        cited = []
    latency_ms = int((time.perf_counter() - started) * 1000)

    qid = db.execute(
        """INSERT INTO questions (question, collection_id, answer, refused, llm_model, latency_ms)
           VALUES (%s, %s, %s, %s, %s, %s) RETURNING id""",
        (question, collection_id, answer, refused, getattr(llm, "last_model", llm.name), latency_ms),
    ).fetchone()["id"]
    with db.cursor() as cur:
        cur.executemany(
            """INSERT INTO question_sources
                   (question_id, rank, chunk_id, document_id, title, excerpt, score, similarity, cited)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            [(qid, i, p["chunk_id"], p["document_id"], p["title"], p["content"], float(p["score"]),
              p["similarity"], i in cited)
             for i, p in enumerate(passages, 1)],
        )
    db.commit()
    return get_question(db, qid)


def get_question(db: Connection, question_id: int) -> dict | None:
    q = db.execute(
        """SELECT id, question, collection_id, answer, refused, llm_model, latency_ms, created_at
           FROM questions WHERE id = %s""",
        (question_id,),
    ).fetchone()
    if q is None:
        return None
    q["sources"] = db.execute(
        """SELECT rank, chunk_id, document_id, title, excerpt, score, similarity, cited
           FROM question_sources WHERE question_id = %s ORDER BY rank""",
        (question_id,),
    ).fetchall()
    return q
