"""Chunking: split a document into passages small enough to embed and to quote.

Strategy (simple and explainable):
  1. split the text into paragraphs (blank lines), dropping Markdown headings
     but remembering the current heading as context;
  2. split paragraphs that are too long at sentence boundaries;
  3. pack consecutive pieces into chunks of at most `max_chars`;
  4. start each new chunk with the last sentence of the previous one
     (overlap), so a fact cut at a boundary is still found.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])")


@dataclass
class Chunk:
    index: int
    content: str


def _sentences(paragraph: str) -> list[str]:
    return [s.strip() for s in SENTENCE_END.split(paragraph) if s.strip()]


def _pieces(text: str, max_chars: int) -> list[str]:
    """Paragraphs, with over-long paragraphs cut into sentence groups."""
    pieces = []
    for para in re.split(r"\n\s*\n", text):
        para = " ".join(para.split())  # normalise whitespace
        if not para or para.startswith("#"):
            continue
        if len(para) <= max_chars:
            pieces.append(para)
            continue
        buf = ""
        for sent in _sentences(para):
            if buf and len(buf) + 1 + len(sent) > max_chars:
                pieces.append(buf)
                buf = sent
            else:
                buf = f"{buf} {sent}".strip()
        if buf:
            pieces.append(buf)
    return pieces


def chunk_text(text: str, max_chars: int = 700, overlap: bool = True) -> list[Chunk]:
    chunks: list[str] = []
    current = ""
    for piece in _pieces(text, max_chars):
        if current and len(current) + 2 + len(piece) > max_chars:
            chunks.append(current)
            tail = _sentences(current)[-1] if overlap else ""
            # only carry the tail over if it leaves room for the new piece
            current = f"{tail}\n\n{piece}" if tail and len(tail) + 2 + len(piece) <= max_chars else piece
        else:
            current = f"{current}\n\n{piece}" if current else piece
    if current:
        chunks.append(current)
    return [Chunk(i, c) for i, c in enumerate(chunks)]
