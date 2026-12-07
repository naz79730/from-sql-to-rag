"""Chapter 5 · Code walkthrough (Sudenaz & Salih).

Every snippet is copied from examples/document-assistant (shortened only where marked with …).
"""
from layouts import *

G = T["green"]
B = T["blue"]
A = T["amber"]
R = T["red"]
V = T["violet"]


def divider(d):
    sl = section(d, 5, "Code walkthrough",
                 "From the app factory to the last test: the real source code, file by file.", "both", 20)
    notes(sl, """SALIH: Chapter five: the code walkthrough. In chapter four we designed the system. Now we open the repository and read the real source code, in the order a request travels through it: start-up, database access, validation, the routers, the RAG modules, the web interface and finally the tests.

SUDENAZ: Every snippet on these slides is copied from our repository, sometimes shortened. If you have cloned it, open the files next to the video. And because the lecturer may ask any of us to explain or change this code, we will both walk through it.""")


def repo_tour(d):
    sl = d.slide()
    header(d, sl, "Repository tour", "examples/document-assistant — about 1,400 lines of Python, 450 of JavaScript.", G)
    tree = """examples/document-assistant/
├── app/
│   ├── main.py          app factory, routes, /docs
│   ├── db.py            connection pool
│   ├── schemas.py       request/response models
│   ├── errors.py        one error format
│   ├── hosting.py       auto-init, rate limit
│   ├── routers/         collections · documents
│   │                    search · ask · system
│   ├── rag/             chunking · embeddings
│   │                    retrieval · answer · llm
│   └── static/          index.html · app.js · css
├── sql/                 001 schema · 002 seed · 003 queries
├── scripts/             init_db · evaluate_rag · …
├── tests/               37 tests, pytest
├── eval/questions.json  20 evaluation questions
└── Dockerfile · docker-compose.yml · .env.example"""
    code_panel(sl, 0.7, 2.2, 7.3, 3.95, tree, size=10.5, label="tree", lang="txt", spacing=1.02)
    rows = [("routers/", "448"), ("rag/", "510"), ("main · db · schemas · errors · hosting", "441"),
            ("static/app.js", "451"), ("sql/ (3 files)", "348"), ("tests/ (6 files)", "460")]
    result_table(sl, 8.3, 2.2, 4.33, ["part", "lines"], rows, widths=[3.2, 1.0], size=10.5, num_cols=("lines",),
                 row_h=0.4, label="SIZE (wc -l)")
    text(sl, 8.3, 5.65, 4.33, 0.5, "Small on purpose: you can read all of it in an afternoon.", 12, T["muted"],
         spacing=1.1)
    key_idea(sl, "Folders mirror the architecture: routers = API, rag = AI pipeline, sql = data model.", y=6.3, color=G)
    notes(sl, """SUDENAZ: Let's start with a tour of the repository. The application lives in examples slash document assistant. The app folder contains the Python code. Main dot py creates the application. Db, schemas, errors and hosting are small modules for the database pool, the request models, the error format and the public-demo features.

SUDENAZ: The folders mirror the architecture from chapter four. Routers is the REST API, one file per resource. Rag is the AI pipeline: chunking, embeddings, retrieval, the answer step and the language model clients. Static is the web interface. The sql folder holds the schema, the test data and the practical queries from chapter two. Scripts contains the command-line tools, tests has thirty-seven automated tests, and eval holds our twenty evaluation questions.

SALIH: On the right you see how small it is: about four hundred fifty lines for the routers, five hundred for the RAG pipeline, four hundred forty for the core modules, and four hundred fifty lines of JavaScript. That's on purpose. Remember the requirement: explainable, readable in one afternoon.""")


def app_factory(d):
    sl = d.slide()
    header(d, sl, "Start-up: an application factory", "app/main.py — create_app() builds the app; nothing is global.", G)
    code_panel(sl, 0.7, 2.2, 7.3, 3.95, """def create_app(database_url=None, embedder=None, llm=None):
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        conninfo = database_url or resolve_database_url()
        app.state.db = Database(conninfo)
        app.state.db.open()
        app.state.embedder = embedder or from_env()
        app.state.llm = llm or llm_mod.from_env()
        hosting.auto_init(app, conninfo)
        yield                         # ← the app serves requests
        app.state.db.close()

    app = FastAPI(title="Document Assistant API", lifespan=lifespan)
    errors.install(app)
    hosting.install(app)
    for r in (system, collections, documents, search, ask):
        app.include_router(r.router)
    …
    return app

app = create_app()                    # used by: uvicorn app.main:app""", size=10.5, label="app/main.py (shortened)",
               lang="py", spacing=1.03)
    for i, (t, s, col) in enumerate([
            ("Lifespan", "Code before yield runs at start-up, after yield at shutdown.", B),
            ("app.state", "Pool, embedder and LLM are stored on the app, not in globals.", B),
            ("Injectable", "Tests call create_app(test_db, FakeEmbedder(), FakeLLM()).", A),
            ("Configuration", "from_env() reads the providers from environment variables.", A),
            ("Order matters", "Error handlers and middleware first, then the routers.", G)]):
        callout(sl, 8.3, 2.2 + i * 0.79, 4.33, i + 1, t, s, col, h=0.77)
    key_idea(sl, "A factory with parameters is what makes the whole application testable.", y=6.3, color=G)
    notes(sl, """SALIH: Every request starts here, in main dot py, so this is our first file. Instead of creating the application at import time with global variables, we use an application factory: a function called create app, which takes three optional parameters, the database URL, the embedder and the language model.

SALIH: Inside is a lifespan function. Everything before the yield runs once at start-up: we resolve the database URL, open the connection pool, create the embedder and the language model from environment variables, and run the auto-init for the hosted demo. Everything after the yield runs at shutdown, where we close the pool. These objects are stored on app dot state, not in global variables.

SUDENAZ: Why does that matter?

SALIH: Because of the parameters. In production, they are empty, and the real providers are created from the environment. In the tests, we call create app with a test database and the fake models. Same code, different dependencies. Then we install the error handlers and the middleware, include the five routers, and at the bottom, one module-level app object for uvicorn. The key idea: a factory with parameters is what makes the application testable.""")


