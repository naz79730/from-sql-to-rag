"""Unit tests for the chunker (no database needed)."""
from app.rag.chunking import chunk_text


def test_short_text_is_one_chunk_and_headings_are_dropped():
    chunks = chunk_text("# Title\n\nFirst paragraph.\n\nSecond paragraph.")
    assert len(chunks) == 1
    assert chunks[0].content == "First paragraph.\n\nSecond paragraph."


def test_chunks_respect_the_size_limit_and_keep_order():
    text = "\n\n".join(f"Paragraph {i}. " + "Some words here. " * 12 for i in range(10))
    chunks = chunk_text(text, max_chars=400)
    assert len(chunks) > 3
    assert all(len(c.content) <= 400 for c in chunks)
    assert [c.index for c in chunks] == list(range(len(chunks)))
    assert chunks[0].content.startswith("Paragraph 0.")


def test_consecutive_chunks_overlap_by_one_sentence():
    text = "\n\n".join(f"Topic {i} starts here. It has details. Last sentence {i}." for i in range(8))
    chunks = chunk_text(text, max_chars=120)
    for prev, nxt in zip(chunks, chunks[1:]):
        last_sentence = prev.content.split(". ")[-1].split("\n")[-1]
        assert nxt.content.startswith(last_sentence)


def test_long_paragraph_is_split_at_sentence_boundaries():
    para = " ".join(f"Sentence number {i} is here." for i in range(60))
    chunks = chunk_text(para, max_chars=300, overlap=False)
    assert all(c.content.endswith(".") for c in chunks)
    assert "".join(c.content.replace(" ", "") for c in chunks) == para.replace(" ", "")
