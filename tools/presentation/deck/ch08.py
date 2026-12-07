"""Chapter 8 · Limits, summary & references (Sudenaz & Salih)."""
from layouts import *

G = T["green"]
B = T["blue"]
A = T["amber"]
R = T["red"]
V = T["violet"]

REFERENCES = [
    "Lewis, P. et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. NeurIPS 2020. "
    "arxiv.org/abs/2005.11401",
    "Gao, Y. et al. (2023). Retrieval-Augmented Generation for Large Language Models: A Survey. "
    "arxiv.org/abs/2312.10997",
    "Ji, Z. et al. (2023). Survey of Hallucination in Natural Language Generation. ACM Computing Surveys 55(12).",
    "Malkov, Y. A. & Yashunin, D. A. (2020). Efficient and Robust Approximate Nearest Neighbor Search Using "
    "Hierarchical Navigable Small World Graphs. IEEE TPAMI 42(4).",
    "Cormack, G. V., Clarke, C. L. A. & Büttcher, S. (2009). Reciprocal Rank Fusion Outperforms Condorcet and "
    "Individual Rank Learning Methods. SIGIR 2009.",
    "Nussbaum, Z. et al. (2024). Nomic Embed: Training a Reproducible Long Context Text Embedder. "
    "arxiv.org/abs/2402.01613",
    "Manning, C. D., Raghavan, P. & Schütze, H. (2008). Introduction to Information Retrieval. Cambridge "
    "University Press.",
    "PostgreSQL 16 Documentation — postgresql.org/docs/16 (full-text search, indexes, EXPLAIN).",
    "pgvector — github.com/pgvector/pgvector",
    "FastAPI — fastapi.tiangolo.com · psycopg 3 — psycopg.org/psycopg3",
    "Ollama — ollama.com · Gemini API — ai.google.dev",
    "Render — render.com/docs · Supabase — supabase.com/docs",
]


def divider(d):
    sl = section(d, 8, "Limits, summary & references",
                 "What our assistant can't do yet, what we learned, and where to read more.", "both", 10)
    notes(sl, """SUDENAZ: Chapter eight, the last one. We have built, tested and deployed a complete document assistant. In this chapter we are honest about its limits, show when RAG is the right tool and when it isn't, summarise what we learned on the way from SQL to RAG, and give you the references to go further.""")