def database(d):
    sl = d.slide()
    header(d, sl, "Database access: a pool and one transaction per request",
           "app/db.py + the conn dependency — plain psycopg 3, no ORM.", B)
    code_panel(sl, 0.7, 2.2, 6.6, 2.55, """class Database:
    def __init__(self, conninfo: str):
        self.pool = ConnectionPool(
            conninfo, min_size=1, max_size=5,
            kwargs={"row_factory": dict_row,
                    "prepare_threshold": None},
            open=False)

    def connection(self):
        with self.pool.connection() as conn:
            yield conn   # commit on success, rollback on error""", size=10.5, label="app/db.py (shortened)", lang="py",
               spacing=1.03)
    code_panel(sl, 0.7, 4.9, 6.6, 1.25, """def conn(request: Request):
    yield from request.app.state.db.connection()

def get_document(document_id: int, db: Connection = Depends(conn)): …""", size=10.5,
               label="app/routers/collections.py · documents.py", lang="py", spacing=1.03)
    for i, (t, s, col) in enumerate([
            ("Connection pool", "Opening a connection costs ~10–50 ms; the pool reuses 1–5 of them.", B),
            ("dict_row", "Rows come back as dicts → FastAPI turns them into JSON directly.", B),
            ("prepare_threshold=None", "Works behind Supabase's connection pooler (PgBouncer/Supavisor).", A),
            ("Dependency with yield", "One connection per request; leaving the block commits or rolls back.", G),
            ("Local fallback", "No DATABASE_URL? pgserver starts PostgreSQL 16 + pgvector for you.", G)]):
        callout(sl, 7.6, 2.2 + i * 0.79, 5.03, i + 1, t, s, col, h=0.77)
    key_idea(sl, "Each request gets its own transaction: either everything it wrote is saved, or nothing.", y=6.3,
             color=B)
    notes(sl, """SUDENAZ: Now the database layer, which I'll explain. We use psycopg three, the standard PostgreSQL driver for Python, without an ORM.

SUDENAZ: Opening a new database connection takes time, often ten to fifty milliseconds, especially over the internet. So we keep a connection pool with one to five open connections and reuse them. Two options are important. Dict row returns every row as a Python dictionary, with the column names as keys, so FastAPI can turn query results into JSON directly. And prepare threshold none disables server-side prepared statements. We needed that for Supabase, whose connection pooler does not support them.

SALIH: And how does a request get a connection?

SUDENAZ: Through a FastAPI dependency with yield, shown at the bottom. Every endpoint that declares db equals Depends conn gets a connection from the pool for the duration of the request. When the block ends normally, the transaction is committed; if an exception is raised, it is rolled back. So each request is one transaction: either everything it wrote is saved, or nothing. And if no database URL is set, the pgserver package starts a local PostgreSQL with pgvector automatically.""")


def schemas(d):
    sl = d.slide()
    header(d, sl, "Validation with Pydantic: the contract in code", "app/schemas.py — FastAPI checks every request against these models.", B)
    code_panel(sl, 0.7, 2.2, 7.0, 3.95, """Title = Annotated[str, StringConstraints(
    strip_whitespace=True, min_length=1, max_length=200)]
Content = Annotated[str, StringConstraints(
    strip_whitespace=True, min_length=1, max_length=200_000)]

class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")   # unknown fields → 400

class DocumentCreate(Strict):                  # POST and PUT
    collection_id: int = Field(gt=0)
    title: Title
    source: Optional[Source] = None
    content: Content

class DocumentUpdate(Strict):                  # PATCH: all optional
    collection_id: Optional[int] = Field(default=None, gt=0)
    title: Optional[Title] = None
    content: Optional[Content] = None""", size=10.5, label="app/schemas.py (shortened)", lang="py", spacing=1.03)
    rows = [('{"title": "   "}', "400 · title: at least 1 character"),
            ('{"collection_id": 0}', "400 · greater than 0"),
            ('{"colour": "red"}', "400 · extra inputs not permitted"),
            ('k = 99 in /api/ask', "400 · less than or equal to 8")]
    result_table(sl, 8.0, 2.2, 4.63, ["request", "response"], rows, widths=[1.95, 2.6], size=9.5, row_h=0.5,
                 label="REAL RESPONSES")
    text(sl, 8.0, 5.35, 4.63, 0.85, "The same limits exist as CHECK constraints in SQL: the API explains, the "
                                   "database guarantees.", 12, T["muted"], spacing=1.1)
    key_idea(sl, "Declare the rules once as types; FastAPI validates, documents and converts automatically.",
             y=6.3, color=B)
    notes(sl, """SUDENAZ: Before a request reaches our SQL, FastAPI validates it with Pydantic models. This file is our API contract written as Python types.

SUDENAZ: At the top we define reusable types. A title is a string, whitespace is stripped, and it must have between one and two hundred characters. Content may have up to two hundred thousand. The Strict base class forbids extra fields. If a client sends a field we don't know, like colour, it gets a four hundred instead of having it silently ignored. That catches typos in client code early.

SUDENAZ: Document create is used for POST and PUT, so every field is required, except the source. Document update is for PATCH, where every field is optional and only the fields that are sent change.

SALIH: And the table on the right shows real responses from our API. A title of only spaces is empty after stripping, so it is rejected. A collection ID of zero fails greater than zero. An unknown field is rejected, and asking with k equals ninety-nine fails the limit of eight.

SUDENAZ: The same limits exist as CHECK constraints in the database, as we saw in chapter four. The API gives a friendly explanation, and the database guarantees the rule. The key idea: declare the rules once as types, and FastAPI validates, documents them in Swagger, and converts the data for you.""")


