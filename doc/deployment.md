# Deployment — a free public demo

The same code runs in two configurations; only environment variables differ.

| | Local (development, video) | Public demo |
|---|---|---|
| Web app + API | `uvicorn` on the laptop | **Render** free web service (Docker) |
| Database | PostgreSQL 16 + pgvector via `pgserver` | **Supabase** free project (PostgreSQL + pgvector) |
| Embeddings | Ollama `nomic-embed-text` | **Google Gemini API** `gemini-embedding-001` (768 dimensions) |
| Answers | Ollama `llama3.2:3b` | **Google Gemini API** `gemini-3.5-flash-lite` |
| Cost | free | free tiers, no credit card |

```mermaid
flowchart LR
    U[Browser] -->|HTTPS| R[Render · free web service<br/>FastAPI + web interface]
    R -->|SQL over TLS| S[(Supabase<br/>PostgreSQL + pgvector)]
    R -->|HTTPS| G[Google Gemini API<br/>embeddings + answers]
```

## Why this setup

* **No server to maintain, no cost.** All three services have free tiers that need no payment details.
* **The local language model cannot be hosted for free** — a free web service has 512 MB of memory, a 3B model
  needs about 3 GB. The code therefore supports a hosted model behind the same interface
  ([`app/rag/llm.py`](../examples/document-assistant/app/rag/llm.py), [`embeddings.py`](../examples/document-assistant/app/rag/embeddings.py)).
* **Vectors of different models are never mixed.** Every chunk stores the name of its embedding model; the hosted
  database is indexed with Gemini embeddings automatically on the first start.

## Free-tier limitations (stated honestly)

* Render spins a free service down after **15 minutes without traffic**; the next request wakes it up in about
  one minute. The first page load after a pause is therefore slow. ([Render docs](https://render.com/docs/free))
* Render's file system is temporary — that is why all data lives in Supabase, not in the container.
* Supabase pauses a free project after **7 days of low activity**; it can be resumed from the dashboard.
  ([Supabase docs](https://supabase.com/docs/guides/platform/free-project-pausing))
* The Gemini free tier has per-minute and per-day request limits. The app protects them with
  `RATE_LIMIT_PER_MINUTE=20` per visitor (HTTP 429 with a clear message) and `MAX_DOCUMENTS=100`.

## Step by step

### 1 · Gemini API key (2 minutes)

1. Open <https://aistudio.google.com> and sign in with a Google account.
2. Click **Get API key → Create API key**. Copy the key. Do not share it and never commit it.

### 2 · Supabase database (5 minutes)

1. Create a free account at <https://supabase.com> and a **New project**
   (region: *Central EU (Frankfurt)*; choose a strong database password and keep it).
2. When the project is ready, click **Connect** and copy the **Session pooler** connection string
   (it works over IPv4, which Render needs). Replace `[YOUR-PASSWORD]` with the database password.
   It looks like: `postgresql://postgres.<project>:<password>@aws-0-eu-central-1.pooler.supabase.com:5432/postgres`
3. Nothing else to do: on its first start the app creates the `vector` extension, the tables and the test data.

### 3 · GitHub repository

The repository must be public so that Render (and the lecturer) can read it. Push this folder to
`https://github.com/<github-username>/from-sql-to-rag`.

### 4 · Render web service (5 minutes + build)

1. Create a free account at <https://render.com> (sign in with GitHub).
2. **New → Blueprint**, select the repository. Render reads [`render.yaml`](../render.yaml).
3. Fill in the three secrets when asked:
   `DATABASE_URL` (step 2), `GEMINI_API_KEY` (step 1), `REPO_URL` (the GitHub link).
4. **Apply**. The first build takes a few minutes. The app is then live at
   `https://from-sql-to-rag.onrender.com` (or the name Render shows).

### 5 · Verify

```bash
curl https://<your-service>.onrender.com/api/health        # postgres + pgvector versions, model names
API_URL=https://<your-service>.onrender.com python -m scripts.evaluate_rag
```

Open the web app, ask one of the example questions, open **Search lab**, and check that **Documents** shows every
document as indexed.

## Configuration reference

| Variable | Local default | Public demo | Meaning |
|---|---|---|---|
| `DATABASE_URL` | *(empty → pgserver)* | Supabase session pooler URL | PostgreSQL with pgvector |
| `EMBEDDINGS_PROVIDER` | `ollama` | `gemini` | `ollama` · `gemini` · `fake` |
| `LLM_PROVIDER` | `ollama` | `gemini` | `ollama` · `gemini` · `fake` |
| `GEMINI_API_KEY` | — | secret | Google AI Studio key |
| `GEMINI_EMBED_MODEL` / `GEMINI_CHAT_MODELS` | — | `gemini-embedding-001` / `gemini-3.5-flash-lite,gemini-3.1-flash-lite,gemini-flash-lite-latest` | answer models in order of preference; on a quota error (429) or overload (503) the next one is used |
| `AUTO_INIT` | `0` | `1` | create schema, load test data into an empty DB, index missing documents |
| `RATE_LIMIT_PER_MINUTE` | `0` (off) | `20` | AI and write requests per visitor per minute |
| `MAX_DOCUMENTS` | `0` (off) | `100` | cap on stored documents |
| `REPO_URL` | — | GitHub link | shown in the web app and in `/docs` |
| `CORS_ORIGINS` | `http://localhost:8000` | not needed | only if the web page is hosted on another domain |

## Security checklist

- [x] No secrets in the repository (`.env` is git-ignored; Render stores secrets encrypted).
- [x] Database connection over TLS (Supabase enforces it).
- [x] Container runs as an unprivileged user.
- [x] All SQL is parameterised; input is validated (Pydantic + database constraints).
- [x] Rate limit and document cap protect the free quotas.
- [ ] Public write access is intentional for the demo (anyone can add test documents). A real deployment would add
      authentication — discussed in the presentation as a limitation.

## Keeping the demo available (until the final grade and beyond)

The lecturer requires the demo to stay online from the submission until the final grade is awarded.
[`.github/workflows/keep-alive.yml`](../.github/workflows/keep-alive.yml) runs every day on GitHub Actions:

| Risk on the free tiers | What the workflow does |
|---|---|
| Supabase pauses a free project after 7 days without activity | queries the database every day through `/api/health` and `/api/stats` |
| Render sleeps after 15 minutes | the same request wakes the service, so a visitor rarely waits |
| A model is retired or the API key stops working | runs a real hybrid search (Gemini embedding + pgvector); a failed run e-mails the repository owner |
| GitHub disables scheduled workflows after 60 days without repository activity | commits the weekly result to [`doc/demo-status.md`](demo-status.md) |

The chat model list ends with `gemini-flash-lite-latest`, an alias that Google keeps pointing at a current model.
If the workflow ever fails: open the Render logs, check the key in Google AI Studio, and if Supabase shows the
project as paused, press **Restore**. The application re-creates nothing it doesn't need: the data stays in
Supabase.
