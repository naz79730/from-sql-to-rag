# Document Assistant — demo application

**Live demo:** <https://from-sql-to-rag.onrender.com> · API documentation: <https://from-sql-to-rag.onrender.com/docs>

The application built in the presentation *From SQL to RAG*. This folder grows part by part:

| Part | Content | Status |
|---|---|---|
| 1 | PostgreSQL schema, test data, practical SQL, CRUD REST API, automated + manual tests | ✅ done |
| 2 | Chunking, embeddings, keyword / vector / hybrid search with pgvector | ✅ done |
| 3 | RAG: `/api/ask` with citations and refusals, question history, evaluation | ✅ done |
| 4 | Web interface (same Paper design as the slides) | ✅ done |
| 5 | Free public deployment (Render + Supabase + Gemini), rate limits, auto-init | ✅ live at <https://from-sql-to-rag.onrender.com> — see [`doc/deployment.md`](../../doc/deployment.md) |

## Run it (about 2 minutes)

Requirements: Python 3.11+ and [Ollama](https://ollama.com) with two free models:
`ollama pull nomic-embed-text` (embeddings, 274 MB) and `ollama pull llama3.2:3b` (answers, 2 GB).
Runs on a laptop with 8 GB RAM. A local PostgreSQL 16 server with pgvector is started automatically by the
[`pgserver`](https://github.com/orm011/pgserver) package — nothing else to install.

```bash
cd examples/document-assistant
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt                    # runtime + tests + local PostgreSQL

python -m scripts.init_db --seed     # create tables + load test data
uvicorn app.main:app --reload        # web app on http://localhost:8000, API docs on /docs
curl -X POST localhost:8000/api/index   # split documents into chunks + embed them
curl -X POST localhost:8000/api/ask -H 'Content-Type: application/json' \
     -d '{"question": "How much time off do I get per year?"}'
pytest -v                            # automated tests (separate test database, no model needed)
```

**Using your own PostgreSQL instead** (Docker, Postgres.app, Supabase…): the server must have the
`vector` extension available. Set `DATABASE_URL` before running the commands above:

```bash
docker compose up -d
export DATABASE_URL=postgresql://assistant:assistant@localhost:5432/assistant
```

On Windows `pgserver` is not available — use Docker Compose as shown.

## Project structure

```text
document-assistant/
├── app/
│   ├── main.py            # FastAPI app: routers, CORS, error handlers
│   ├── db.py              # connection pool, plain SQL, local server fallback
│   ├── schemas.py         # request/response models = the API contract
│   ├── errors.py          # one JSON error format for every error
│   ├── hosting.py         # auto-init, rate limit, document cap for the public demo
│   ├── routers/
│   │   ├── collections.py # /api/collections
│   │   ├── documents.py   # /api/documents
│   │   ├── search.py      # /api/index, /api/search, /api/documents/{id}/chunks
│   │   ├── ask.py         # /api/ask, /api/questions
│   │   └── system.py      # /api/health, /api/stats
│   ├── rag/
│   │   ├── chunking.py    # document → passages (paragraphs, sentence overlap)
│   │   ├── embeddings.py  # Ollama / Gemini / fake embedding providers
│   │   ├── retrieval.py   # indexing + keyword, vector and hybrid (RRF) SQL
│   │   ├── llm.py         # Ollama / Gemini / fake language models
│   │   └── answer.py      # prompt, generation, citation check, history
│   └── static/            # web interface: index.html, app.js, app.css, theme.css (Paper palette)
├── sql/
│   ├── 001_schema.sql     # tables, constraints, indexes, trigger
│   ├── 002_seed.sql       # test data (fictional company "Lumen Labs" + our notes)
│   └── 003_practical_queries.sql   # the SQL examples from chapter 2
├── scripts/
│   ├── init_db.py         # apply schema / seed / reset
│   ├── run_sql.py         # run a .sql file and print every result
│   ├── compare_search.py  # keyword vs vector vs hybrid on paraphrased questions
│   └── evaluate_rag.py    # answers, citations and refusals on eval/questions.json
├── eval/questions.json    # 16 evaluation questions (12 answerable, 4 not)
├── tests/                 # pytest: CRUD life cycle and all error cases
├── Dockerfile             # production image (Render or any container host)
├── docker-compose.yml     # optional PostgreSQL 16 + pgvector in Docker
└── .env.example           # configuration variables (no secrets in the repo)
```

## Web interface

Open <http://localhost:8000>. Plain HTML, CSS and JavaScript (no build step), styled with the same "Paper" design
tokens as the slides and the video ([`app/static/theme.css`](app/static/theme.css)).

| View | What it shows |
|---|---|
| **Ask** | Chat-style questions; answers with clickable citations `[1]`; the Sources panel shows every retrieved passage, whether it was cited and its cosine similarity; refusals are highlighted |
| **Documents** | Collections and documents (create, edit, delete, paging, keyword filter), index status per document, API validation messages shown next to the form fields |
| **Search lab** | One query, three retrieval methods side by side: keyword, vector, hybrid |
| **History** | Every stored question with result, cited sources, latency and model |

![Answer with citations](../../doc/screenshots/02-ask-answer-with-citations.png)

All screenshots in [`doc/screenshots/`](../../doc/screenshots/) are real output, captured by
[`tools/capture_screenshots.py`](../../tools/capture_screenshots.py).

## Database

```mermaid
erDiagram
    collections ||--o{ documents : contains
    documents   ||--o{ chunks    : "is split into"
    questions   ||--o{ question_sources : cites
    chunks      |o--o{ question_sources : "is used in"
    collections {
        bigint id PK
        text name UK
        text description
        timestamptz created_at
    }
    documents {
        bigint id PK
        bigint collection_id FK
        text title
        text source
        text content
        timestamptz created_at
        timestamptz updated_at
        tsvector search
    }
    chunks {
        bigint id PK
        bigint document_id FK
        int chunk_index
        text content
        vector_768 embedding
        text embedding_model
    }
    questions {
        bigint id PK
        text question
        text answer
        boolean refused
        text llm_model
        int latency_ms
    }
    question_sources {
        bigint question_id PK
        int rank PK
        bigint chunk_id FK
        real score
        boolean cited
    }
```

* `collections 1 → N documents` with `ON DELETE RESTRICT`: a collection with documents cannot be deleted.
* `documents 1 → N chunks` with `ON DELETE CASCADE`: deleting a document deletes its passages.
* `questions N ↔ M chunks` through the junction table `question_sources`, which also stores the rank, the score
  and whether the model cited the passage. `ON DELETE SET NULL` keeps the history when a passage is re-indexed.
* `UNIQUE (collection_id, title)`, `CHECK` constraints on lengths, `updated_at` maintained by a trigger.
* Indexes: foreign key `documents(collection_id)`, GIN for full-text search, HNSW for vector search.

The output of every query in `sql/003_practical_queries.sql` is recorded in
[`doc/sql-output/`](../../doc/sql-output/).

## API contract

Base URL: `http://localhost:8000`. All bodies are JSON. Interactive documentation: `/docs`.

| Method | Path | Success | Errors |
|---|---|---|---|
| GET | `/api/health` | 200 | — |
| GET | `/api/stats` | 200 | — |
| GET | `/api/collections` | 200 | — |
| POST | `/api/collections` | 201 + `Location` | 400 invalid, 409 name taken |
| GET | `/api/collections/{id}` | 200 | 404 |
| PATCH | `/api/collections/{id}` | 200 | 400, 404, 409 |
| DELETE | `/api/collections/{id}` | 204 | 404, 409 still has documents |
| GET | `/api/documents?collection_id=&q=&limit=&offset=` | 200 | 400 invalid parameter |
| POST | `/api/documents` | 201 + `Location` | 400 invalid / unknown collection, 409 duplicate title |
| GET | `/api/documents/{id}` | 200 | 404 |
| PUT | `/api/documents/{id}` | 200 | 400, 404, 409 |
| PATCH | `/api/documents/{id}` | 200 | 400, 404, 409 |
| DELETE | `/api/documents/{id}` | 204 | 404 |
| POST | `/api/documents/{id}/index` | 200 | 404, 503 model unavailable |
| POST | `/api/index?collection_id=` | 200 | 503 |
| GET | `/api/documents/{id}/chunks` | 200 | 404 |
| GET | `/api/search?q=&mode=hybrid\|vector\|keyword&k=&collection_id=` | 200 | 400, 503 |
| POST | `/api/ask` | 201 + `Location` | 400 invalid / unknown collection, 503 model unavailable |
| GET | `/api/questions?limit=` | 200 | 400 |
| GET | `/api/questions/{id}` | 200 | 404 |
| DELETE | `/api/questions/{id}` | 204 | 404 |

**Create a document**

```http
POST /api/documents
Content-Type: application/json

{"collection_id": 1, "title": "Parking Rules", "source": "handbook/parking.md",
 "content": "Employees can book one of 12 parking places ..."}
```

```http
HTTP/1.1 201 Created
Location: /api/documents/9

{"id": 9, "collection_id": 1, "collection_name": "Lumen Labs Handbook", "title": "Parking Rules",
 "source": "handbook/parking.md", "chars": 107, "created_at": "...", "updated_at": "...", "content": "..."}
```

**Every error has the same shape**

```json
{"error": {"status": 400, "code": "validation_error", "message": "The request contains invalid data.",
           "details": [{"field": "title", "problem": "String should have at least 1 character"}]}}
```

Validation rules: `name` 1–80 characters, `title` 1–200, `content` 1–200 000, `source` and `description`
at most 500; surrounding spaces are removed; unknown fields are rejected; `limit` 1–100.

## Tests

* **Automated:** `pytest -v` — 37 tests: the full CRUD life cycle, persistence in PostgreSQL, paging, every
  error case (400, 404, 409, 503), the chunker, indexing, stale-chunk removal, all three search modes, answers
  with citations, refusals, invented citation numbers the question history, the web interface and the deployment helpers (auto-init, rate limit, document cap). Tests use a deterministic fake
  embedder and a rule-based fake model, so they need no AI model and run in about one second.
* **RAG evaluation:** `python -m scripts.evaluate_rag` with the real models — 12/12 correct answers with the
  correct citation, 4/4 correct refusals, median 1.4 s per question on an M1 laptop:
  [`doc/rag-evaluation.md`](../../doc/rag-evaluation.md). Recorded output:
  [`doc/sql-output/pytest.out.txt`](../../doc/sql-output/pytest.out.txt).
* **Manual:** a 13-step `curl` scenario with the recorded responses:
  [`doc/manual-test-scenario.md`](../../doc/manual-test-scenario.md).

## Search quality

Keyword search finds 1 of 7 paraphrased questions; vector search ranks the right document first for 5 of 7
and within the top 3 for 7 of 7. Full table and discussion:
[`doc/search-comparison.md`](../../doc/search-comparison.md).

Changing a document's title or text deletes its chunks (they no longer match the text); `POST /api/index`
re-indexes every document that is missing chunks for the current embedding model. Each chunk stores the name of
the model that produced its vector, so vectors of different models are never compared.

## How an answer is produced

1. The question is embedded and the 4 best passages are found with hybrid search (one SQL query).
2. The passages are numbered `[1]…[4]` and put into the prompt together with strict rules: use only the
   passages, cite them, and answer exactly *"I don't know based on the documents."* otherwise
   ([`app/rag/answer.py`](app/rag/answer.py)).
3. The model answers; citation numbers that do not exist are dropped; refusals are normalised.
4. The question, the answer and every passage (cited or not) are stored, so each answer can be audited later.

## Security notes

* All SQL values are sent as query parameters (`%s`), never pasted into the SQL text, so SQL injection is
  not possible. Column names in `UPDATE` statements come from the Pydantic model, never from user input.
* No secrets in the repository: configuration comes from environment variables (`.env` is git-ignored).
* The test data is fictional; no personal data is stored.
* Prompt injection: document text is placed inside numbered passages and the model is told to use them only as
  information. A malicious document can still try to steer a small model — only upload documents you trust.