def create_document(d):
    sl = d.slide()
    header(d, sl, "A write endpoint: POST /api/documents", "app/routers/documents.py — validate, check, insert, return 201.", B)
    code_panel(sl, 0.7, 2.2, 7.6, 3.95, """@router.post("", response_model=Document, status_code=201)
def create_document(body: DocumentCreate, response: Response,
                    db: Connection = Depends(conn)):
    check_references(db, body.collection_id, body.title)
    new_id = db.execute(
        \"\"\"INSERT INTO documents (collection_id, title, source, content)
           VALUES (%s, %s, %s, %s) RETURNING id\"\"\",
        (body.collection_id, body.title, body.source, body.content),
    ).fetchone()["id"]
    db.commit()
    response.headers["Location"] = f"/api/documents/{new_id}"
    return fetch_document(db, new_id)

def check_references(db, collection_id, title, except_id=None):
    if db.execute("SELECT 1 FROM collections WHERE id = %s",
                  (collection_id,)).fetchone() is None:
        raise ApiError(400, "validation_error", …)
    # same title in this collection? → ApiError(409, "conflict", …)""", size=10.2,
               label="app/routers/documents.py (shortened)", lang="py", spacing=1.03)
    for i, (t, s, col) in enumerate([
            ("Typed body", "body is a DocumentCreate: already validated.", B),
            ("Friendly checks first", "Unknown collection → 400, duplicate title → 409.", B),
            ("Parameters %s", "Values never go into the SQL string.", R),
            ("RETURNING id", "Insert and get the new id in one statement.", A),
            ("201 + Location", "Where the new resource can be read.", G)]):
        callout(sl, 8.6, 2.2 + i * 0.79, 4.03, i + 1, t, s, col, h=0.77)
    key_idea(sl, "A good write endpoint is short: validate, check, one SQL statement, a precise status code.", y=6.3,
             color=B)
    notes(sl, """SALIH: Let's read a complete write endpoint: creating a document. The decorator says: a POST on the collection URL, the response follows the document model, and success returns two-oh-one.

SALIH: The body parameter has the type document create, so when our function runs, the input is already validated. First, check references makes two friendly checks: does the collection exist, otherwise four hundred, and is the title already used in this collection, otherwise four-oh-nine conflict. The database would reject both cases too, but this way the user gets a precise message.

SALIH: Then the insert. Notice the percent s placeholders. The values are sent separately from the SQL text, so a title containing quotes or SQL code can never change the query. That is how we prevent SQL injection. Returning id gives us the generated primary key in the same statement, so we don't need a second query.

SUDENAZ: And at the end, the HTTP details: commit, set the location header to the URL of the new document, and return the document, read back with the same query as get by ID, so the response always has the same shape. Validate, check, one SQL statement, a precise status code. That is a good write endpoint.""")


def list_documents(d):
    sl = d.slide()
    header(d, sl, "A read endpoint: filters, search and paging",
           "GET /api/documents?collection_id=&q=&limit=&offset= — optional filters, still fully parameterised.", B)
    code_panel(sl, 0.7, 2.2, 7.6, 3.95, """where, params = [], {"limit": limit, "offset": offset}
if collection_id is not None:
    where.append("d.collection_id = %(collection_id)s")
    params["collection_id"] = collection_id
if q:
    where.append("d.search @@ websearch_to_tsquery('english', %(q)s)")
    order = "ts_rank(d.search, websearch_to_tsquery('english', %(q)s)) DESC"
    params["q"] = q
sql = f\"\"\"
    SELECT d.id, d.title, c.name AS collection_name, …,
           count(*) OVER () AS total      -- rows before LIMIT
    FROM documents d JOIN collections c ON c.id = d.collection_id
    {"WHERE " + " AND ".join(where) if where else ""}
    ORDER BY {order}
    LIMIT %(limit)s OFFSET %(offset)s\"\"\"
rows = db.execute(sql, params).fetchall()""", size=10.2, label="app/routers/documents.py (shortened)", lang="py",
               spacing=1.03)
    card(sl, 8.6, 2.2, 4.03, 1.85, fill="FFF5F5", shadow_=False)
    text(sl, 8.8, 2.3, 3.7, 0.3, "IS THE F-STRING SAFE?", 10.5, R, True)
    text(sl, 8.8, 2.65, 3.7, 1.35, "Yes: the f-string only inserts fixed pieces of SQL written by us. Every user "
                                   "value goes through a named parameter %(…)s.", 11.5, T["fg"], spacing=1.1)
    card(sl, 8.6, 4.2, 4.03, 1.95, shadow_=False)
    text(sl, 8.8, 4.3, 3.7, 0.3, "COUNT(*) OVER ()", 10.5, A, True)
    text(sl, 8.8, 4.65, 3.7, 1.45, "A window function: the total number of matching rows is returned with every "
                                   "row, so one query gives the page and the total.", 11.5, T["fg"], spacing=1.1)
    key_idea(sl, "Build SQL from trusted fragments; pass every user value as a parameter.", y=6.3, color=B)
    notes(sl, """SUDENAZ: Now a read endpoint with optional filters. The document list can be filtered by collection, searched by keywords with q, and paged with limit and offset. The filters are optional, so the where clause is built dynamically.

SUDENAZ: Look closely at how. We collect conditions in a list. If a collection ID is given, we append the condition with a named parameter, percent open bracket collection ID. If q is given, we append the full-text condition from chapter two, and order by ts rank instead of by date. Every value goes into the params dictionary.

SALIH: But there is an f-string building the SQL. Isn't that exactly the SQL injection risk?

SUDENAZ: Good question, and the lecturer might ask exactly that. The f-string only inserts fixed fragments that we wrote ourselves: the where conditions and the order clause. No user input is ever inserted into the string. Every user value is passed separately as a named parameter. That is the rule: build SQL from trusted fragments, pass every user value as a parameter.

SUDENAZ: The second detail is count star over, an empty window. It returns the total number of matching rows on every row, computed before the limit. So one query gives us both the page and the total for the paging controls.""")


