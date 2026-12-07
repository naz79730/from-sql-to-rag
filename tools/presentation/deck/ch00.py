"""Chapter 0 · Introduction"""
from layouts import *


def cover(d):
    sl = d.slide()
    x0 = 0.85
    text(sl, x0, 0.95, 6.3, 0.35, "IT ELECTIVE IV: TEAM PROJECT  ·  TECHNICAL PRESENTATION", 12, T["blue"], True)
    text(sl, x0, 1.45, 6.4, 1.9, [[("From SQL", {})], [("to RAG", {"color": T["blue"]})]], 60, T["fg"], True,
         spacing=0.9)
    text(sl, x0, 3.35, 5.9, 1.0,
         "Building an AI Document Assistant with PostgreSQL, pgvector and a local language model",
         19, T["muted"], spacing=1.1)
    for i, (nm, sid, col) in enumerate([("Sudenaz", "79730", T["blue"]), ("Salih", "79732", T["amber"])]):
        xx = x0 + i * 2.55
        rbox(sl, xx, 4.75, 2.35, 0.62, r=0.31, fill=T["card"], line=T["line"])
        circle(sl, xx + 0.33, 5.06, 0.42, fill=col)
        text(sl, xx + 0.12, 4.85, 0.42, 0.42, nm[0], 14, "FFFFFF", True, align="c", anchor="m")
        text(sl, xx + 0.62, 4.79, 1.7, 0.3, nm, 14, T["fg"], True)
        text(sl, xx + 0.62, 5.06, 1.7, 0.3, f"Student ID {sid}", 10.5, T["muted"])
    text(sl, x0, 6.7, 6.4, 0.3, "Vistula University  ·  IT Elective IV: Team Project (CYI5SE008-PDW)  ·  2026Z", 11, T["muted"])

    def art():
        rbox(sl, 7.4, 0.8, 5.3, 5.9, r=0.35, gradient=("EEF4FF", "F5EEFF"), angle=45)
        embedding_space(sl, 7.6, 1.0, 4.9, 5.5, [T["blue"], T["amber"], T["green"]], T["blue"], seed=3, n=90)
    image_or(sl, "cover", 7.4, 0.8, 5.3, 5.9, art)
    notes(sl, """SUDENAZ: Hello everyone, and welcome. This is our technical presentation for the IT Elective IV: Team Project course at Vistula University. My name is Sudenaz, student number 79730.

SALIH: And I'm Salih, student number 79732. Over the next two hours, we will build a complete AI document assistant together: an application that answers questions about your own documents, and shows exactly where every answer comes from.

SUDENAZ: We will start from the very foundations, relational databases and SQL. Then, step by step, we will arrive at retrieval-augmented generation, or RAG, which is one of the most important patterns in modern AI applications. You don't need any previous experience with AI. If you know what a table is, you can follow along.""")


