-- =====================================================================
-- Document Assistant — database schema (PostgreSQL 16 + pgvector)
--
--   collections 1 ──< N documents 1 ──< N chunks
--
-- * collections : a named group of documents ("Lumen Labs Handbook")
-- * documents   : the full text the user uploads
-- * chunks      : small passages of a document + their embedding vector
--                 (filled by the ingestion pipeline, used by RAG search)
--
-- The script is idempotent: running it twice does not fail or lose data.
-- =====================================================================

CREATE EXTENSION IF NOT EXISTS vector;          -- pgvector: the "vector" type

-- ---------------------------------------------------------------------
-- collections
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS collections (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name        TEXT        NOT NULL UNIQUE
                CHECK (length(btrim(name)) BETWEEN 1 AND 80),
    description TEXT        NOT NULL DEFAULT ''
                CHECK (length(description) <= 500),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------------
-- documents
--   ON DELETE RESTRICT: a collection that still has documents cannot be
--   deleted by accident — the API turns this into "409 Conflict".
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS documents (
    id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    collection_id BIGINT      NOT NULL
                  REFERENCES collections (id) ON DELETE RESTRICT,
    title         TEXT        NOT NULL
                  CHECK (length(btrim(title)) BETWEEN 1 AND 200),
    source        TEXT        CHECK (length(source) <= 500),
    content       TEXT        NOT NULL
                  CHECK (length(content) BETWEEN 1 AND 200000),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    -- keyword search (classic full-text search), kept up to date by PostgreSQL
    search        tsvector GENERATED ALWAYS AS (
                      setweight(to_tsvector('english', title), 'A') ||
                      setweight(to_tsvector('english', content), 'B')
                  ) STORED,
    UNIQUE (collection_id, title)
);

-- Foreign keys are NOT indexed automatically in PostgreSQL.
CREATE INDEX IF NOT EXISTS documents_collection_id_idx ON documents (collection_id);
CREATE INDEX IF NOT EXISTS documents_search_idx        ON documents USING gin (search);

-- updated_at is maintained by the database, not by application code.
CREATE OR REPLACE FUNCTION touch_updated_at() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    NEW.updated_at := now();
    RETURN NEW;
END $$;

DROP TRIGGER IF EXISTS documents_touch_updated_at ON documents;
CREATE TRIGGER documents_touch_updated_at
    BEFORE UPDATE ON documents
    FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

-- ---------------------------------------------------------------------
-- chunks
--   ON DELETE CASCADE: deleting a document deletes its passages too.
--   embedding is 768-dimensional (nomic-embed-text / Gemini embeddings).
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS chunks (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    document_id BIGINT NOT NULL REFERENCES documents (id) ON DELETE CASCADE,
    chunk_index INT    NOT NULL CHECK (chunk_index >= 0),
    content     TEXT   NOT NULL,
    embedding   vector(768),
    -- which model produced the vector: vectors of different models must never be compared
    embedding_model TEXT,
    -- keyword index of the passage, for hybrid (keyword + vector) search
    search      tsvector GENERATED ALWAYS AS (to_tsvector('english', content)) STORED,
    UNIQUE (document_id, chunk_index)
);
CREATE INDEX IF NOT EXISTS chunks_document_id_idx ON chunks (document_id);
CREATE INDEX IF NOT EXISTS chunks_search_idx      ON chunks USING gin (search);

-- Approximate nearest-neighbour index for cosine distance (operator <=>).
CREATE INDEX IF NOT EXISTS chunks_embedding_hnsw_idx
    ON chunks USING hnsw (embedding vector_cosine_ops);

-- ---------------------------------------------------------------------
-- questions + question_sources: history of the assistant
--
--   questions N ──< question_sources >── N chunks      (many-to-many)
--
-- Every answer remembers which passages were retrieved and which of them
-- the model actually cited. This is a junction table with extra columns.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS questions (
    id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    question      TEXT        NOT NULL CHECK (length(btrim(question)) BETWEEN 3 AND 500),
    collection_id BIGINT      REFERENCES collections (id) ON DELETE SET NULL,
    answer        TEXT        NOT NULL,
    refused       BOOLEAN     NOT NULL,           -- true = "I don't know based on the documents"
    llm_model     TEXT        NOT NULL,
    latency_ms    INT         NOT NULL CHECK (latency_ms >= 0),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS question_sources (
    question_id BIGINT  NOT NULL REFERENCES questions (id) ON DELETE CASCADE,
    rank        INT     NOT NULL CHECK (rank >= 1),  -- position in the prompt: [1], [2], ...
    -- the passage may be re-indexed later; the history keeps the document and the text
    chunk_id    BIGINT  REFERENCES chunks (id) ON DELETE SET NULL,
    document_id BIGINT  REFERENCES documents (id) ON DELETE SET NULL,
    title       TEXT    NOT NULL,
    excerpt     TEXT    NOT NULL,
    score       REAL    NOT NULL,             -- ranking score of the search mode
    similarity  REAL,                         -- cosine similarity (NULL for keyword search)
    cited       BOOLEAN NOT NULL,
    PRIMARY KEY (question_id, rank)
);
CREATE INDEX IF NOT EXISTS question_sources_document_id_idx ON question_sources (document_id);