def patch_update(d):
    sl = d.slide()
    header(d, sl, "PATCH: change only what was sent", "app/routers/documents.py — partial update, plus keeping the index honest.", B)
    code_panel(sl, 0.7, 2.2, 7.6, 3.95, """@router.patch("/{document_id}", response_model=Document)
def update_document(document_id: int, body: DocumentUpdate,
                    db: Connection = Depends(conn)):
    changes = body.model_dump(exclude_unset=True)
    if not changes:
        raise ApiError(400, "validation_error",
                       "Send at least one field to change.")
    current = fetch_document(db, document_id)          # 404 if missing
    check_references(db, changes.get("collection_id", current["collection_id"]),
                     changes.get("title", current["title"]), except_id=document_id)
    assignments = ", ".join(f"{col} = %({col})s" for col in changes)
    db.execute(f"UPDATE documents SET {assignments} WHERE id = %(id)s",
               {**changes, "id": document_id})
    if "title" in changes or "content" in changes:
        drop_stale_chunks(db, document_id)  # DELETE FROM chunks WHERE …
    db.commit()
    return fetch_document(db, document_id)""", size=10.0, label="app/routers/documents.py (shortened)", lang="py",
               spacing=1.03)
    for i, (t, s, col) in enumerate([
            ("exclude_unset", "Only the fields the client really sent.", B),
            ("Column names are safe", "They come from the model's fields; extra=forbid rejects others.", R),
            ("404 before 409", "Missing document first, then conflicts.", A),
            ("Stale chunks removed", "New text → old vectors are wrong → delete them.", G),
            ("Same transaction", "Update and DELETE commit together.", G)]):
        callout(sl, 8.6, 2.2 + i * 0.79, 4.03, i + 1, t, s, col, h=0.77)
    key_idea(sl, "When data changes, everything derived from it must change in the same transaction.", y=6.3,
             color=B)
    notes(sl, """SALIH: PATCH is the most interesting CRUD endpoint, because it changes only the fields that were sent. Model dump with exclude unset gives us exactly those fields. If the client sent nothing, we answer four hundred.

SALIH: Then we load the current document, which raises four-oh-four if it doesn't exist, and run the same reference checks with the new or the current values. Now the update statement is built from the changed columns: title equals percent title, and so on.

SUDENAZ: Here column names are inserted into the SQL string. Is that safe?

SALIH: Yes, and it's worth explaining. The column names come from the keys of the validated model, not from the raw request. Because of extra equals forbid, the only possible keys are the four fields of document update. A client can't send a key like "title equals one, drop table". It would be rejected with a four hundred before this code runs. The values themselves are again parameters.

SALIH: The last part connects to chapter four. If the title or the content changed, the old chunks and their vectors no longer describe the document, so we delete them, in the same transaction as the update. When data changes, everything derived from it must change with it.""")


def errors_code(d):
    sl = d.slide()
    header(d, sl, "Errors: raise once, format in one place", "app/errors.py — exception handlers turn every failure into the same JSON.", R)
    code_panel(sl, 0.7, 2.2, 7.6, 3.95, """class ApiError(Exception):
    def __init__(self, status, code, message, details=None): …

def install(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def _api_error(_, exc):
        return JSONResponse(_body(exc.status, exc.code, exc.message,
                                  exc.details), status_code=exc.status)

    @app.exception_handler(RequestValidationError)
    async def _validation(_, exc):      # FastAPI default 422 → our 400
        details = [{"field": ".".join(str(p) for p in e["loc"] if p != "body"),
                    "problem": e["msg"]} for e in exc.errors()]
        return JSONResponse(_body(400, "validation_error", …, details), 400)

    @app.exception_handler(pg.UniqueViolation)    # safety net
    async def _unique(_, exc):
        return JSONResponse(_body(409, "conflict", …), 409)""", size=10.0, label="app/errors.py (shortened)",
               lang="py", spacing=1.03)
    rows = [("ApiError", "our own code", "400/404/409"),
            ("RequestValidationError", "Pydantic", "400"),
            ("HTTPException", "unknown route", "404/405"),
            ("EmbeddingError", "model provider", "503"),
            ("UniqueViolation", "PostgreSQL", "409"),
            ("ForeignKeyViolation", "PostgreSQL", "409"),
            ("CheckViolation", "PostgreSQL", "400")]
    result_table(sl, 8.6, 2.2, 4.03, ["exception", "from", "status"], rows, widths=[1.75, 1.15, 1.1], size=9,
                 row_h=0.44)
    key_idea(sl, "Endpoints just raise; one module decides what the client sees.", y=6.3, color=R)
    notes(sl, """SUDENAZ: In the endpoints we saw raise ApiError several times, but never a JSON response for an error. That is because all formatting happens in one place, the errors module.

SUDENAZ: Api error is our own small exception class, with a status, a code, a message and details. The install function registers exception handlers on the app. When any endpoint raises an api error, the first handler turns it into our standard JSON body with the right status code.

SUDENAZ: The second handler changes a FastAPI default. For invalid input, FastAPI normally answers four twenty-two with its own format. Our contract uses four hundred and our format, so we convert Pydantic's error list into simple field and problem pairs.

SALIH: And the last handlers are a safety net. If a unique, foreign key or check violation comes from PostgreSQL, for example because two requests created the same title at the same moment, the handler turns it into a four-oh-nine or a four hundred, instead of a five hundred with a stack trace.

SALIH: The table on the right summarises all seven handlers. The key idea: endpoints just raise an exception, and one module decides what the client sees. When we want to change the error format, we change one file.""")


