# Keyword search vs. vector search vs. hybrid search

Recorded on 6 December 2026 with the test data from `sql/002_seed.sql` (8 documents → 16 chunks),
embedding model `nomic-embed-text` (768 dimensions) running locally in Ollama, PostgreSQL 16.2 +
pgvector 0.6.2. Indexing all 16 chunks took **under one second** on an Apple M1 (8 GB).

Reproduce:

```bash
python -m scripts.init_db --reset --seed
uvicorn app.main:app --port 8000          # second terminal
curl -X POST http://localhost:8000/api/index
python -m scripts.compare_search
```

The questions are deliberately phrased **with different words than the documents** — the way real users ask.

| Question | Expected | Keyword (ts_rank) | Vector (cosine similarity) | Hybrid (RRF) |
|---|---|---|---|---|
| How much time off do I get? | Vacation and Leave | — *(no result)* | ✅ Vacation and Leave (0.789) | ✅ Vacation and Leave (0.0164) |
| Can I get my money back for a train ticket? | Expense Reimbursement | — *(no result)* | ✅ Expense Reimbursement (0.588) | ✅ Expense Reimbursement (0.0164) |
| I clicked a suspicious link in an email. What now? | Information Security Basics | — *(no result)* | ✅ Information Security Basics (0.633) | ✅ Information Security Basics (0.0164) |
| What happens on my first day? | Onboarding Checklist | — *(no result)* | ✅ Onboarding Checklist (0.601) | ✅ Onboarding Checklist (0.0164) |
| Can I work from home? | Remote Work Policy | ✅ Remote Work Policy (3.32e-05) | ✅ Remote Work Policy (0.741) | ✅ Remote Work Policy (0.0328) |
| How do I make my queries faster? | Indexes and EXPLAIN | ❌ Vector Search with pgvector (0.00882) | ❌ Vector Search with pgvector (0.659) | ❌ Vector Search with pgvector (0.0328) |
| What does the arrow operator <=> compute? | Vector Search with pgvector | — *(no result)* | ❌ Indexes and EXPLAIN (0.588) | ❌ Indexes and EXPLAIN (0.0164) |
| Who is responsible for paying the bill for my laptop repair? | *not in the documents* | — *(no result)* | ⚠️ Remote Work Policy (0.593) | ⚠️ Remote Work Policy (0.0164) |

| | Keyword | Vector | Hybrid |
|---|---|---|---|
| Correct document ranked 1st (hit@1) | 1/7 | 5/7 | 5/7 |
| Correct document in the top 3 (hit@3) | 1/7 | 7/7 | 7/7 |

## What this shows

* **Keyword search fails on paraphrases.** "time off" never appears in the text ("vacation" does), so full-text
  search returns nothing for 6 of 7 questions — even though every answer is in the documents.
* **Vector search finds meaning.** It ranks the right document first 5 times out of 7, and the right document is
  always within the top 3 (7/7). Since the RAG step passes the top 3 passages to the language model, every
  question can be answered.
* **The two mistakes are instructive.** "make my queries faster" lands on the pgvector note (which talks about
  making search *fast*) before the note on indexes; the question about the `<=>` operator is ranked below the
  index note because a symbol carries little meaning for an embedding model. Both are found at rank 2–3.
* **Search always returns something.** The last question is not covered by any document, yet the nearest passage
  still has a similarity of 0.59. Retrieval alone cannot say "I don't know" — this is why the RAG prompt must
  instruct the model to refuse when the passages do not contain the answer (next part).
* **Hybrid search (RRF)** combines both lists. With this small data set it matches vector search; it helps most
  when questions contain exact names, codes or numbers that embeddings blur.
