"""/api/ask — answer a question from the documents, with citations; /api/questions — history."""
from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, Depends, Query, Request, Response, status
from psycopg import Connection
from pydantic import Field

from ..errors import ApiError, not_found
from ..rag import answer
from ..schemas import Strict
from .collections import conn
from .search import embedder

router = APIRouter(prefix="/api", tags=["ask"])


class AskRequest(Strict):
    question: str = Field(min_length=3, max_length=500)
    collection_id: Optional[int] = Field(default=None, gt=0)
    k: int = Field(default=4, ge=1, le=8, description="How many passages are given to the model")
    mode: Literal["hybrid", "vector", "keyword"] = "hybrid"


def llm(request: Request):
    return request.app.state.llm


@router.post("/ask", status_code=status.HTTP_201_CREATED)
def ask(body: AskRequest, response: Response, db: Connection = Depends(conn),
        emb=Depends(embedder), model=Depends(llm)):
    """Retrieve passages, let the model answer with citations, store the answer (201 + Location)."""
    question = body.question.strip()
    if len(question) < 3:
        raise ApiError(400, "validation_error", "The question is too short.",
                       [{"field": "question", "problem": "at least 3 characters"}])
    if body.collection_id and db.execute(
            "SELECT 1 FROM collections WHERE id = %s", (body.collection_id,)).fetchone() is None:
        raise ApiError(400, "validation_error", f"collection_id {body.collection_id} does not exist.",
                       [{"field": "collection_id", "problem": "unknown collection"}])
    result = answer.ask(db, emb, model, question, k=body.k, collection_id=body.collection_id, mode=body.mode)
    response.headers["Location"] = f"/api/questions/{result['id']}"
    return result


@router.get("/questions")
def list_questions(limit: int = Query(20, ge=1, le=100), db: Connection = Depends(conn)):
    """Latest questions with the number of cited sources (LEFT JOIN + FILTER)."""
    return db.execute(
        """SELECT q.id, q.question, q.answer, q.refused, q.llm_model, q.latency_ms, q.created_at,
                  count(s.rank) FILTER (WHERE s.cited)::int AS cited_sources
           FROM questions q
           LEFT JOIN question_sources s ON s.question_id = q.id
           GROUP BY q.id
           ORDER BY q.created_at DESC, q.id DESC
           LIMIT %s""",
        (limit,),
    ).fetchall()


@router.get("/questions/{question_id}")
def get_question(question_id: int, db: Connection = Depends(conn)):
    q = answer.get_question(db, question_id)
    if q is None:
        raise not_found("Question", question_id)
    return q


@router.delete("/questions/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_question(question_id: int, db: Connection = Depends(conn)):
    if db.execute("DELETE FROM questions WHERE id = %s RETURNING id", (question_id,)).fetchone() is None:
        raise not_found("Question", question_id)
    db.commit()  # its sources go too (ON DELETE CASCADE)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