def what_we_build(d):
    sl = d.slide()
    header(d, sl, "What we are going to build", "An assistant that answers from your documents — and proves it.")
    bullets(sl, 0.7, 2.35, 5.2, 3.6, [
        ("Add", "policies, lecture notes or manuals."),
        ("Ask", "a question in plain English."),
        ("Retrieve", "the most relevant passages first."),
        ("Answer", "with numbered citations to the source."),
        ("Refuse", "honestly when the documents don't say."),
    ], size=17, gap=14)
    # chat mock
    card(sl, 6.35, 2.2, 6.28, 3.5, r=0.2)
    rbox(sl, 6.35, 2.2, 6.28, 0.5, r=0.2, fill="F3F4F6")
    box(sl, 6.35, 2.5, 6.28, 0.2, fill="F3F4F6")
    for i, c in enumerate(("FF5F57", "FEBC2E", "28C840")):
        circle(sl, 6.62 + i * 0.22, 2.45, 0.12, fill=c)
    text(sl, 7.4, 2.3, 4, 0.3, "Document Assistant · from-sql-to-rag.onrender.com", 11, T["muted"], True)
    rbox(sl, 8.55, 2.88, 3.85, 0.55, r=0.2, fill=T["blue"])
    text(sl, 8.7, 2.88, 3.6, 0.55, "How much time off do I get per year?", 12, "FFFFFF", anchor="m")
    rbox(sl, 6.6, 3.62, 5.8, 1.1, r=0.16, fill="F8FAFC", line=T["line"])
    text(sl, 6.8, 3.72, 5.45, 1.3, [
        [("Full-time employees receive ", {}), ("26 days", {"bold": True}), (" of paid vacation per year ", {}),
         ("[1]", {"bold": True, "color": T["blue"]}), (". At most 5 unused days can be carried over ", {}),
         ("[1]", {"bold": True, "color": T["blue"]}), (".", {})]], 12.5, T["fg"], spacing=1.12)
    for i, (lab, src) in enumerate([("[1]", "Vacation and Leave · 0.70"), ("—", "3 more passages · not used")]):
        xx = 6.6 + i * 2.95
        rbox(sl, xx, 4.95, 2.8, 0.42, r=0.21, fill=T["soft"])
        text(sl, xx, 4.95, 2.8, 0.42, [[(lab + "  ", {"bold": True, "color": T["blue"]}), (src, {})]], 10.5,
             T["fg"], align="c", anchor="m")
    key_idea(sl, "Every answer is grounded in retrieved text, and every claim points to its source.", y=6.3)
    notes(sl, """SALIH: Let's look at the destination first. This is a real question to our application. A user adds documents, for example company policies, lecture notes or technical manuals. Then they simply ask a question in plain English.

SALIH: The important part is what happens next. The assistant does not guess. First, it searches the stored documents and finds the passages that are most relevant to the question. Only then does it ask a language model to write an answer, and the model is instructed to use only those passages. That is why every claim in the answer has a numbered citation, pointing back to the exact passage it came from.

SUDENAZ: And just as important: when the documents do not contain the answer, the assistant says so, instead of inventing something that sounds convincing. Behind this simple screen there is a relational database, a vector index, a REST API and a language model running on a normal laptop. By the end of this presentation, you will understand every one of those parts, and you will be able to build it yourself.""")