def chunking_code(d):
    sl = d.slide()
    header(d, sl, "Chunking in 15 lines", "app/rag/chunking.py — paragraphs packed into chunks, with a one-sentence overlap.", A)
    code_panel(sl, 0.7, 2.2, 7.6, 3.95, """def chunk_text(text: str, max_chars: int = 700,
               overlap: bool = True) -> list[Chunk]:
    chunks: list[str] = []
    current = ""
    for piece in _pieces(text, max_chars):     # paragraphs / sentence groups
        if current and len(current) + 2 + len(piece) > max_chars:
            chunks.append(current)              # chunk is full
            tail = _sentences(current)[-1] if overlap else ""
            # carry the last sentence over, if there is room
            current = (f"{tail}\\n\\n{piece}"
                       if tail and len(tail) + 2 + len(piece) <= max_chars
                       else piece)
        else:
            current = f"{current}\\n\\n{piece}" if current else piece
    if current:
        chunks.append(current)
    return [Chunk(i, c) for i, c in enumerate(chunks)]""", size=10.2, label="app/rag/chunking.py", lang="py",
               spacing=1.03)
    for i, (t, s, col) in enumerate([
            ("_pieces()", "Splits at blank lines; long paragraphs at sentence ends; drops # headings.", A),
            ("Greedy packing", "Add pieces until the next one would exceed 700 characters.", A),
            ("Overlap", "The new chunk starts with the last sentence of the old one.", B),
            ("Pure function", "No database, no model: 4 fast unit tests.", G)]):
        callout(sl, 8.6, 2.2 + i * 0.98, 4.03, i + 1, t, s, col, h=0.95)
    key_idea(sl, "Keep the AI pipeline's building blocks as pure functions — easy to test and to tune.", y=6.3, color=A)
    notes(sl, """SALIH: Now the RAG pipeline, starting with chunking. The whole algorithm is this function, about fifteen lines.

SALIH: A helper called pieces first splits the text into paragraphs at blank lines, drops Markdown headings, and splits a paragraph that is longer than seven hundred characters at sentence boundaries. Chunk text then packs these pieces greedily. It keeps adding pieces to the current chunk. When the next piece would make the chunk longer than seven hundred characters, the chunk is finished and appended to the list.

SALIH: Then the overlap. The new chunk starts with the last sentence of the previous one, but only if there is room for it together with the next piece. Otherwise the new chunk starts with the piece alone. At the end, every chunk gets its index, which becomes the chunk index column.

SUDENAZ: And it has no database and no model inside.

SALIH: Exactly. It's a pure function: text in, chunks out. That's why it has four fast unit tests, for the size limit, the order, the overlap and long paragraphs. And if we want to tune the chunk size, we change one number and rerun the evaluation. The key idea: keep the building blocks of the AI pipeline as pure functions.""")


def embeddings_code(d):
    sl = d.slide()
    header(d, sl, "Embeddings: calling the model, storing the vector",
           "app/rag/embeddings.py — one HTTP call per 100 texts, then normalise and convert.", A)
    code_panel(sl, 0.7, 2.2, 7.6, 3.95, """class GeminiEmbedder:
    def _embed(self, texts, task):
        out = []
        for start in range(0, len(texts), 100):   # API limit per batch
            body = {"requests": [{
                "model": f"models/{self.model}",
                "content": {"parts": [{"text": t}]},
                "taskType": task,                 # DOCUMENT or QUERY
                "outputDimensionality": 768,
            } for t in texts[start:start + 100]]}
            r = httpx.post(f"{BASE}/{self.model}:batchEmbedContents", json=body,
                           headers={"x-goog-api-key": self.api_key}, timeout=60)
            r.raise_for_status()         # errors → EmbeddingError → 503
            out += [_normalise(e["values"]) for e in r.json()["embeddings"]]
        return out

def to_pgvector(v):  return "[" + ",".join(f"{x:.7g}" for x in v) + "]\"""", size=10.0,
               label="app/rag/embeddings.py (shortened)", lang="py", spacing=1.03)
    for i, (t, s, col) in enumerate([
            ("Batching", "16 chunks = 1 request instead of 16.", A),
            ("Task type", "Documents and questions are embedded differently (Ollama: prefixes).", A),
            ("768 dimensions", "Fits the vector(768) column for both providers.", B),
            ("Normalised", "Length 1 → cosine similarity = dot product.", B),
            ("API key in a header", "Never in the URL, never in the repository.", R)]):
        callout(sl, 8.6, 2.2 + i * 0.79, 4.03, i + 1, t, s, col, h=0.77)
    key_idea(sl, "An embedding call is just HTTP + JSON. The vector goes to SQL as a text literal '[…]'.", y=6.3,
             color=A)
    notes(sl, """SUDENAZ: Next, embeddings. This is the Gemini embedder used by the public demo; the Ollama version has the same structure.

SUDENAZ: The API accepts up to one hundred texts per request, so we send them in batches. Indexing all sixteen chunks of our test data is a single HTTP request. Each request names the model, the text, a task type and the output dimensionality. The task type tells the model whether this is a document or a question, because they are embedded slightly differently for better retrieval. Ollama's nomic model does the same thing with text prefixes. And we request seven hundred sixty-eight dimensions, so both providers fit the same vector column.

SALIH: Then every vector is normalised to length one, so cosine similarity becomes a simple dot product, as we saw in chapter three. If the HTTP call fails, an embedding error is raised, which the error handler turns into a five-oh-three.

SALIH: Two last details. The API key is sent in a header, never in the URL, where it could end up in logs, and of course never in the repository. And to pgvector converts a Python list into the text format that pgvector understands: square brackets with comma-separated numbers. That string is passed as a normal SQL parameter and cast to vector.""")


