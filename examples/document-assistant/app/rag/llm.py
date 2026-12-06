"""Language model providers: system prompt + user prompt → answer text.

    LLM_PROVIDER=ollama  local, free, private  (llama3.2:3b)
    LLM_PROVIDER=gemini  hosted free tier      (gemini-3.5-flash-lite)
    LLM_PROVIDER=fake    rule-based, for tests only
"""
from __future__ import annotations

import os
import re
import time
from typing import Protocol

import httpx

from .embeddings import EmbeddingError


class ModelError(EmbeddingError):
    """The language model is unreachable or returned an error (→ 503)."""


class LLM(Protocol):
    name: str

    def generate(self, system: str, prompt: str) -> str: ...


class OllamaLLM:
    def __init__(self, url: str | None = None, model: str | None = None):
        self.url = (url or os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")).rstrip("/")
        self.model = model or os.getenv("OLLAMA_CHAT_MODEL", "llama3.2:3b")
        self.name = f"ollama/{self.model}"

    def generate(self, system: str, prompt: str) -> str:
        body = {
            "model": self.model,
            "stream": False,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            # low temperature: we want faithful answers, not creative ones
            "options": {"temperature": 0.1, "num_ctx": 4096},
        }
        try:
            r = httpx.post(f"{self.url}/api/chat", json=body, timeout=180)
            r.raise_for_status()
        except httpx.HTTPError as exc:
            raise ModelError(f"Ollama generation failed: {exc}") from exc
        return r.json()["message"]["content"].strip()


class GeminiLLM:
    BASE = "https://generativelanguage.googleapis.com/v1beta/models"

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "")
        if not self.api_key:
            raise ModelError("GEMINI_API_KEY is not set.")
        self.model = model or os.getenv("GEMINI_CHAT_MODEL", "gemini-3.5-flash-lite")
        self.name = f"gemini/{self.model}"

    def generate(self, system: str, prompt: str) -> str:
        body = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.1, "maxOutputTokens": 512},
        }
        # The free tier sometimes answers 503 "high demand" or 429: wait briefly and retry once.
        for attempt in range(2):
            try:
                r = httpx.post(f"{self.BASE}/{self.model}:generateContent", json=body,
                               headers={"x-goog-api-key": self.api_key}, timeout=45)
                if r.status_code in (429, 503) and attempt == 0:
                    time.sleep(2)
                    continue
                r.raise_for_status()
                parts = r.json()["candidates"][0]["content"]["parts"]
                break
            except (httpx.HTTPError, KeyError, IndexError) as exc:
                if attempt == 0 and isinstance(exc, httpx.TimeoutException):
                    continue
                raise ModelError(f"Gemini generation failed: {exc}") from exc
        return "".join(p.get("text", "") for p in parts).strip()


class FakeLLM:
    """Answers with the first passage that shares a word with the question. Tests only."""
    name = "fake/rules"

    def generate(self, system: str, prompt: str) -> str:
        passages, _, question = prompt.rpartition("Question:")
        stop = {"what", "does", "with", "from", "have", "that", "this", "when", "which", "about", "many", "much"}
        words = set(re.findall(r"[a-z]{4,}", question.lower())) - stop
        for n, passage in re.findall(r"^\[(\d+)\][^\n]*\n(.+?)(?=^\[\d+\]|\Z)", passages, re.S | re.M):
            if words & set(re.findall(r"[a-z]{4,}", passage.lower())):
                return f"According to the documents: {passage.split('.')[0].strip()}. [{n}]"
        return REFUSAL


REFUSAL = "I don't know based on the documents."


def from_env() -> LLM:
    provider = os.getenv("LLM_PROVIDER", "ollama").lower()
    return {"ollama": OllamaLLM, "gemini": GeminiLLM, "fake": FakeLLM}[provider]()
