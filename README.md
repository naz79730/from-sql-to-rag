# From SQL to RAG — Building an AI Document Assistant with PostgreSQL, pgvector and a Local LLM

[![tests](https://github.com/naz79730/from-sql-to-rag/actions/workflows/tests.yml/badge.svg)](https://github.com/naz79730/from-sql-to-rag/actions/workflows/tests.yml)
[![demo](https://github.com/naz79730/from-sql-to-rag/actions/workflows/keep-alive.yml/badge.svg)](doc/demo-status.md)

**Course:** IT Elective IV: Team Project (CYI5SE008-PDW) · 2026Z · Vistula University · Technical Presentation (advanced track, recording 2:07:26)  
**Topics:** A17 – Retrieval-Augmented Generation (RAG), combined with B04 – Relational Databases and SQL  
**Authors:** Sudenaz — student ID **79730** · Salih — student ID **79732**

> A tutorial-style presentation that starts from relational databases and SQL and ends with a working,
> tested RAG application that answers questions about your own documents — with citations — running
> entirely on a laptop, for free.

---

## Authors and contributions

| Student | Student ID | GitHub | Repository copy |
|---|---|---|---|
| Sudenaz | **79730** | [`naz79730`](https://github.com/naz79730) | <https://github.com/naz79730/from-sql-to-rag> |
| Salih | **79732** | [`vistula-team-project-79732`](https://github.com/vistula-team-project-79732) | <https://github.com/vistula-team-project-79732/from-sql-to-rag> (fork) |

**Sudenaz (79730)** — topic and plan of the tutorial; the demo application (database, API, RAG pipeline, web
interface), its tests and the free public deployment; slides, speaker notes and video production; presents
chapter 2 *Relational databases & SQL* and chapter 7 *Deployment, testing & troubleshooting*.
Git history: [commits by naz79730](https://github.com/naz79730/from-sql-to-rag/commits?author=naz79730).

**Salih (79732)** — presents chapter 1 *Why RAG?*, chapter 3 *Embeddings & vector search* and chapter 6
*Live demo*; the presenter avatars used in the video (illustrations made with Google Gemini from the authors'
photos); manual browser test of the live demo
([`doc/manual-test-scenario.md`](doc/manual-test-scenario.md#browser-test-on-the-live-demo-salih-2026-12-06));
four evaluation questions 17–20 in
[`eval/questions.json`](examples/document-assistant/eval/questions.json); his own repository copy.
Git history: [commits by vistula-team-project-79732](https://github.com/naz79730/from-sql-to-rag/commits?author=vistula-team-project-79732).

Shared chapters: 0 · Introduction, 4 · Architecture & design, 5 · Code walkthrough, 8 · Limits, summary & references.
AI assistance was used for code, slides and speaker notes, as the course allows (see chapter 8); every result
in this repository was produced by running the code.

## Links

| Material | Link |
|---|---|
| GitHub repository — Sudenaz (79730) | <https://github.com/naz79730/from-sql-to-rag> |
| GitHub repository — Salih (79732) | <https://github.com/vistula-team-project-79732/from-sql-to-rag> |
| **Live demo** | **<https://from-sql-to-rag.onrender.com>** — free tier: the first load after 15 min without visitors takes about a minute |
| **YouTube recording (unlisted, 2:07:26)** | **<https://youtu.be/fFSWn7Z_8VE>** |
| PowerPoint presentation (.pptx, with full speaker notes) | [presentation.pptx](presentation.pptx) · direct links: [Sudenaz's copy](https://github.com/naz79730/from-sql-to-rag/blob/main/presentation.pptx) · [Salih's copy](https://github.com/vistula-team-project-79732/from-sql-to-rag/blob/main/presentation.pptx) |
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
| 09:43 | 1 · Why RAG? — how LLMs work, their three limits, prompt vs fine-tuning vs RAG | Salih |
| 17:42 | 2 · Relational databases & SQL — keys, constraints, joins, aggregation, transactions, indexes, full-text search | Sudenaz |
| 33:44 | 3 · Embeddings & vector search — cosine similarity, chunking, pgvector, HNSW, hybrid search | Salih |
| 46:55 | 4 · Architecture & design — requirements, components, data model, indexing and answering flows, prompt and guardrails, API and error contract, pluggable models, trade-offs | Sudenaz & Salih |
| 1:09:24 | 5 · Code walkthrough — app factory, connection pool, validation, CRUD endpoints, safe dynamic SQL, error handlers, chunking, embeddings, retrieval, the RAG step, model fallback, web client, tests | Sudenaz & Salih |
| 1:31:06 | 6 · Live demo — 14 reproducible steps on the public URL: citations, paraphrases, refusal, adding a document, search lab, history, Swagger | Salih |
| 1:44:03 | 7 · Deployment, testing & troubleshooting — four levels of tests, retrieval and RAG evaluation, free deployment (render.yaml, Dockerfile), real problems and fixes, debugging retrieval vs generation | Sudenaz |
| 1:59:28 | 8 · Limits, summary & references — honest limits, when to use RAG, next steps, the whole journey, learning objectives revisited, transparency, references | Sudenaz & Salih |

The time per chapter follows the lecturer's suggested split for the 120-minute track: introduction 10, theory 30+, architecture 20, code and demo 35, deployment and testing 15, summary 10 minutes.

Total length: **2:07:26**. The timestamps are generated by the video renderer from the speaker notes; the same list is in the YouTube description, and [`presentation.srt`](presentation.srt) contains the English subtitles.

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

Requirements, design decisions and trade-offs are explained in chapter 4 of the presentation; limitations in
chapter 8. Diagrams and evidence: [`doc/architecture.png`](doc/architecture.png),
[`doc/database-schema.png`](doc/database-schema.png), [`doc/application-running.png`](doc/application-running.png),
[`doc/api-requests.png`](doc/api-requests.png), all diagrams in [`doc/diagrams/`](doc/diagrams/), every screen in
[`doc/screenshots/`](doc/screenshots/) and the demo steps in [`doc/demo/`](doc/demo/).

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
| Continuous integration (GitHub Actions, PostgreSQL 16 + pgvector service) | the same 37 tests on every push | [`.github/workflows/tests.yml`](.github/workflows/tests.yml) |
| Public demo kept available (daily database query + real hybrid search; weekly log) | checked every day | [`.github/workflows/keep-alive.yml`](.github/workflows/keep-alive.yml) · [`doc/demo-status.md`](doc/demo-status.md) |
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
* **Presenter avatars** are illustrations of the authors created by Salih with Google Gemini from their own photos;
  mouth and eye animation is driven by the narration audio.
* All tools used are free. The scripts that build the slides and render the video are in
  [`tools/presentation/`](tools/presentation/) (the presenter portraits are kept out of the repository as personal data).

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

## Licences of the software and models used

| Component | Licence |
|---|---|
| PostgreSQL | PostgreSQL Licence |
| pgvector | PostgreSQL Licence |
| FastAPI · Pydantic · Uvicorn | MIT · MIT · BSD-3-Clause |
| psycopg 3 | LGPL-3.0 |
| Ollama | MIT |
| llama3.2:3b (answers, local) | Llama 3.2 Community License |
| nomic-embed-text (embeddings, local) | Apache-2.0 |
| Google Gemini API (public demo) | Gemini API Terms of Service (free tier) |
| Kokoro-82M (narration) | Apache-2.0 |
| python-pptx · Playwright | MIT · Apache-2.0 |

The demo documents of "Lumen Labs" are fictional and were written for this project; no real personal or company
data is used.

## Submission checklist

- [x] Topic, authors, student IDs (79730, 79732) and individual contributions
- [x] Student IDs visible on the title slide, in the video (opening slide and presenter panel) and in this README
- [x] References and licences checked
- [x] Editable PowerPoint with complete speaker notes (all chapters, 0–8)
- [x] All chapters (0–8) written
- [x] Demo application part 1: database, CRUD API, automated and manual tests
- [x] Demo application parts 2–3: vector search, RAG with citations and refusals, evaluation
- [x] Demo application part 4: web interface
- [x] Screenshots of every view in `doc/screenshots/`
- [x] Free public deployment prepared (Dockerfile, `render.yaml`, guide in [`doc/deployment.md`](doc/deployment.md))
- [x] Public demo live: <https://from-sql-to-rag.onrender.com> (Render + Supabase + Gemini, all free tiers)
- [x] Architecture diagrams in [`doc/diagrams/`](doc/diagrams/) (8 PNG + Mermaid schema and sequence)
- [x] Full recording rendered: 2:07:26, chapters and subtitles ([`presentation.srt`](presentation.srt)); title and description in [`doc/youtube-description.md`](doc/youtube-description.md)
- [x] Recording uploaded to YouTube (unlisted): <https://youtu.be/fFSWn7Z_8VE>
- [x] Salih's fork: <https://github.com/vistula-team-project-79732/from-sql-to-rag> (sync again after the final commit)
- [ ] Each student submits the three links in Platon