def objectives(d):
    sl = d.slide()
    header(d, sl, "Learning objectives", "After this tutorial you will be able to…")
    items = [
        ("Model data relationally", "Tables, keys, relationships, joins and transactions.", T["blue"]),
        ("Write practical SQL", "CRUD, aggregation, indexes and reading query plans.", T["blue"]),
        ("Explain embeddings", "How meaning becomes a vector, and how we compare vectors.", T["amber"]),
        ("Search by meaning in SQL", "pgvector types, distance operators and HNSW indexes.", T["amber"]),
        ("Build a RAG pipeline", "Chunking, retrieval, prompting, citations and refusals.", T["amber"]),
        ("Test and evaluate it", "Automated tests, retrieval metrics and failure cases.", T["green"]),
    ]
    for i, (t, desc, col) in enumerate(items):
        cx, cy = 0.7 + (i % 3) * 4.05, 2.3 + (i // 3) * 2.0
        card(sl, cx, cy, 3.83, 1.75)
        number_badge(sl, cx + 0.5, cy + 0.5, i + 1, col)
        text(sl, cx + 0.25, cy + 0.85, 3.4, 0.4, t, 16.5, T["fg"], True)
        text(sl, cx + 0.25, cy + 1.2, 3.4, 0.5, desc, 12, T["muted"], spacing=1.05)
    for j, (lab, col) in enumerate([("Databases & SQL", T["blue"]), ("AI & retrieval", T["amber"]),
                                    ("Engineering quality", T["green"])]):
        circle(sl, 0.82 + j * 2.4, 6.5, 0.16, fill=col)
        text(sl, 0.98 + j * 2.4, 6.36, 2.2, 0.3, lab, 11.5, T["muted"])
    notes(sl, """SUDENAZ: Here is what you should be able to do at the end of this tutorial. We grouped the six objectives by colour.

SUDENAZ: The blue ones are about data. First, you will be able to model information relationally, with tables, keys and relationships, and keep it consistent with transactions. Second, you will write practical SQL: not only simple queries, but also aggregations, indexes, and reading a query plan to understand why a query is fast or slow.

SALIH: The orange objectives are about AI. You will be able to explain what an embedding is, and why two sentences with completely different words can still be close to each other. You will search by meaning directly inside PostgreSQL, using the pgvector extension. And you will build the full RAG pipeline: splitting documents into chunks, retrieving them, writing the prompt, and producing answers with citations.

SUDENAZ: The last objective, in green, is what turns a demo into real software: testing and evaluation. We will measure how good our retrieval really is, and we will look closely at the cases where it fails.""")


ROADMAP = [
    (0, "Introduction", "both", 10), (1, "Why RAG?", "salih", 8),
    (2, "Relational databases & SQL", "sude", 16), (3, "Embeddings & vector search", "salih", 13),
    (4, "Architecture & design", "both", 20), (5, "Code walkthrough", "both", 20),
    (6, "Live demo", "salih", 15), (7, "Deployment, testing & troubleshooting", "sude", 15),
    (8, "Limits, summary & references", "both", 10),
]


def roadmap(d):
    sl = d.slide()
    header(d, sl, "Roadmap", "Nine chapters, about two hours. Each chapter builds on the previous one.")
    for i, (n, t, who, mins) in enumerate(ROADMAP):
        col_x = 0.7 + (i // 5) * 6.05
        y = 2.3 + (i % 5) * 0.8
        name, col = PRESENTER[who]
        card(sl, col_x, y, 5.85, 0.66, shadow_=False)
        text(sl, col_x + 0.2, y, 0.7, 0.66, f"{n:02d}", 18, col, True, anchor="m")
        text(sl, col_x + 0.95, y, 3.3, 0.66, t, 14 if len(t) > 30 else 15, T["fg"], True, anchor="m")
        text(sl, col_x + 4.1, y, 0.9, 0.66, f"{mins} min", 11, T["muted"], align="r", anchor="m")
        rbox(sl, col_x + 5.05, y + 0.2, 0.65, 0.26, r=0.13, fill=col, alpha=0.15)
        text(sl, col_x + 5.05, y + 0.2, 0.65, 0.26, {"both": "Both"}.get(who, name), 8.5, col, True,
             align="c", anchor="m")
    key_idea(sl, "Data first, then AI: good retrieval is built on well-modelled data.", y=6.4)
    notes(sl, """SALIH: This is our roadmap. There are nine chapters, about two hours in total, and the order is deliberate.

SALIH: After this introduction, I will explain in chapter one why RAG exists at all, and which problem of language models it solves. Then Sudenaz takes over for chapter two, relational databases and SQL, because everything we build later stands on that data model.

SALIH: In chapter three I move to the AI side: embeddings and vector search, the technique that lets a database search by meaning instead of by words.

SUDENAZ: Chapters four and five are the engineering core. In chapter four we design the system together: the database schema, the RAG pipeline and the API contract. In chapter five we walk through the actual source code. Chapter six is a live demonstration of the running application, including the cases where it should refuse to answer.

SUDENAZ: In chapter seven I deploy the application for free on the internet, show how we test and evaluate it with real numbers, and how to troubleshoot it. And in chapter eight we talk honestly about its limitations, summarise what we learned, and list the references. The key idea of the whole structure is at the bottom of the slide: data first, then AI.""")


def stack(d):
    sl = d.slide()
    header(d, sl, "Free to run — on your laptop and online",
           "No paid service anywhere. A normal laptop with 8 GB of RAM is enough to run all of it locally.")
    items = [
        ("Python 3.11 + FastAPI", "REST API, validation, async", T["blue"], "Backend"),
        ("PostgreSQL 16 + pgvector", "Relational data and vectors in one place", T["blue"], "Database"),
        ("Ollama", "Runs the language model and the embedding model locally", T["amber"], "AI runtime"),
        ("llama3.2 · nomic-embed-text", "3B chat model · 768-dimensional embeddings", T["amber"], "Models"),
        ("HTML · CSS · JavaScript", "A small, dependency-free web client", T["green"], "Frontend"),
        ("pytest · Render · Supabase", "37 automated tests · a free public demo", T["green"], "Quality & hosting"),
    ]
    for i, (t, desc, col, lab) in enumerate(items):
        cx, cy = 0.7 + (i % 3) * 4.05, 2.3 + (i // 3) * 1.85
        card(sl, cx, cy, 3.83, 1.6)
        box(sl, cx, cy + 0.3, 0.06, 1.0, fill=col)
        text(sl, cx + 0.3, cy + 0.2, 3.3, 0.3, lab.upper(), 10, col, True)
        text(sl, cx + 0.3, cy + 0.5, 3.4, 0.45, t, 16, T["fg"], True)
        text(sl, cx + 0.3, cy + 0.95, 3.4, 0.55, desc, 12, T["muted"], spacing=1.05)
    key_idea(sl, "All source code, data and instructions are in our GitHub repository: clone it and follow along.",
             y=6.1, color=T["green"], label="Follow along")
    notes(sl, """SUDENAZ: One promise before we start: everything in this tutorial is free. You can run all of it on your own computer, without any paid service. We developed and tested it on a laptop with eight gigabytes of memory.

SUDENAZ: The backend is written in Python with FastAPI, which gives us a clean REST API with automatic validation. Our data lives in PostgreSQL, together with the pgvector extension, so relational data and vectors are stored in the same database. Locally, a small Python package even starts PostgreSQL for you, so there is nothing to install by hand.

SALIH: For the AI part we use Ollama, a free tool that runs open models locally. We use a small chat model, llama 3.2 with three billion parameters, and an embedding model called nomic embed text. The frontend is plain HTML, CSS and JavaScript, so there is no build step.

SALIH: For quality, we have thirty-seven automated tests with pytest. And because a local model cannot be hosted for free, the public demo uses the same code with free hosted services: Render for the application, Supabase for the database, and the free tier of Google's Gemini for the models.

SUDENAZ: All the source code, the sample documents and the exact instructions are in our GitHub repository, and the live demo is linked there too. We recommend cloning it now; the next slide shows exactly how.""")


def build(d):
    d.chapter = "Introduction"
    cover(d)
    what_we_build(d)
    objectives(d)
    audience(d)
    roadmap(d)
    running_example(d)
    stack(d)
    run_it(d)


def audience(d):
    sl = d.slide()
    header(d, sl, "Who this tutorial is for", "No AI background needed — if you know what a table is, you can follow.")
    cols = [("YOU SHOULD KNOW", T["green"], [
                ("Basic SQL:", "SELECT, WHERE, a simple JOIN."),
                ("Reading Python:", "functions, lists, dictionaries."),
                ("HTTP basics:", "GET and POST, status codes, JSON.")]),
            ("YOU DON'T NEED", T["amber"], [
                ("Machine learning", "or statistics."),
                ("A GPU", "or a paid cloud account."),
                ("Experience with LLMs", "— we start from zero in chapter 1.")]),
            ("TO RUN IT YOURSELF", T["blue"], [
                ("Python 3.11+", "and Git."),
                ("8 GB of RAM;", "PostgreSQL starts by itself."),
                ("Ollama", "for local models — or just use the live demo.")])]
    for i, (lab, col, items) in enumerate(cols):
        x = 0.7 + i * 4.05
        card(sl, x, 2.2, 3.83, 3.85)
        box(sl, x, 2.2, 3.83, 0.07, fill=col)
        text(sl, x + 0.25, 2.42, 3.4, 0.3, lab, 11, col, True)
        bullets(sl, x + 0.25, 2.85, 3.4, 3.1, items, size=13.5, gap=12, dot=col)
    key_idea(sl, "Every chapter starts from the basics and ends with working code you can run.", y=6.3,
             color=T["green"], label="Promise")
    notes(sl, """SALIH: Who is this tutorial for? We wrote it for students and developers who know the basics of databases, but have never built an AI application.

SALIH: You should know basic SQL: select, where, and a simple join. You should be able to read Python: functions, lists and dictionaries. And it helps to know the basics of HTTP: what GET and POST are, what a status code is, and what JSON looks like.

SUDENAZ: What you don't need: no machine learning, no statistics, no GPU and no paid cloud account. And no experience with language models; Salih starts from zero in chapter one.

SUDENAZ: If you want to run everything yourself, you need Python three point eleven or newer, Git, and a laptop with eight gigabytes of memory. PostgreSQL is started automatically by a Python package, and Ollama runs the local models. If you don't want to install anything, you can follow the whole tutorial with our live demo in the browser. Our promise: every chapter starts from the basics and ends with working code you can run.""")


def running_example(d):
    sl = d.slide()
    header(d, sl, "Our running example: Lumen Labs", "A fictional software company in Warsaw — and its documents.")
    groups = [("Lumen Labs Handbook", T["blue"], ["Remote Work Policy", "Vacation and Leave", "Expense Reimbursement",
                                                 "Information Security Basics", "Onboarding Checklist"]),
              ("Database Notes", T["amber"], ["Relational Model Basics", "Indexes and EXPLAIN",
                                              "Vector Search with pgvector"])]
    for g, (name, col, docs) in enumerate(groups):
        x = 0.7 + g * 2.95
        text(sl, x, 2.2, 2.8, 0.32, name.upper(), 10.5, col, True)
        text(sl, x, 2.5, 2.8, 0.3, f"{len(docs)} documents", 10, T["muted"])
        for k, t in enumerate(docs):
            y = 2.9 + k * 0.62
            rbox(sl, x, y, 2.8, 0.52, r=0.08, fill=col, alpha=0.08)
            text(sl, x + 0.15, y, 2.6, 0.52, t, 12, T["fg"], anchor="m")
    card(sl, 6.7, 2.2, 5.93, 3.85)
    text(sl, 6.95, 2.35, 5.5, 0.3, "QUESTIONS WE WILL ASK", 10.5, T["green"], True)
    qs = [("How much time off do I get per year?", "answered · 26 days"),
          ("I clicked a strange link in an e-mail. Who do I tell?", "answered · within one hour"),
          ("Can I work from home?", "answered · up to 3 days a week"),
          ("How many parking spaces does the office have?", "refused — until we add it"),
          ("Who is the CEO of Lumen Labs?", "refused · not in the documents")]
    for i, (q, a) in enumerate(qs):
        yy = 2.8 + i * 0.64
        text(sl, 6.95, yy, 5.5, 0.32, "“" + q + "”", 12, T["fg"], True)
        text(sl, 6.95, yy + 0.29, 5.5, 0.3, a, 10.5, T["muted"])
    key_idea(sl, "8 short documents → 16 chunks: small enough to check every answer by hand.", y=6.3,
             label="Why so small?")
    notes(sl, """SUDENAZ: Throughout the tutorial we use one running example: Lumen Labs, a fictional software company with an office in Warsaw. It's fictional on purpose, so our data contains no real personal or company information.

SUDENAZ: There are two collections. The Lumen Labs handbook has five documents: the remote work policy, vacation and leave, expense reimbursement, information security basics, and an onboarding checklist. The second collection, database notes, contains three of our own study notes: the relational model, indexes and EXPLAIN, and vector search with pgvector.

SALIH: On the right are some questions we will ask the assistant. How much time off do I get per year? Twenty-six days. I clicked a strange link in an e-mail, who do I tell? The security team, within one hour. Can I work from home? Up to three days a week. And two questions it should refuse: the parking spaces, at least until we add a document about parking in the live demo, and who the CEO is.

SALIH: Why is the data so small? Eight short documents become sixteen chunks. That's small enough that we can check every single answer by hand, which is exactly what you want when you are learning, and when you are evaluating.""")


def run_it(d):
    sl = d.slide()
    header(d, sl, "Follow along: run it in five minutes", "examples/document-assistant/README.md — or simply open the live demo.")
    code_panel(sl, 0.7, 2.2, 7.4, 3.95, """git clone https://github.com/naz79730/from-sql-to-rag
cd from-sql-to-rag/examples/document-assistant
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

python -m scripts.init_db --seed        # tables + test data
uvicorn app.main:app --reload           # http://localhost:8000

curl -X POST localhost:8000/api/index   # chunk + embed
pytest -v                               # 37 tests, no model needed""", size=11, label="terminal", lang="txt",
               spacing=1.1)
    for i, (t, s, col) in enumerate([
            ("Local models", "ollama pull nomic-embed-text · ollama pull llama3.2:3b", T["amber"]),
            ("No install at all?", "from-sql-to-rag.onrender.com — the same app, online.", T["green"]),
            ("API documentation", "/docs — try every endpoint in the browser.", T["blue"]),
            ("Everything in one repo", "code, SQL, tests, slides, notes and the video tooling.", T["violet"])]):
        callout(sl, 8.4, 2.2 + i * 0.98, 4.23, i + 1, t, s, col, h=0.95)
    key_idea(sl, "Pause the video after each chapter and run its code — that's how it sticks.", y=6.3,
             color=T["green"], label="Tip")
    notes(sl, """SUDENAZ: The last slide of the introduction: how to follow along. These are the exact commands. Clone our repository, go into the example folder, create a virtual environment and install the requirements. Then initialise the database with the test data, and start the application with uvicorn. It runs on localhost port eight thousand. One request to the index endpoint splits the documents into chunks and embeds them, and pytest runs all thirty-seven tests, without any AI model.

SALIH: For the local models, install Ollama and pull two free models: nomic embed text for the embeddings, and llama three point two with three billion parameters for the answers. If you don't want to install anything, the same application runs online at from dash sql dash to dash rag dot onrender dot com, and the API documentation is at slash docs.

SALIH: Everything is in one repository: the code, the SQL, the tests, the slides with these speaker notes, and even the tooling we used to produce this video. Our tip: pause the video after each chapter and run its code. That's how it sticks. And now, let's start with the question: why do we need RAG at all?""")
