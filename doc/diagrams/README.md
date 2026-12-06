# Architecture diagrams

The PNG files are exported from the slides of `presentation.pptx` (chapters 1, 4 and 7), where every diagram is
built from editable PowerPoint shapes. The two diagrams below are also written as Mermaid, so GitHub renders them
as text that can be edited.

| File | Shows | Chapter |
|---|---|---|
| [`01-rag-overview.png`](01-rag-overview.png) | Retrieve → augment → generate | 1 |
| [`02-components.png`](02-components.png) | Clients, FastAPI application (routers, rag), PostgreSQL + pgvector, model provider | 4 |
| [`03-indexing-and-answering-flows.png`](03-indexing-and-answering-flows.png) | The write path (chunk, embed, store) and the read path (retrieve, prompt, generate, check, store) | 4 |
| [`04-database-schema.png`](04-database-schema.png) | Five tables and their delete rules (RESTRICT, CASCADE, SET NULL) | 4 |
| [`05-ask-sequence.png`](05-ask-sequence.png) | Sequence of one `POST /api/ask` request | 4 |
| [`06-local-vs-hosted.png`](06-local-vs-hosted.png) | The same code on a laptop and on Render + Supabase + Gemini | 4 |
| [`07-deployment.png`](07-deployment.png) | Free deployment in four steps | 7 |
| [`08-debugging-flow.png`](08-debugging-flow.png) | Debugging a wrong answer: retrieval, generation or faithfulness | 7 |

## Database schema (Mermaid)

```mermaid
erDiagram
    collections ||--o{ documents : "has (ON DELETE RESTRICT)"
    documents ||--o{ chunks : "split into (ON DELETE CASCADE)"
    questions ||--o{ question_sources : "cites (ON DELETE CASCADE)"
    chunks |o--o{ question_sources : "retrieved as (ON DELETE SET NULL)"
    documents |o--o{ question_sources : "from (ON DELETE SET NULL)"
    collections |o--o{ questions : "asked in (ON DELETE SET NULL)"

    collections { bigint id PK
                  text name UK
                  text description
                  timestamptz created_at }
    documents   { bigint id PK
                  bigint collection_id FK
                  text title
                  text source
                  text content
                  timestamptz updated_at
                  tsvector search }
    chunks      { bigint id PK
                  bigint document_id FK
                  int chunk_index
                  text content
                  vector embedding
                  text embedding_model
                  tsvector search }
    questions   { bigint id PK
                  text question
                  bigint collection_id FK
                  text answer
                  boolean refused
                  text llm_model
                  int latency_ms }
    question_sources { bigint question_id PK
                       int rank PK
                       bigint chunk_id FK
                       bigint document_id FK
                       text title
                       text excerpt
                       real score
                       real similarity
                       boolean cited }
```

## One question, step by step (Mermaid)

```mermaid
sequenceDiagram
    participant UI as Web UI
    participant API as FastAPI · ask()
    participant E as Embedder
    participant DB as PostgreSQL + pgvector
    participant LLM as Chat model
    UI->>API: POST /api/ask {question, k: 4, mode: hybrid}
    API->>E: embed_query(question)
    E-->>API: vector(768)
    API->>DB: HYBRID_SQL … LIMIT 4
    DB-->>API: 4 passages + titles + scores
    API->>LLM: system rules + numbered passages
    LLM-->>API: answer with [1], [2]
    API->>API: keep valid citations, detect refusal
    API->>DB: INSERT questions + question_sources, COMMIT
    API-->>UI: 201 Created + Location: /api/questions/{id}
```
