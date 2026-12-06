"""Embedding providers: turn text into 768-dimensional vectors.

    EMBEDDINGS_PROVIDER=ollama  local, free, private  (nomic-embed-text)
    EMBEDDINGS_PROVIDER=gemini  hosted free tier      (gemini-embedding-001, 768 dims)
    EMBEDDINGS_PROVIDER=fake    deterministic word hashing, for tests only

Documents and questions are embedded slightly differently ("asymmetric"
retrieval): both models are told whether the text is a passage to be found
or a query that searches.
"""
from __future__ import annotations

import hashlib
import math
import os
import re
from typing import Protocol

import httpx

DIM = 768


class EmbeddingError(RuntimeError):
    """The embedding service is unreachable or returned an error."""


class Embedder(Protocol):
    name: str

    def embed_documents(self, texts: list[str]) -> list[list[float]]: ...
    def embed_query(self, text: str) -> list[float]: ...


class OllamaEmbedder:
    def __init__(self, url: str | None = None, model: str | None = None):
        self.url = (url or os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")).rstrip("/")
        self.model = model or os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
        self.name = f"ollama/{self.model}"

    def _embed(self, texts: list[str]) -> list[list[float]]:
        try:
            r = httpx.post(f"{self.url}/api/embed", json={"model": self.model, "input": texts}, timeout=120)
            r.raise_for_status()
        except httpx.HTTPError as exc:
            raise EmbeddingError(f"Ollama embedding failed: {exc}") from exc
        return r.json()["embeddings"]

    # nomic-embed-text expects these task prefixes
    def embed_documents(self, texts):
        return self._embed([f"search_document: {t}" for t in texts])

    def embed_query(self, text):
        return self._embed([f"search_query: {text}"])[0]


class GeminiEmbedder:
    BASE = "https://generativelanguage.googleapis.com/v1beta/models"

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "")
        if not self.api_key:
            raise EmbeddingError("GEMINI_API_KEY is not set.")
        self.model = model or os.getenv("GEMINI_EMBED_MODEL", "gemini-embedding-001")
        self.name = f"gemini/{self.model}@{DIM}"

    def _embed(self, texts: list[str], task: str) -> list[list[float]]:
        out = []
        for start in range(0, len(texts), 100):  # API limit: 100 texts per batch
            batch = texts[start:start + 100]
            body = {"requests": [{
                "model": f"models/{self.model}",
                "content": {"parts": [{"text": t}]},
                "taskType": task,
                "outputDimensionality": DIM,
            } for t in batch]}
            try:
                r = httpx.post(f"{self.BASE}/{self.model}:batchEmbedContents", json=body,
                               headers={"x-goog-api-key": self.api_key}, timeout=60)
                r.raise_for_status()
            except httpx.HTTPError as exc:
                raise EmbeddingError(f"Gemini embedding failed: {exc}") from exc
            out += [_normalise(e["values"]) for e in r.json()["embeddings"]]
        return out

    def embed_documents(self, texts):
        return self._embed(texts, "RETRIEVAL_DOCUMENT")

    def embed_query(self, text):
        return self._embed([text], "RETRIEVAL_QUERY")[0]


class FakeEmbedder:
    """Bag-of-words hashing: texts sharing words get similar vectors. Tests only."""
    name = "fake/hashing"

    def _vec(self, text: str) -> list[float]:
        v = [0.0] * DIM
        for word in re.findall(r"[a-z0-9]+", text.lower()):
            word = word[:5]  # crude stemming: receipt ≈ receipts
            h = int(hashlib.md5(word.encode()).hexdigest(), 16)
            v[h % DIM] += 1.0
        return _normalise(v)

    def embed_documents(self, texts):
        return [self._vec(t) for t in texts]

    def embed_query(self, text):
        return self._vec(text)


def _normalise(v: list[float]) -> list[float]:
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def to_pgvector(v: list[float]) -> str:
    """Python list → pgvector text literal '[0.1,0.2,...]'."""
    return "[" + ",".join(f"{x:.7g}" for x in v) + "]"


def from_env() -> Embedder:
    provider = os.getenv("EMBEDDINGS_PROVIDER", "ollama").lower()
    return {"ollama": OllamaEmbedder, "gemini": GeminiEmbedder, "fake": FakeEmbedder}[provider]()