def limits(d):
    sl = d.slide()
    header(d, sl, "Honest limits of our assistant", "What a production system would need — and what we deliberately left out.", R)
    items = [
        ("No user accounts", "Anyone can add documents to the demo. Real use: authentication and per-user data "
                             "(e.g. Supabase row-level security).", R),
        ("No conversation memory", "Every question is answered on its own; “and for part-time staff?” has no "
                                   "context.", R),
        ("Plain text only", "No PDF, Word or scanned documents — ingestion of real files needs parsing and OCR.", A),
        ("Simple chunking", "Paragraphs up to 700 characters; tables and long lists can be cut badly.", A),
        ("Small models, English", "llama3.2:3b reasons less well; the seed data and prompt are English only.", B),
        ("Free tiers", "Cold start after 15 idle minutes, API quotas, a paused database after 7 inactive days.", B),
    ]
    for i, (t, s, col) in enumerate(items):
        x = 0.7 + (i % 2) * 6.08
        y = 2.2 + (i // 2) * 1.32
        card(sl, x, y, 5.85, 1.18)
        box(sl, x, y + 0.25, 0.06, 0.68, fill=col)
        text(sl, x + 0.3, y + 0.12, 5.4, 0.35, t, 14.5, T["fg"], True)
        text(sl, x + 0.3, y + 0.5, 5.4, 0.65, s, 11.5, T["muted"], spacing=1.05)
    key_idea(sl, "Knowing the limits is part of the result: each one is a clear next step, not a hidden flaw.",
             y=6.3, color=R)
    notes(sl, """SUDENAZ: Let's start with the limits, because knowing them is part of the result.

SUDENAZ: First, there are no user accounts. Anyone can add documents to the public demo, which is fine for a tutorial, but a real system needs authentication and separate data per user. With Supabase, row-level security in PostgreSQL would be the natural next step. Second, there is no conversation memory: every question is answered on its own, so a follow-up like "and for part-time staff?" has no context.

SALIH: Third, we only accept plain text and Markdown. Real companies have PDFs, Word files and scans, which need parsing and sometimes OCR. Fourth, our chunking is simple: paragraphs up to seven hundred characters, which can cut tables or long lists badly. Fifth, the small local model reasons less well than large models, and our data and prompt are English only. And sixth, the free tiers have limits: the cold start, API quotas, and Supabase pauses a free database after seven inactive days.

SUDENAZ: None of these is a hidden flaw. Each one is a clear, known next step.""")


def when_rag(d):
    sl = d.slide()
    header(d, sl, "When is RAG the right tool?", "RAG is one option among several — choose by the kind of question.", A)
    rows = [("Exact lookups: “orders of customer 42”", "SQL", "structured data, exact answer, no AI needed"),
            ("Search by words: product codes, names", "full-text search", "fast, exact, explainable"),
            ("Questions about changing documents", "RAG", "fresh knowledge, citations, refusals"),
            ("A style, format or skill to learn", "fine-tuning", "changes behaviour, not facts"),
            ("A few short documents, one-off", "long context", "just put the text in the prompt"),
            ("Decisions with legal or medical impact", "RAG + human", "the citation is checked by a person")]
    result_table(sl, 0.7, 2.2, 11.93, ["situation", "best tool", "why"], rows, widths=[5.0, 2.2, 4.7], size=11.5,
                 row_h=0.5)
    key_idea(sl, "Start with SQL; add RAG when users ask in their own words about documents that change.", y=6.3,
             color=A)
    notes(sl, """SALIH: In chapter one we compared prompting, fine-tuning and RAG. Now that we have built a RAG system, let's make that decision practical.

SALIH: If the question is an exact lookup, like the orders of customer forty-two, use SQL. There is no reason to involve a language model. If users search by exact words, like product codes or names, full-text search is fast and explainable, as we saw in chapter two.

SUDENAZ: RAG is the right tool for questions about documents that change, when users ask in their own words, and when you need citations and honest refusals. Fine-tuning is for teaching a model a style, a format or a skill, not facts. For a few short documents used once, you can simply put the whole text into the prompt. And for decisions with legal or medical impact, RAG should support a human, who checks the citations.

SUDENAZ: That's the title of our tutorial in one sentence: start with SQL, and add RAG when users ask in their own words about documents that change.""")


def next_steps(d):
    sl = d.slide()
    header(d, sl, "Where to go next", "Extensions, ordered from easy to ambitious — all possible with the same architecture.", G)
    items = [("Easy", G, ["Show the chunk text on hover", "Turkish / Polish embeddings + prompt",
                          "More evaluation questions from the history"]),
             ("Medium", A, ["Upload PDF and Word (parsing)", "A reranker after hybrid search",
                            "Streaming answers token by token"]),
             ("Ambitious", R, ["Users, login, row-level security", "Background indexing queue",
                               "Faithfulness check per sentence"])]
    for i, (lab, col, lines_) in enumerate(items):
        x = 0.7 + i * 4.05
        card(sl, x, 2.2, 3.83, 3.0)
        box(sl, x, 2.2, 3.83, 0.07, fill=col)
        text(sl, x + 0.25, 2.4, 3.4, 0.35, lab.upper(), 11, col, True)
        for k, ln in enumerate(lines_):
            y = 2.85 + k * 0.72
            circle(sl, x + 0.38, y + 0.2, 0.16, fill=col)
            text(sl, x + 0.6, y, 3.1, 0.6, ln, 13, T["fg"], spacing=1.05)
    text(sl, 0.7, 5.4, 11.9, 0.7, [[("Every extension fits an existing part: ", {"bold": True}),
                                    ("ingestion (chunking.py), retrieval (retrieval.py), the RAG step (answer.py), the "
                                     "API (routers/) or the database (sql/).", {})]], 12.5, T["fg"], spacing=1.1)
    key_idea(sl, "A clear architecture makes the next feature a small change in one place.", y=6.3, color=G)
    notes(sl, """SUDENAZ: If you want to continue with this project, here are extensions, from easy to ambitious.

SUDENAZ: Easy ones: show the chunk text when you hover over a citation, switch to multilingual embeddings so you can ask in Turkish or Polish, and turn questions from the history into more evaluation questions. Medium: upload PDF and Word files, add a reranker that reorders the hybrid results with a stronger model, and stream answers token by token.

SALIH: And the ambitious ones: user accounts with login and row-level security, a background queue for indexing large uploads, and a faithfulness check that verifies every sentence against its cited passage.

SALIH: What matters is the sentence below the cards. Every extension fits into an existing part of our architecture: ingestion, retrieval, the RAG step, the API, or the database. That's what a clear architecture gives you: the next feature is a small change in one place.""")


def journey(d):
    sl = d.slide()
    header(d, sl, "From SQL to RAG — the whole journey", "Eight chapters, one idea: retrieval quality is a data problem.", B)
    steps = [("1", "Why RAG?", "models don't know your data", A),
             ("2", "SQL", "tables, keys, joins, indexes", B),
             ("3", "Vectors", "meaning as numbers in SQL", A),
             ("4", "Design", "5 tables, 2 flows, contracts", G),
             ("5", "Code", "small functions around SQL", G),
             ("6", "Demo", "cited, refused, updated", A),
             ("7", "Evidence", "37 tests, 20/20 live", B)]
    for i, (n, t, s, col) in enumerate(steps):
        x = 0.7 + i * 1.72
        circle(sl, x + 0.75, 2.75, 0.9, fill=col)
        text(sl, x + 0.3, 2.3, 0.9, 0.9, n, 24, "FFFFFF", True, align="c", anchor="m")
        if i < len(steps) - 1:
            line(sl, x + 1.25, 2.75, x + 1.97, 2.75, T["line"], 2)
        text(sl, x, 3.35, 1.5, 0.35, t, 14, T["fg"], True, align="c")
        text(sl, x, 3.72, 1.5, 0.8, s, 10.5, T["muted"], align="c", spacing=1.05)
    card(sl, 0.7, 4.75, 11.93, 1.35, fill="F5F8FF", shadow_=False)
    text(sl, 0.95, 4.85, 11.4, 1.2, [
        [("The assistant is a SQL application with two model calls. ", {"bold": True}),
         ("Documents, chunks, vectors, citations and history live in five PostgreSQL tables; retrieval is one SQL "
          "query; the language model only reads the passages we give it — and our code checks what it writes.", {})]],
        13, T["fg"], spacing=1.12)
    key_idea(sl, "Good RAG = well-modelled data + good retrieval + a strict prompt + checks + measurement.", y=6.3,
             color=B)
    notes(sl, """SALIH: Let's look back at the whole journey. In chapter one we saw why RAG exists: a language model doesn't know your data, and it can invent answers. In chapter two Sudenaz built the foundation: tables, keys, joins, transactions and indexes, and showed the limit of keyword search. In chapter three we added meaning: embeddings, cosine similarity, pgvector and hybrid search, all in SQL.

SUDENAZ: In chapter four we designed the system: five tables, two flows and clear contracts. Chapter five showed that the code is a set of small functions around that SQL. In chapter six Salih showed the live application: cited answers, honest refusals, and new knowledge without retraining. And in chapter seven we collected the evidence: thirty-seven tests, and twenty of twenty correct results on the live demo.

SUDENAZ: If you remember one sentence, remember the one in the box. Our assistant is a SQL application with two model calls. Everything important lives in PostgreSQL, retrieval is one SQL query, and the model only reads what we give it, while our code checks what it writes.""")


def objectives_done(d):
    sl = d.slide()
    header(d, sl, "Learning objectives — revisited", "Where each objective from the introduction was covered.", G)
    rows = [("Model data relationally", "keys, relationships, joins, transactions", "2 · 4"),
            ("Write practical SQL", "CRUD, aggregation, windows, indexes, EXPLAIN", "2 · 5"),
            ("Explain embeddings", "vectors, cosine similarity, chunking", "3"),
            ("Search by meaning in SQL", "pgvector, <=>, HNSW, hybrid with RRF", "3 · 5"),
            ("Build a RAG pipeline", "retrieve, prompt, cite, refuse, store", "4 · 5 · 6"),
            ("Test and evaluate it", "tests, hit@k, answer evaluation, debugging", "7")]
    for i, (t, s, ch) in enumerate(rows):
        y = 2.2 + i * 0.66
        card(sl, 0.7, y, 11.93, 0.56, shadow_=False)
        circle(sl, 1.05, y + 0.28, 0.32, fill=G)
        text(sl, 0.89, y, 0.32, 0.56, "✓", 12, "FFFFFF", True, align="c", anchor="m")
        text(sl, 1.45, y, 3.9, 0.56, t, 14, T["fg"], True, anchor="m")
        text(sl, 5.4, y, 5.0, 0.56, s, 12, T["muted"], anchor="m")
        text(sl, 10.4, y, 2.0, 0.56, f"chapter {ch}", 11.5, G, True, align="r", anchor="m")
    key_idea(sl, "Everything is in the repository: clone it, run it, change it — and measure the effect.", y=6.3,
             color=G)
    notes(sl, """SUDENAZ: At the beginning we promised six learning objectives. Let's check them.

SUDENAZ: Modelling data relationally, with keys, relationships, joins and transactions: chapters two and four. Writing practical SQL, including aggregation, window functions, indexes and query plans: chapters two and five. Explaining embeddings and cosine similarity, and searching by meaning in SQL with pgvector, HNSW and hybrid search: chapters three and five.

SALIH: Building a complete RAG pipeline, with retrieval, prompting, citations and refusals: chapters four, five and six. And testing and evaluating it, from unit tests to answer evaluation and debugging: chapter seven.

SALIH: Everything we showed is in the repository. Our recommendation: clone it, run it, change one thing, like the chunk size or the prompt, and run the evaluation again. That's the best way to really learn it.""")


def how_made(d):
    sl = d.slide()
    header(d, sl, "Team, tools and transparency", "Who presents what, and how this tutorial was produced.", V)
    rows = [("Sudenaz · 79730", "2 SQL · 7 Deployment & testing"),
            ("Salih · 79732", "1 Why RAG · 3 Embeddings · 6 Live demo"),
            ("Both", "0 Intro · 4 Architecture · 5 Code · 8 Summary")]
    result_table(sl, 0.7, 2.2, 7.2, ["presenter", "chapters"], rows, widths=[1.9, 5.2], size=10.5, row_h=0.5,
                 label="WHO PRESENTS WHAT")
    text(sl, 0.7, 4.85, 7.2, 1.3, "Individual contributions to the repository are visible in its Git history. "
                                  "Salih's live browser test and his four evaluation questions are his own commits.",
         12, T["muted"], spacing=1.1)
    card(sl, 8.2, 2.2, 4.43, 3.95, fill="F7F3FF", shadow_=False)
    text(sl, 8.45, 2.35, 4.0, 0.3, "HOW IT WAS MADE", 10.5, V, True)
    text(sl, 8.45, 2.75, 3.95, 3.35, [
        [("AI assistance ", {"bold": True}), ("was used for code, slides and speaker notes, as the course allows.", {})],
        [("AI voices ", {"bold": True}), ("(Kokoro TTS, local) read our speaker notes.", {})],
        [("Avatars ", {"bold": True}), ("are illustrations made from our own photos.", {})],
        [("Every number ", {"bold": True}), ("was measured by running the code; scripts are in the repository.", {})],
    ], 11.5, T["fg"], spacing=1.1, after=8)
    key_idea(sl, "Transparency about tools is part of good engineering — and of honest teaching.", y=6.3, color=V)
    notes(sl, """SALIH: A short note on the team and on how this tutorial was produced. On the left you see who presents which chapter. The repository's Git history shows the individual contributions; for example, my browser test of the live demo and my four evaluation questions are my own commits.

SUDENAZ: And transparency about the tools. As the course allows, we used AI assistance for the code, the slides and the speaker notes. The voices you hear are AI voices from the open-source Kokoro model, running locally, reading our speaker notes, and the avatars are illustrations made from our own photos. Every number in this presentation was measured by running the code, and the scripts to reproduce them are in the repository.

SUDENAZ: We think being open about tools is part of good engineering, and of honest teaching.""")


def references(d):
    sl = d.slide()
    header(d, sl, "References", "Papers, books and documentation used in this tutorial.", B)
    half = (len(REFERENCES) + 1) // 2
    for col, refs in enumerate((REFERENCES[:half], REFERENCES[half:])):
        x = 0.7 + col * 6.08
        paras = []
        for k, r in enumerate(refs):
            n = k + 1 + col * half
            paras.append([(f"{n}.  ", {"bold": True, "color": B}), (r, {})])
        text(sl, x, 2.2, 5.85, 4.0, paras, 11, T["fg"], spacing=1.08, after=8)
    key_idea(sl, "All links are also in the README of our repository.", y=6.3, color=B)
    notes(sl, """SUDENAZ: These are our references. The first group are the scientific sources: the original RAG paper by Lewis and colleagues from twenty twenty, a survey of RAG for large language models, and a survey on hallucination. Then the papers behind the techniques we used: HNSW by Malkov and Yashunin, reciprocal rank fusion by Cormack, Clarke and Büttcher, and the Nomic embedding model. Manning, Raghavan and Schütze's Introduction to Information Retrieval is a great book for search and evaluation.

SALIH: The second group is documentation: PostgreSQL, pgvector, FastAPI and psycopg, Ollama and the Gemini API, and the Render and Supabase docs for the deployment. All links are also in the README of our repository.""")


def thanks(d):
    sl = d.slide()
    box(sl, 0, 0, 13.333, 7.5, fill="F5F8FF")
    text(sl, 0.85, 1.2, 8, 0.4, "THANK YOU", 13, B, True)
    text(sl, 0.85, 1.65, 9, 1.4, [[("Questions?", {})]], 54, T["fg"], True)
    for i, (lab, val, col) in enumerate([("Repository", "github.com/naz79730/from-sql-to-rag", B),
                                         ("Live demo", "from-sql-to-rag.onrender.com", G),
                                         ("API documentation", "from-sql-to-rag.onrender.com/docs", A)]):
        y = 3.35 + i * 0.75
        rbox(sl, 0.85, y, 6.6, 0.6, r=0.3, fill=T["card"], line=T["line"])
        circle(sl, 1.15, y + 0.3, 0.22, fill=col)
        text(sl, 1.4, y, 1.9, 0.6, lab, 12, T["muted"], True, anchor="m")
        text(sl, 3.25, y, 4.1, 0.6, val, 12.5, T["fg"], True, font=MONO, anchor="m")
    for i, (nm, sid, col) in enumerate([("Sudenaz", "79730", B), ("Salih", "79732", A)]):
        xx = 0.85 + i * 2.55
        rbox(sl, xx, 5.85, 2.35, 0.62, r=0.31, fill=T["card"], line=T["line"])
        circle(sl, xx + 0.33, 6.16, 0.42, fill=col)
        text(sl, xx + 0.12, 5.95, 0.42, 0.42, nm[0], 14, "FFFFFF", True, align="c", anchor="m")
        text(sl, xx + 0.62, 5.89, 1.7, 0.3, nm, 14, T["fg"], True)
        text(sl, xx + 0.62, 6.16, 1.7, 0.3, f"Student ID {sid}", 10.5, T["muted"])
    rbox(sl, 8.2, 1.2, 4.3, 5.27, r=0.35, gradient=("EEF4FF", "F5EEFF"), angle=45)
    embedding_space(sl, 8.4, 1.4, 3.9, 4.87, [T["blue"], T["amber"], T["green"]], T["blue"], seed=5, n=70)
    footer(d, sl)
    notes(sl, """SUDENAZ: That brings us to the end of our tutorial, From SQL to RAG. Thank you very much for watching.

SALIH: The repository with all the code, data, tests and documentation, the live demo and its API documentation are linked on this slide and in the README. Try it, break it, and improve it.

SUDENAZ: If you have questions, we are happy to answer them. Thank you, and goodbye.

SALIH: Goodbye!""")


def build(d):
    d.chapter = "Chapter 8 · Limits, summary & references"
    divider(d)
    limits(d)
    when_rag(d)
    next_steps(d)
    journey(d)
    objectives_done(d)
    how_made(d)
    references(d)
    thanks(d)