def retrieval_code(d):
    sl = d.slide()
    header(d, sl, "Indexing and searching: Python decides, SQL works",
           "app/rag/retrieval.py — two short functions around the SQL from chapter 3.", A)
    code_panel(sl, 0.7, 2.2, 6.15, 3.95, """def index_document(db, embedder, document_id):
    doc = db.execute("SELECT title, content FROM documents"
                     " WHERE id = %s", (document_id,)).fetchone()
    chunks = chunk_text(doc["content"])
    vectors = embedder.embed_documents(
        [f"{doc['title']}: {c.content}" for c in chunks])
    db.execute("DELETE FROM chunks WHERE document_id = %s",
               (document_id,))
    with db.cursor() as cur:
        cur.executemany(
            \"\"\"INSERT INTO chunks (document_id, chunk_index, content,
                                 embedding, embedding_model)
               VALUES (%s, %s, %s, %s::vector, %s)\"\"\",
            [(document_id, c.index, c.content, to_pgvector(v),
              embedder.name) for c, v in zip(chunks, vectors)])
    return len(chunks)""", size=9.8, label="index_document()", lang="py", spacing=1.03)
    code_panel(sl, 7.1, 2.2, 5.53, 2.45, """def search(db, embedder, query, mode="hybrid",
           k=5, collection_id=None):
    params = {"q": query, "k": k, "cid": collection_id,
              "model": embedder.name}
    if mode == "keyword":
        return db.execute(KEYWORD_SQL, params).fetchall()
    params["qv"] = to_pgvector(embedder.embed_query(query))
    sql = VECTOR_SQL if mode == "vector" else HYBRID_SQL
    return db.execute(sql, params).fetchall()""", size=9.8, label="search()", lang="py", spacing=1.03)
    text(sl, 7.1, 4.8, 5.53, 1.35, [[("Embed first, then DELETE + INSERT: ", {"bold": True}),
                                     ("if the model fails, the old chunks stay. Keyword mode needs no model call at "
                                      "all. The SQL strings are the ones from chapter 3.", {})]], 11.5, T["fg"],
         spacing=1.1)
    key_idea(sl, "Python decides what to do; PostgreSQL does the heavy lifting in one statement.", y=6.3, color=A)
    notes(sl, """SALIH: Here the pieces come together. Index document is the indexing flow from chapter four in fifteen lines. Read the document, chunk the content, embed every chunk with the title in front of it, delete the old chunks, and insert the new ones with execute many, one row per chunk, with the vector cast from text and the model name.

SALIH: One detail in the order is deliberate. We call the model first, and only then delete and insert. If the embedding call fails, an exception is raised before the delete, the transaction rolls back, and the old chunks are still there. And because delete and insert are in the same transaction, a search running at the same time sees either the old chunks or the new ones, never a mixture.

SUDENAZ: And the search function on the right is even shorter. It prepares the parameters: the question text, k, the optional collection and the model name. For keyword mode it runs the keyword SQL directly, without any model call. Otherwise it embeds the question, and runs the vector or the hybrid SQL, which are exactly the queries we explained in chapter three.

SUDENAZ: That is the pattern of the whole application. Python decides what to do; PostgreSQL does the heavy lifting in one statement.""")


def answer_code(d):
    sl = d.slide()
    header(d, sl, "The RAG step in one function", "app/rag/answer.py — retrieve, generate, check, store.", A)
    code_panel(sl, 0.7, 2.2, 7.6, 3.95, """def ask(db, embedder, llm, question, k=4, collection_id=None, mode="hybrid"):
    started = time.perf_counter()
    passages = retrieval.search(db, embedder, question, mode, k, collection_id)
    if passages:
        answer = llm.generate(SYSTEM_PROMPT, build_prompt(question, passages))
    else:
        answer = REFUSAL                    # nothing found: don't call the model
    refused = is_refusal(answer)
    if refused:
        answer = REFUSAL                    # "I don't know … However, …" → refusal
    cited = sorted({int(n) for n in CITATION.findall(answer)   # r"\\[(\\d+)\\]"
                    if 1 <= int(n) <= len(passages)})
    if refused:
        cited = []
    qid = db.execute("INSERT INTO questions (…) VALUES (…) RETURNING id", …)
    cur.executemany("INSERT INTO question_sources (…) VALUES (…)",
                    [(qid, i, …, i in cited) for i, p in enumerate(passages, 1)])
    db.commit()
    return get_question(db, qid)""", size=9.8, label="app/rag/answer.py (shortened)", lang="py", spacing=1.03)
    for i, (t, s, col) in enumerate([
            ("Retrieve", "Top-k passages from the hybrid SQL.", A),
            ("Generate", "Only if there is something to read.", A),
            ("Normalise refusal", "One exact sentence, no guess after it.", R),
            ("Validate citations", "Regex, then keep only 1…k.", R),
            ("Store", "Question + all sources, cited flag, one commit.", G)]):
        callout(sl, 8.6, 2.2 + i * 0.79, 4.03, i + 1, t, s, col, h=0.77)
    key_idea(sl, "The heart of RAG is ordinary code: about 30 lines between the database and the model.", y=6.3,
             color=A)
    notes(sl, """SUDENAZ: This is the heart of the application: the ask function, which implements the whole answering flow. It's about thirty lines.

SUDENAZ: First we measure the time and retrieve the top k passages. If there are passages, we call the language model with the system prompt and the numbered passages. If nothing was found, we don't call the model at all and use the refusal directly.

SUDENAZ: Then the checks from chapter four. If the answer starts with I don't know, we replace the whole answer with the exact refusal, so the model can't add a guess after it. Then we find all citation numbers with a regular expression, square bracket, digits, square bracket, and keep only the numbers between one and k. An invented citation seven simply disappears. A refusal has no citations.

SALIH: Finally we store everything: one insert into questions, returning the new ID, and one execute many into question sources, with one row per retrieved passage and a flag that says whether it was cited. One commit, and we return the stored question in the same format as the history endpoint.

SALIH: That is the key idea of this slide. The heart of RAG is not magic. It is ordinary, readable code: about thirty lines between the database and the model.""")


