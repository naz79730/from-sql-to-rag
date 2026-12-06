"""Request and response models (the API contract).

Validation happens twice on purpose:
  1. here, in Pydantic, to give the user a clear 400 message, and
  2. in PostgreSQL (NOT NULL, CHECK, UNIQUE, FOREIGN KEY), so no other
     program can ever store invalid data.
"""
from __future__ import annotations

from datetime import datetime
from typing import Annotated, Optional

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Description = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]
Source = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]
Content = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200_000)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")  # unknown fields → 400


# ---------- collections ----------
class CollectionCreate(Strict):
    name: Name
    description: Description = ""


class CollectionUpdate(Strict):
    name: Optional[Name] = None
    description: Optional[Description] = None


class Collection(BaseModel):
    id: int
    name: str
    description: str
    document_count: int
    created_at: datetime


# ---------- documents ----------
class DocumentCreate(Strict):
    collection_id: int = Field(gt=0)
    title: Title
    source: Optional[Source] = None
    content: Content


class DocumentUpdate(Strict):
    """PATCH: every field optional, only the given fields change."""
    collection_id: Optional[int] = Field(default=None, gt=0)
    title: Optional[Title] = None
    source: Optional[Source] = None
    content: Optional[Content] = None


class DocumentSummary(BaseModel):
    id: int
    collection_id: int
    collection_name: str
    title: str
    source: Optional[str]
    chars: int
    chunk_count: int = 0          # 0 = not indexed yet
    created_at: datetime
    updated_at: datetime


class Document(DocumentSummary):
    content: str


class DocumentPage(BaseModel):
    items: list[DocumentSummary]
    total: int
    limit: int
    offset: int


# ---------- retrieval ----------
class Chunk(BaseModel):
    id: int
    chunk_index: int
    content: str
    chars: int
    embedding_model: Optional[str]


class SearchHit(BaseModel):
    chunk_id: int
    document_id: int
    title: str
    collection: str
    chunk_index: int
    content: str
    score: float
    similarity: Optional[float] = None


class SearchResult(BaseModel):
    query: str
    mode: str
    model: str
    hits: list[SearchHit]


class IndexResult(BaseModel):
    model: str
    documents: list[int]
    chunks: int
