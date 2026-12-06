# From SQL to RAG — Building an AI Document Assistant with PostgreSQL, pgvector and a Local LLM

**Course:** IT Elective IV: Team Project (CYI5SE008-PDW) · 2026Z · Vistula University · Technical Presentation (advanced track, ~120 min)
**Topics:** A17 – Retrieval-Augmented Generation (RAG), combined with B04 – Relational Databases and SQL

> A tutorial-style presentation that starts from relational databases and SQL and ends with a working,
> tested RAG application that answers questions about your own documents — with citations — running
> entirely on a laptop, for free.

---

## Authors and contributions

| Student | Student ID | GitHub | Presents in the video |
|---|---|---|---|
| Sudenaz | 79730 | [`naz79730`](https://github.com/naz79730) | 2 · Relational databases & SQL, 7 · Deployment, testing & troubleshooting |
| Salih | 79732 | [`vistula-team-project-79732`](https://github.com/vistula-team-project-79732) | 1 · Why RAG?, 3 · Embeddings & vector search, 6 · Live demo |

Shared chapters: 0 · Introduction, 4 · Architecture & design, 5 · Code walkthrough, 8 · Limits, summary & references.
Who did what in the repository is visible in its Git history.

## Links

| Material | Link |
|---|---|
| GitHub repository | <https://github.com/naz79730/from-sql-to-rag> |
| **Live demo** | **<https://from-sql-to-rag.onrender.com>** — free tier: the first load after 15 min without visitors takes about a minute |
| YouTube recording (unlisted) | `https://www.youtube.com/watch?v=<VIDEO_ID>` |
| PowerPoint presentation (.pptx, with full speaker notes) | [presentation.pptx](presentation.pptx) |
| PDF copy (optional) | [presentation.pdf](presentation.pdf) |
| Subtitles (.srt) | [presentation.srt](presentation.srt) |

## Learning objectives

After this tutorial, the viewer can:

1. **Model data relationally** — tables, primary/foreign keys, 1:N and N:M relationships, joins and transactions.
2. **Write practical SQL** — CRUD, aggregation, indexes and reading query plans with `EXPLAIN`.
3. **Explain embeddings** — how meaning becomes a vector and how vectors are compared (cosine distance).
4. **Search by meaning in PostgreSQL** — pgvector types, distance operators and HNSW indexes.
5. **Build a RAG pipeline** — chunking, retrieval, prompt construction, citations and refusals.
6. **Test and evaluate it** — automated tests, retrieval metrics and failure cases.

## Contents and timestamps

| Time | Chapter | Presenter |
|---|---|---|
| 00:00 | 0 · Introduction — what we build, learning objectives, audience and prerequisites, roadmap, the running example, tech stack, how to follow along | Sudenaz & Salih |
| _tbd_ | 1 · Why RAG? — how LLMs work, their three limits, prompt vs fine-tuning vs RAG | Salih |
| _tbd_ | 2 · Relational databases & SQL — keys, constraints, joins, aggregation, transactions, indexes, full-text search | Sudenaz |
| _tbd_ | 3 · Embeddings & vector search — cosine similarity, chunking, pgvector, HNSW, hybrid search | Salih |
| _tbd_ | 4 · Architecture & design — requirements, components, data model, indexing and answering flows, prompt and guardrails, API and error contract, pluggable models, trade-offs | Sudenaz & Salih |
| _tbd_ | 5 · Code walkthrough — app factory, connection pool, validation, CRUD endpoints, safe dynamic SQL, error handlers, chunking, embeddings, retrieval, the RAG step, model fallback, web client, tests | Sudenaz & Salih |
| _tbd_ | 6 · Live demo — 14 reproducible steps on the public URL: citations, paraphrases, refusal, adding a document, search lab, history, Swagger | Salih |
| _tbd_ | 7 · Deployment, testing & troubleshooting — four levels of tests, retrieval and RAG evaluation, free deployment (render.yaml, Dockerfile), real problems and fixes, debugging retrieval vs generation | Sudenaz |
| _tbd_ | 8 · Limits, summary & references — honest limits, when to use RAG, next steps, the whole journey, learning objectives revisited, transparency, references | Sudenaz & Salih |

The time per chapter follows the lecturer's suggested split for the 120-minute track: introduction 10, theory 30+, architecture 20, code and demo 35, deployment and testing 15, summary 10 minutes.

_Timestamps are generated automatically when the video is rendered and will be completed for the final recording._

## Application overview

**Document Assistant** lets a user add documents (Markdown or plain text), ask questions in natural language,
and receive answers that are grounded in retrieved passages, with numbered citations to the exact passage. When
the documents do not contain the answer, the assistant says so instead of guessing.

```mermaid
flowchart LR
    UI[Web client<br/>HTML · CSS · JS] -->|REST / JSON| API[FastAPI backend]
    API --> ING[Indexing<br/>chunk · embed]
    API --> RET[Retrieval<br/>keyword · vector · hybrid SQL]
    RET --> GEN[Answer<br/>prompt · citations · refusal]
    ING --> DB[(PostgreSQL<br/>+ pgvector)]
    RET --> DB
    GEN --> DB
    ING --> M[Model provider<br/>Ollama locally · Gemini online]
    GEN --> M
```

![Document Assistant — answer with citations](doc/screenshots/02-ask-answer-with-citations.png)

Requirements, design decisions and trade-offs are explained in chapter 4 of the presentation; the diagrams are in
[`doc/diagrams/`](doc/diagrams/), limitations in chapter 8.

## Prerequisites and setup

| Component | Version | Notes |
|---|---|---|
| Python | 3.11+ | backend and tests |
| PostgreSQL 16 + pgvector | 16.x / 0.6+ | started automatically by `pgserver`; or Docker Compose / any hosted PostgreSQL |
| Ollama | recent | local models: `llama3.2:3b`, `nomic-embed-text` |
| RAM | 8 GB | tested on an Apple M1 with 8 GB |

Exact build, run and test commands for the demo application are in
[`examples/document-assistant/README.md`](examples/document-assistant/README.md).

## API and database

The database schema, relationships, the API contract with example requests, responses and error cases are
documented in [`examples/document-assistant/README.md`](examples/document-assistant/README.md). The SQL used in
the presentation is in [`sql/`](examples/document-assistant/sql/), with recorded output in
[`doc/sql-output/`](doc/sql-output/). Manual test scenario: [`doc/manual-test-scenario.md`](doc/manual-test-scenario.md).

## Verification and deployment

| What | Result | Details |
|---|---|---|
| Automated tests (pytest, real PostgreSQL + pgvector, fake models) | 37 passed in under 2 s | [`doc/sql-output/pytest.out.txt`](doc/sql-output/pytest.out.txt) |
| Manual API scenario (curl) | 13/13 steps as expected | [`doc/manual-test-scenario.md`](doc/manual-test-scenario.md) |
| Search comparison (keyword · vector · hybrid) | correct document in top 3: 1/7 · 7/7 · 7/7 | [`doc/search-comparison.md`](doc/search-comparison.md) |
| RAG evaluation on the live demo (20 questions) | 15/15 answered and cited correctly, 5/5 refused | [`doc/rag-evaluation.md`](doc/rag-evaluation.md) |
| Live demo scenario (14 steps, browser) | reproducible with `python tools/capture_demo.py` | [`doc/demo/`](doc/demo/) |
| Free public deployment | Render + Supabase + Gemini | [`doc/deployment.md`](doc/deployment.md) |

Screenshots of every view are in [`doc/screenshots/`](doc/screenshots/); the demo steps of chapter 6 are in
[`doc/demo/`](doc/demo/). The demo script adds a document, uses it and deletes it again, so the public data always
returns to its seed state.

## How the presentation and video were produced

* **Slides** are generated as a native, editable PowerPoint file by Python scripts (`python-pptx`), so every
  shape and text box can be edited in PowerPoint.
* **Speaker notes are the narration script.** The video is rendered directly from the notes in
  `presentation.pptx`, so the notes and the recording always match.
* **Narration** uses AI voices from the open-source [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) TTS
  model, running locally (Sudenaz: `af_heart`, Salih: `am_michael`). Turkish names are pronounced with explicit
  phonemes.
* **Presenter avatars** are illustrations of the authors created with Google Gemini from their own photos;
  mouth and eye animation is driven by the narration audio.
* All tools used are free. The video tooling is included in [`tools/`](tools/).

## References

1. Lewis, P. et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.* NeurIPS 2020. https://arxiv.org/abs/2005.11401
2. Gao, Y. et al. (2023). *Retrieval-Augmented Generation for Large Language Models: A Survey.* https://arxiv.org/abs/2312.10997
3. Ji, Z. et al. (2023). *Survey of Hallucination in Natural Language Generation.* ACM Computing Surveys 55(12). https://doi.org/10.1145/3571730
4. Malkov, Y. A. & Yashunin, D. A. (2020). *Efficient and Robust Approximate Nearest Neighbor Search Using Hierarchical Navigable Small World Graphs.* IEEE TPAMI 42(4). https://arxiv.org/abs/1603.09320
5. Cormack, G. V., Clarke, C. L. A. & Büttcher, S. (2009). *Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods.* SIGIR 2009. https://doi.org/10.1145/1571941.1572114
6. Nussbaum, Z. et al. (2024). *Nomic Embed: Training a Reproducible Long Context Text Embedder.* https://arxiv.org/abs/2402.01613
7. Manning, C. D., Raghavan, P. & Schütze, H. (2008). *Introduction to Information Retrieval.* Cambridge University Press. https://nlp.stanford.edu/IR-book/
8. PostgreSQL Global Development Group. *PostgreSQL 16 Documentation.* https://www.postgresql.org/docs/16/
9. pgvector — Open-source vector similarity search for Postgres. https://github.com/pgvector/pgvector
10. FastAPI documentation. https://fastapi.tiangolo.com · psycopg 3 documentation. https://www.psycopg.org/psycopg3/docs/
11. Ollama — Run large language models locally. https://ollama.com · Gemini API documentation. https://ai.google.dev/gemini-api/docs
12. Render documentation. https://render.com/docs · Supabase documentation. https://supabase.com/docs
13. Kokoro-82M text-to-speech model. https://huggingface.co/hexgrad/Kokoro-82M

## Submission checklist

- [x] Topic, authors, student IDs and individual contributions
- [x] Editable PowerPoint with complete speaker notes (all chapters, 0–8)
- [x] All chapters (0–8) written
- [x] Demo application part 1: database, CRUD API, automated and manual tests
- [x] Demo application parts 2–3: vector search, RAG with citations and refusals, evaluation
- [x] Demo application part 4: web interface
- [x] Screenshots of every view in `doc/screenshots/`
- [x] Free public deployment prepared (Dockerfile, `render.yaml`, guide in [`doc/deployment.md`](doc/deployment.md))
- [x] Public demo live: <https://from-sql-to-rag.onrender.com> (Render + Supabase + Gemini, all free tiers)
- [x] Architecture diagrams in [`doc/diagrams/`](doc/diagrams/) (8 PNG + Mermaid schema and sequence)
- [ ] Full recording (≥ 120 min) uploaded to YouTube (unlisted) and linked above
- [x] Salih's fork: <https://github.com/vistula-team-project-79732/from-sql-to-rag> (sync again after the final commit)
- [ ] Each student submits the three links in Platon