def llm_code(d):
    sl = d.slide()
    header(d, sl, "Calling the chat model, with a fallback chain",
           "app/rag/llm.py — free quotas run out; the user should not notice.", A)
    code_panel(sl, 0.7, 2.2, 7.6, 3.95, """class GeminiLLM:
    DEFAULT_MODELS = "gemini-3.5-flash-lite,gemini-3.1-flash-lite,…"

    def generate(self, system, prompt):
        body = {"systemInstruction": {"parts": [{"text": system}]},
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.1, "maxOutputTokens": 512}}
        problems = []
        for m in self.models:                     # try each model in turn
            try:
                r = httpx.post(f"{BASE}/{m}:generateContent", json=body, …)
            except httpx.HTTPError as exc:
                problems.append(f"{m}: {type(exc).__name__}"); continue
            if r.status_code in (429, 500, 503, 404):
                problems.append(f"{m}: HTTP {r.status_code}"); continue
            self.last_model = f"gemini/{m}"       # stored in the history
            return "".join(p.get("text", "") for p in …["parts"]).strip()
        raise ModelError("The free AI quota is busy right now …")""", size=9.8, label="app/rag/llm.py (shortened)",
               lang="py", spacing=1.03)
    for i, (t, s, col) in enumerate([
            ("System + user", "Rules separate from the passages.", A),
            ("temperature 0.1", "Faithful, repeatable answers.", A),
            ("429 / 503 → next", "Each free model has its own quota.", B),
            ("last_model", "History shows which model answered.", B),
            ("All failed → 503", "Clear message, no stack trace.", R)]):
        callout(sl, 8.6, 2.2 + i * 0.79, 4.03, i + 1, t, s, col, h=0.77)
    key_idea(sl, "Design for the failure you will certainly meet: rate limits on free APIs.", y=6.3, color=A)
    notes(sl, """SALIH: The language model client for the public demo. The request body has a system instruction with our rules, the user content with the passages and the question, and a generation config with temperature zero point one and a limit of five hundred twelve output tokens.

SALIH: The interesting part is the loop. During our first live evaluation, the free Gemini tier answered four twenty-nine, too many requests, after a few questions. We could have given up, but every free model has its own quota. So the client has a chain of three models. It tries the first one. On a network error, or a status of four twenty-nine, five hundred, five-oh-three or four-oh-four, it notes the problem and tries the next model. The first successful answer is returned, and last model remembers which model actually answered, so the history shows it.

SUDENAZ: And if all three fail?

SALIH: Then a model error is raised with a clear message, the free AI quota is busy, please try again in a minute. The error handler turns that into a five-oh-three. After adding this, our twenty-question live evaluation ran without a single error. The lesson: design for the failure you will certainly meet. With free APIs, that is rate limits.""")


def frontend_code(d):
    sl = d.slide()
    header(d, sl, "The web interface: one fetch helper, safe rendering",
           "app/static/app.js — vanilla JavaScript, no build step.", T["muted"])
    code_panel(sl, 0.7, 2.2, 7.0, 2.55, """async function api(path, { method = "GET", body } = {}) {
  let res;
  try {
    res = await fetch(API + path, { method, headers: …,
                      body: body ? JSON.stringify(body) : undefined });
  } catch {
    throw new ApiError(0, { error: { message: "The server cannot be reached." } });
  }
  if (res.status === 204) return null;
  const data = await res.json().catch(() => null);
  if (!res.ok) throw new ApiError(res.status, data);
  return data;
}""", size=10.5, label="app/static/app.js", lang="py", spacing=1.03)
    code_panel(sl, 0.7, 4.9, 7.0, 1.25, """const renderAnswerText = (text) => esc(text)
  .replace(/\\[(\\d+)\\]/g, '<button class="cite" data-n="$1">$1</button>');""",
               size=10.5, label="citations become buttons", lang="py", spacing=1.03)
    for i, (t, s, col) in enumerate([
            ("One helper for all calls", "Every screen uses api(); every error ends up as one toast message.", B),
            ("Reads our error format", "ApiError keeps status, code and message from the JSON body.", B),
            ("Escape first, then mark up", "esc() turns < > & \" ' into entities, so text from documents or the "
                                           "model can never inject HTML or script.", R),
            ("Clickable citations", "[1] becomes a button that scrolls to source 1.", G)]):
        callout(sl, 7.95, 2.2 + i * 0.98, 4.68, i + 1, t, s, col, h=0.95)
    key_idea(sl, "Treat model output as untrusted text: escape it before you put it into the page.", y=6.3,
             color=T["muted"])
    notes(sl, """SUDENAZ: Now the client side. The web interface is plain JavaScript, about four hundred fifty lines, without a framework and without a build step.

SUDENAZ: All communication goes through one helper function called api. It sends the request with JSON, and handles three cases. If the server can't be reached at all, it throws an error with a clear message. A two-oh-four has no body, so it returns null. And if the status is not okay, it throws an api error built from our standard error body. Because every screen uses this helper, every error in the whole interface is shown the same way, as one toast message.

SALIH: The second snippet shows how citations become clickable. The answer text is first escaped: angle brackets, ampersands and quotes are turned into HTML entities. Only after that do we replace every square bracket number with a small button.

SUDENAZ: Why that order?

SALIH: Because the answer comes from a language model, and the model repeats text from documents that anyone can upload. If a document contained a script tag and we inserted the answer as HTML, that script would run in the browser of every user who asks about it. Escaping first makes that impossible. Treat model output as untrusted text, exactly like user input.""")


def tests_code(d):
    sl = d.slide()
    header(d, sl, "Tests: a real database, fake models", "tests/conftest.py + test_ask.py — 37 tests in under 2 seconds.", G)
    code_panel(sl, 0.7, 2.2, 6.15, 3.95, """@pytest.fixture
def client(db_url):
    with psycopg.connect(db_url) as conn:      # empty tables per test
        conn.execute("TRUNCATE question_sources, questions, chunks,"
                     " documents, collections RESTART IDENTITY CASCADE")
    app = create_app(db_url, embedder=FakeEmbedder(), llm=FakeLLM())
    with TestClient(app) as c:
        yield c

def test_invented_citation_numbers_are_ignored(client, indexed):
    class Liar:
        name = "fake/liar"
        def generate(self, system, prompt):
            return "Employees get 26 days [1]. Also see [9]."
    client.app.state.llm = Liar()
    body = client.post("/api/ask", json={"question": "vacation days?"}).json()
    assert [s["rank"] for s in body["sources"] if s["cited"]] == [1]""", size=9.6,
               label="tests/conftest.py · tests/test_ask.py (shortened)", lang="py", spacing=1.03)
    rows = [("test_api.py", "12", "CRUD, 400/404/409, cascade"),
            ("test_search.py", "8", "index, 3 modes, stale chunks, 503"),
            ("test_ask.py", "9", "citations, refusals, fallback"),
            ("test_chunking.py", "4", "size, order, overlap"),
            ("test_hosting.py", "4", "auto-init, 429, caps")]
    result_table(sl, 7.1, 2.2, 5.53, ["file", "tests", "what"], rows, widths=[1.65, 0.7, 3.1], size=10,
                 num_cols=("tests",), row_h=0.44)
    text(sl, 7.1, 5.0, 5.53, 1.15, "Real PostgreSQL + pgvector, so every SQL query, constraint and cascade is "
                                   "really executed. Only the models are fake. Details in chapter 7.", 11.5,
         T["muted"], spacing=1.1)
    key_idea(sl, "Fake what is slow and random (models); keep what you want to verify real (SQL).", y=6.3, color=G)
    notes(sl, """SALIH: The last file of the walkthrough: the tests. Here the app factory from the beginning of this chapter pays off.

SALIH: The client fixture first empties all five tables with one truncate statement, so every test starts from a clean database. Then it creates the application with the test database and the two fake models, and wraps it in FastAPI's test client, which sends real HTTP requests to the app without starting a server.

SALIH: Below is one of my favourite tests. It replaces the language model with a class called Liar, which always answers with a correct citation one, and an invented citation nine. Then it asks a question and checks that only source one is marked as cited. So the guardrail we designed in chapter four is verified automatically, every time we run the tests.

SUDENAZ: The table shows the thirty-seven tests by file: CRUD and error codes, search and indexing, the RAG step, chunking and the hosting features. They run in under two seconds on a laptop. The important design choice: the database is real, PostgreSQL with pgvector, so every query, constraint and cascade is really executed. Only the models are fake, because they are slow and not deterministic. Fake what is slow and random, keep real what you want to verify. In chapter seven we look at testing and evaluation in detail.""")


def chapter_recap(d):
    sl = recap(d, [
        ("A factory and a pool", "create_app() injects DB and models; one transaction per request."),
        ("Validate, check, parameterise", "Pydantic types, friendly 400/409, %s for every value."),
        ("RAG is ordinary code", "chunk_text, index_document, search, ask — small pure steps around SQL."),
        ("Never trust the outside", "Fallback chain for models, escaped HTML, tests with a lying model."),
    ], "Chapter 6 · Live demo", color=G)
    notes(sl, """SUDENAZ: Let's recap the code walkthrough. The application is built by a factory, which receives the database and the models, so tests can inject fakes. A connection pool gives every request its own transaction.

SUDENAZ: The endpoints follow one pattern: Pydantic validates the input, friendly checks return four hundred or four-oh-nine, and every value goes into SQL as a parameter, never into the SQL string.

SALIH: The RAG pipeline is ordinary code: chunk text, index document, search and ask, small steps around the SQL from chapters two and three. And we never trust anything from the outside: the model gets a fallback chain and checked citations, its output is escaped before it reaches the page, and a test with a lying model proves it.

SALIH: Enough reading. In chapter six, I'll show you the running application, live.""")


def build(d):
    d.chapter = "Chapter 5 · Code walkthrough"
    divider(d)
    repo_tour(d)
    app_factory(d)
    database(d)
    schemas(d)
    create_document(d)
    list_documents(d)
    patch_update(d)
    errors_code(d)
    chunking_code(d)
    embeddings_code(d)
    retrieval_code(d)
    answer_code(d)
    llm_code(d)
    frontend_code(d)
    tests_code(d)
    chapter_recap(d)
