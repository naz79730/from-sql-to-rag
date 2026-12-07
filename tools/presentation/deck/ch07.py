"""Chapter 7 · Deployment, testing & troubleshooting (Sudenaz).

Numbers come from doc/sql-output/pytest.out.txt, doc/manual-test-scenario.md, doc/search-comparison.md,
doc/rag-evaluation.md and doc/deployment.md (all recorded on 6 Dec 2026).
"""
from layouts import *

B = T["blue"]
A = T["amber"]
G = T["green"]
R = T["red"]
V = T["violet"]


def divider(d):
    sl = section(d, 7, "Deployment, testing & troubleshooting",
                 "How we know it works — every time, not just in the demo — and what to do when it doesn't.",
                 "sude", 15)
    notes(sl, """SUDENAZ: Chapter seven. Salih has just shown that the application works. But a demo proves that something worked once. In this chapter I'll show how we know it works every time: how we test it on four levels, how we measure the quality of retrieval and answers with real numbers, how we deployed it for free, and what to do when something goes wrong. Most of the problems on the troubleshooting slide are problems we really had while building this project.""")


def levels(d):
    sl = d.slide()
    header(d, sl, "Four levels of evidence", "Each level answers a different question — a RAG system needs all four.", B)
    rows = [("1", "Unit tests", "Is each building block correct?", "chunking: size, order, overlap", "4", G),
            ("2", "API & database tests", "Does the system keep its contract?", "status codes, constraints, cascade, citations",
             "33", G),
            ("3", "Evaluation", "Are retrieval and answers good?", "7 search questions · 20 RAG questions, real models",
             "27", A),
            ("4", "Manual & browser tests", "Does it work for a person?", "13-step curl scenario · 14-step demo · Salih's test",
             "3", B)]
    for i, (n, t, q, s, cnt, col) in enumerate(rows):
        y = 2.2 + i * 0.98
        w = 11.93 - i * 0.9
        x = 0.7 + i * 0.45
        rbox(sl, x, y, w, 0.85, r=0.12, fill=col, alpha=0.10 + 0.03 * i)
        number_badge(sl, x + 0.42, y + 0.425, n, col)
        text(sl, x + 0.85, y + 0.1, 3.2, 0.35, t, 15, T["fg"], True)
        text(sl, x + 0.85, y + 0.45, 3.2, 0.35, q, 11.5, T["muted"])
        text(sl, x + 4.2, y, w - 5.6, 0.85, s, 12.5, T["fg"], anchor="m")
        text(sl, x + w - 1.35, y, 1.15, 0.85, cnt, 22, col, True, align="r", anchor="m")
    text(sl, 10.4, 6.12 - 0.08, 2.2, 0.25, "tests · questions · scenarios", 9.5, T["muted"], align="r")
    key_idea(sl, "Tests prove the code is right; evaluation measures whether the AI is good. You need both.", y=6.3,
             color=B)
    notes(sl, """SUDENAZ: We collect evidence on four levels, and each level answers a different question.

SUDENAZ: Level one, unit tests: is each building block correct? We have four for the chunking function: size limit, order, overlap and long paragraphs. Level two, API and database tests: does the system keep its contract? Thirty-three tests send real HTTP requests to the application with a real PostgreSQL database, and check status codes, constraints, cascades and the citation logic.

SUDENAZ: Level three is different: evaluation. Tests can tell us that the code is correct, but not whether the answers are good. For that we run real models on question sets: seven questions for retrieval, and twenty questions for the complete RAG pipeline. And level four, manual and browser tests: does it work for a person? A thirteen-step curl scenario, the fourteen-step demo you have just seen, and Salih's own browser test of the live site.

SUDENAZ: The key idea: tests prove that the code is right, evaluation measures whether the AI is good. A RAG system needs both.""")


def running_tests(d):
    sl = d.slide()
    header(d, sl, "Level 1–2: automated tests", "One command, a real database, no AI model, under two seconds.", G)
    code_panel(sl, 0.7, 2.2, 6.3, 3.95, """$ cd examples/document-assistant
$ python -m pytest

tests/test_api.py ............       [ 32%]
tests/test_ask.py .........          [ 56%]
tests/test_chunking.py ....          [ 67%]
tests/test_hosting.py ....           [ 78%]
tests/test_search.py ........        [100%]

=========== 37 passed in 1.27s ===========""", size=11.5, label="doc/sql-output/pytest.out.txt", lang="txt",
               spacing=1.08)
    rows = [("PostgreSQL 16 + pgvector", "real", "SQL, constraints, cascades, HNSW"),
            ("FastAPI app + HTTP", "real", "TestClient → create_app()"),
            ("Embedding model", "fake", "hash of words → vector"),
            ("Chat model", "fake", "first matching passage + [n]"),
            ("Gemini HTTP API", "mocked", "429 → fallback test")]
    result_table(sl, 7.3, 2.2, 5.33, ["component", "in tests", "how"], rows, widths=[2.0, 0.85, 2.4], size=10,
                 row_h=0.46)
    text(sl, 7.3, 5.25, 5.33, 0.9, "Every test starts from empty tables (TRUNCATE … RESTART IDENTITY), so the tests "
                                   "are independent and can run in any order.", 11.5, T["muted"], spacing=1.1)
    key_idea(sl, "Fast, deterministic tests run on every change — that's what makes refactoring safe.", y=6.3, color=G)
    notes(sl, """SUDENAZ: Levels one and two run with one command: python minus m pytest. Thirty-seven tests, all passing, in about one to two seconds on a laptop. The output on the left is recorded in our repository.

SUDENAZ: The table on the right shows what is real and what is fake. PostgreSQL with pgvector is real: every SQL statement, every constraint, every cascade is really executed. The FastAPI application is real too; the test client sends HTTP requests to the app created by create app. Only the models are replaced. The fake embedder turns the words of a text into a vector with a hash function, and the fake chat model answers with the first passage that shares a word with the question, plus its citation number. The Gemini client is tested with a mocked HTTP API that answers four twenty-nine, to prove that the fallback chain works.

SUDENAZ: Every test starts from empty tables, so the tests don't depend on each other. Because they are fast and deterministic, we ran them after every change. That is what makes changing the code safe.""")


def db_tests(d):
    sl = d.slide()
    header(d, sl, "Testing the database rules through the API", "tests/test_api.py — constraints are part of the contract, so we test them.", G)
    code_panel(sl, 0.7, 2.2, 6.0, 3.95, """def test_cannot_delete_collection_that_has_documents(
        client, collection, document):
    r = client.delete(f"/api/collections/{collection['id']}")
    assert r.status_code == 409
    assert "still contains 1 document" in r.json()["error"]["message"]

def test_deleting_a_document_cascades_to_its_chunks(
        client, document, db_url):
    with psycopg.connect(db_url) as conn:
        conn.execute("INSERT INTO chunks (document_id, chunk_index,"
                     " content) VALUES (%s, 0, 'part')",
                     (document["id"],))
    assert client.delete(
        f"/api/documents/{document['id']}").status_code == 204
    with psycopg.connect(db_url) as conn:
        assert conn.execute("SELECT count(*) FROM chunks"
                            ).fetchone()[0] == 0""", size=10.5, label="tests/test_api.py (shortened)", lang="py",
               spacing=1.03)
    items = [("ON DELETE RESTRICT", "a collection with documents → 409 conflict", R),
             ("ON DELETE CASCADE", "deleting a document removes its chunks — checked with SQL", A),
             ("UNIQUE", "duplicate title in a collection → 409", B),
             ("CHECK / validation", "empty title, unknown field, k = 99 → 400", B),
             ("Stale chunks", "PATCH content → old chunks deleted", G)]
    for i, (t, s, col) in enumerate(items):
        callout(sl, 7.0, 2.2 + i * 0.79, 5.63, i + 1, t, s, col, h=0.77)
    key_idea(sl, "Test through the public API, then look into the database to confirm what really happened.", y=6.3,
             color=G)
    notes(sl, """SUDENAZ: Here are two of the database tests, because they show a useful technique. The first one is simple. A collection that still has documents cannot be deleted: the API must answer four-oh-nine, with a message saying that the collection still contains one document. That tests our ON DELETE RESTRICT rule from chapter four, through the public API.

SUDENAZ: The second test goes one step further. It inserts a chunk for a document directly with SQL, deletes the document through the API, and then opens its own database connection and counts the chunks. Zero. So we don't just trust that the API said two-oh-four; we check in the database that the cascade really happened.

SUDENAZ: On the right are the database rules we test this way: restrict, cascade, the unique title, the validation limits, and the removal of stale chunks when a document's content changes. The key idea: test through the public API, then look into the database to confirm what really happened.""")


def manual(d):
    sl = d.slide()
    header(d, sl, "Level 4: a manual API scenario, step by step", "doc/manual-test-scenario.md — 13 curl calls, expected vs actual.", B)
    rows = [("1", "List collections", "200", "200 ✓"), ("2", "Documents of collection 1, page of 2", "200", "200 ✓"),
            ("3", "Keyword search", "200", "200 ✓"), ("4", "Create a document", "201", "201 ✓"),
            ("5", "Read it back", "200", "200 ✓"), ("6", "Change one field (PATCH)", "200", "200 ✓"),
            ("7", "Empty title, unknown field", "400", "400 ✓"), ("8", "Unknown collection", "400", "400 ✓"),
            ("9", "Duplicate title", "409", "409 ✓"), ("10", "Delete non-empty collection", "409", "409 ✓"),
            ("11", "Delete the document", "204", "204 ✓"), ("12", "Read it again", "404", "404 ✓"),
            ("13", "Statistics per collection", "200", "200 ✓")]
    result_table(sl, 0.7, 2.15, 7.2, ["#", "step", "expected", "actual"], rows[:13], widths=[0.5, 4.3, 1.15, 1.15],
                 size=10, row_h=0.275)
    card(sl, 8.2, 2.15, 4.43, 1.95, shadow_=False)
    text(sl, 8.4, 2.25, 4.0, 0.3, "WHY MANUAL, IF WE HAVE TESTS?", 10.5, B, True)
    text(sl, 8.4, 2.6, 4.05, 1.45, "It documents the API for people: every request and the full response are in the "
                                   "file, so a reader can repeat it with copy and paste.", 11.5, T["fg"], spacing=1.1)
    card(sl, 8.2, 4.25, 4.43, 1.9, shadow_=False, fill="FFFBF2")
    text(sl, 8.4, 4.35, 4.0, 0.3, "BROWSER TEST BY SALIH", 10.5, A, True)
    text(sl, 8.4, 4.7, 4.05, 1.4, "All screens on the live site worked. One finding: an answer said “since Warsaw is "
                                  "a capital city” — knowledge that no document states.", 11.5, T["fg"], spacing=1.1)
    key_idea(sl, "Write the expected result down before you run the step — otherwise it isn't a test.", y=6.3, color=B)
    notes(sl, """SUDENAZ: Level four starts with a manual API scenario. Our file manual test scenario dot md contains thirteen curl commands, each with the expected status code, the actual status code, and the full response. The table summarises it. The happy path: list, filter, search, create, read, patch. Then the error cases: invalid input and an unknown collection give four hundred, a duplicate title and deleting a non-empty collection give four-oh-nine, and after deleting a document, reading it gives four-oh-four. Thirteen of thirteen as expected.

SUDENAZ: Why manual, if we have automated tests? Because this file documents the API for people. A reader can copy and paste every request and compare the response.

SUDENAZ: Salih also tested every screen of the live site in his browser and wrote his findings into the same file. Everything worked, and he found something interesting: an answer about the hotel limit said, since Warsaw is a capital city. That's true, but no document says it. We'll come back to that in a moment. And one rule for all manual testing: write the expected result down before you run the step. Otherwise it isn't a test.""")


def retrieval_eval(d):
    sl = d.slide()
    header(d, sl, "Level 3a: evaluating retrieval", "scripts/compare_search.py — 7 paraphrased questions, does the right document come back?", A)
    for i, (lab, vals, col) in enumerate([("CORRECT DOCUMENT RANKED FIRST · hit@1", ("1/7", "5/7", "5/7"), B),
                                          ("CORRECT DOCUMENT IN THE TOP 3 · hit@3", ("1/7", "7/7", "7/7"), G)]):
        y = 2.2 + i * 1.6
        card(sl, 0.7, y, 6.2, 1.4, shadow_=False)
        text(sl, 0.95, y + 0.12, 5.8, 0.3, lab, 10.5, col, True)
        for j, (m, v) in enumerate(zip(("keyword", "vector", "hybrid"), vals)):
            text(sl, 0.95 + j * 1.95, y + 0.45, 1.8, 0.55, v, 28, T["fg"] if j else T["muted"], True)
            text(sl, 0.95 + j * 1.95, y + 0.98, 1.8, 0.3, m, 11, T["muted"])
    text(sl, 0.7, 5.45, 6.2, 0.7, "hit@k = share of questions whose correct document is among the first k results.",
         11.5, T["muted"])
    bullets(sl, 7.2, 2.2, 5.43, 3.9, [
        ("Why hit@3 matters most:", "the RAG step gives the top passages to the model, so rank 2 or 3 is still enough."),
        ("Keyword fails on paraphrases:", "“time off” never appears; “vacation” does."),
        ("Vector misses are near misses:", "both wrong first places have the right document at rank 2–3."),
        ("Not-in-documents question:", "the best passage still scores 0.59 — retrieval can't refuse."),
    ], size=12.5, gap=8, dot=A)
    key_idea(sl, "Measure retrieval separately: if the right passage isn't retrieved, no prompt can save the answer.",
             y=6.3, color=A)
    notes(sl, """SUDENAZ: Level three, evaluation, has two parts. First, retrieval on its own. Salih showed these numbers in chapter three; now let's read them as evaluation metrics.

SUDENAZ: Hit at one is the share of questions where the correct document is ranked first. Hit at three: the correct document is among the first three results. With seven paraphrased questions, keyword search gets one of seven on both. Vector and hybrid search get five of seven at rank one, and seven of seven in the top three.

SUDENAZ: For RAG, hit at three matters most, because we give the top passages to the model. A correct passage in second place is still enough to answer. And the two misses of vector search are near misses: in both cases the right document is in second or third place.

SUDENAZ: The last point is the reason why we need part two. For a question that no document answers, the nearest passage still scored zero point five nine. Retrieval always returns something. And the key idea: measure retrieval separately. If the right passage isn't retrieved, no prompt can save the answer.""")


def rag_eval_method(d):
    sl = d.slide()
    header(d, sl, "Level 3b: evaluating answers", "scripts/evaluate_rag.py — 20 questions through POST /api/ask, checked automatically.", A)
    code_panel(sl, 0.7, 2.2, 6.6, 2.1, """[
  {"question": "How much time off do I get per year?",
   "expect": "Vacation and Leave", "facts": ["26"]},
  {"question": "How long do I have to report a lost laptop?",
   "expect": "Information Security Basics", "facts": ["24"]},
  {"question": "Does the company offer free lunch?",
   "expect": null, "facts": []}
]""", size=10.5, label="eval/questions.json (3 of 20)", lang="py", spacing=1.05)
    text(sl, 0.7, 4.45, 6.6, 1.7, [[("The set: ", {"bold": True}),
                                    ("15 answerable questions phrased with other words than the documents, 5 whose answer "
                                     "is in no document. Questions 1–16 by Sudenaz, 17–20 by Salih.", {})]], 12, T["fg"],
         spacing=1.1)
    for i, (t, s, col) in enumerate([
            ("Correct fact", "Not a refusal, and contains an expected fact (26, 31 March, …).", G),
            ("Correct citation", "The expected document is among the passages cited with [n].", B),
            ("Correct refusal", "Unanswerable → exactly “I don't know based on the documents.”", R),
            ("Latency", "Median and maximum time per question.", A)]):
        callout(sl, 7.6, 2.2 + i * 0.98, 5.03, i + 1, t, s, col, h=0.95)
    key_idea(sl, "Turn “the answers look good” into numbers a script can recompute after every change.", y=6.3, color=A)
    notes(sl, """SUDENAZ: The second part evaluates complete answers. Our question set is a simple JSON file. Each entry has a question, the document that should be cited, and one or more facts that must appear in the answer. For questions whose answer is in no document, expect is null.

SUDENAZ: We have twenty questions: fifteen answerable ones, phrased with other words than the documents, and five that no document answers. I wrote the first sixteen, and Salih added the last four, including the lost laptop and the free lunch question you see here.

SUDENAZ: The script sends every question to POST slash api slash ask, the same endpoint the interface uses, and checks four things. Correct fact: the answer is not a refusal and contains the expected fact. Correct citation: the expected document is among the cited passages. Correct refusal: an unanswerable question gets exactly our refusal sentence. And the latency per question.

SUDENAZ: The value of this is in the key idea. Instead of saying the answers look good, we have numbers that a script recomputes after every change to the prompt, the chunk size or the model.""")


def rag_eval_results(d):
    sl = d.slide()
    header(d, sl, "Results: three configurations, same quality", "doc/rag-evaluation.md — recorded on 6 December 2026.", A)
    rows = [("Local · Ollama llama3.2:3b + nomic-embed-text", "16", "12/12", "12/12", "4/4", "1.4 s / 3.0 s"),
            ("Local · Gemini 3.5 flash-lite + gemini-embedding-001", "16", "12/12", "12/12", "4/4", "1.6 s / 4.0 s"),
            ("Live demo · Render + Supabase + Gemini", "20", "15/15", "15/15", "5/5", "0.7 s / 8.5 s")]
    result_table(sl, 0.7, 2.2, 11.93, ["configuration", "questions", "correct fact", "correct citation", "refused",
                                       "median / max"], rows, widths=[5.0, 1.15, 1.45, 1.6, 1.05, 1.6], size=11,
                 row_h=0.52)
    for i, (big, lab, col) in enumerate([("100 %", "of answerable questions correct and cited", G),
                                         ("100 %", "of unanswerable questions refused", R),
                                         ("0", "errors in the live run (after the fallback chain)", B)]):
        x = 0.7 + i * 4.05
        card(sl, x, 4.55, 3.83, 1.55, shadow_=False)
        text(sl, x + 0.25, 4.65, 3.4, 0.7, big, 30, col, True)
        text(sl, x + 0.25, 5.35, 3.4, 0.7, lab, 11.5, T["muted"], spacing=1.1)
    key_idea(sl, "The pipeline makes the answers grounded — the model can be exchanged without losing quality.",
             y=6.3, color=A)
    notes(sl, """SUDENAZ: And here are the results. We ran the evaluation in three configurations. Locally with Ollama, the small llama model and the nomic embeddings: twelve of twelve answerable questions with the correct fact and the correct citation, four of four refusals, median one point four seconds. Locally with Gemini: the same twelve of twelve and four of four. And on the live demo, with all twenty questions including Salih's: fifteen of fifteen correct and cited, five of five refused, with a median of zero point seven seconds.

SUDENAZ: So on this test set, the quality does not depend on the model. A three-billion-parameter model on a laptop and a hosted model give the same results. That supports the main message of this tutorial: the pipeline, meaning good chunks, good retrieval, a strict prompt and the citation checks, is what makes the answers grounded.

SUDENAZ: One honest remark about the maximum of eight point five seconds on the live run. Nineteen of twenty answers took under two seconds; for that one question, the free model was most likely busy and the request was retried or passed to the next model in the chain. The answer was still correct.""")


def limits_of_numbers(d):
    sl = d.slide()
    header(d, sl, "What the numbers don't show", "Reading the answers, not only the scores.", R)
    items = [
        ("Extra commentary", "“Do not click on the link again …” — useful, but not in the passage. Fact and citation "
                             "were still correct, so the metric counts it as a pass.", R),
        ("World knowledge slips in", "“Since Warsaw is a capital city …” (Salih's browser test). True, but no "
                                     "document says that Warsaw is a capital.", R),
        ("Shorter than the source", "The demo answer omitted the 31 March deadline. Correct, but incomplete — the "
                                    "citation leads to the rest.", A),
        ("Small test set", "20 questions on 8 documents show that it works, not how well it scales to 10,000 "
                           "messy documents.", A),
    ]
    for i, (t, s, col) in enumerate(items):
        x = 0.7 + (i % 2) * 6.08
        y = 2.2 + (i // 2) * 1.95
        card(sl, x, y, 5.85, 1.75)
        box(sl, x, y + 0.3, 0.06, 1.15, fill=col)
        text(sl, x + 0.3, y + 0.2, 5.3, 0.35, t, 15, T["fg"], True)
        text(sl, x + 0.3, y + 0.62, 5.35, 1.1, s, 12, T["muted"], spacing=1.1)
    key_idea(sl, "Next steps: a faithfulness check per sentence, a larger question set, and real user questions.",
             y=6.3, color=R)
    notes(sl, """SUDENAZ: Perfect scores are a reason to look more closely, not to stop. When we read the answers one by one, we found four things the metrics don't show.

SUDENAZ: First, extra commentary. The small local model added "do not click on the link again" to the phishing answer. Good advice, but not in the passage. Because the fact and the citation were correct, the metric counts it as a pass. Second, world knowledge slips in, like Salih's Warsaw example: the model knew that Warsaw is a capital city and used that to apply the hotel rule. True, but not grounded in a document.

SUDENAZ: Third, answers can be shorter than the source. In the demo, the vacation answer left out the thirty-first of March deadline. Correct, but incomplete; the citation is what leads the user to the rest. And fourth, our set is small. Twenty questions on eight documents show that the pipeline works, not how it behaves with ten thousand messy documents.

SUDENAZ: The next steps would be a faithfulness check that flags sentences without a citation, a larger question set, and questions collected from real users, for example the refused questions from the history.""")


def deploy_steps(d):
    sl = d.slide()
    header(d, sl, "Deploying for free: four steps", "doc/deployment.md — about 15 minutes, no credit card.", B)
    steps = [("1", "Gemini API key", "aistudio.google.com → Create API key. Keep it secret.", A),
             ("2", "Supabase project", "Frankfurt region, strong password; copy the Session pooler URL (IPv4).", G),
             ("3", "Render Blueprint", "New → Blueprint → this repository. Render reads render.yaml; enter "
                                       "DATABASE_URL, GEMINI_API_KEY, REPO_URL.", B),
             ("4", "Verify", "curl /api/health, then API_URL=… python -m scripts.evaluate_rag.", V)]
    for i, (n, t, s, col) in enumerate(steps):
        y = 2.2 + i * 0.98
        card(sl, 0.7, y, 6.6, 0.85, shadow_=False)
        number_badge(sl, 1.12, y + 0.425, n, col)
        text(sl, 1.55, y + 0.08, 5.6, 0.32, t, 14, T["fg"], True)
        text(sl, 1.55, y + 0.4, 5.65, 0.45, s, 11, T["muted"], spacing=1.0)
    # mini architecture
    def node(x, y, w, t, s, col):
        rbox(sl, x, y, w, 0.95, r=0.14, fill=col, alpha=0.12)
        text(sl, x, y + 0.1, w, 0.35, t, 13, T["fg"], True, align="c")
        text(sl, x, y + 0.48, w, 0.4, s, 10, T["muted"], align="c")
    node(8.9, 2.2, 2.4, "Browser", "HTTPS", T["muted"])
    arrow(sl, 10.1, 3.18, 10.1, 3.55, B, 2)
    node(7.9, 3.6, 4.4, "Render · free web service", "Docker · FastAPI + web UI · Frankfurt", B)
    arrow(sl, 9.0, 4.58, 8.6, 5.0, G, 2)
    arrow(sl, 11.2, 4.58, 11.6, 5.0, A, 2)
    node(7.6, 5.05, 2.4, "Supabase", "PostgreSQL 17 + pgvector", G)
    node(10.25, 5.05, 2.38, "Gemini API", "embeddings + answers", A)
    key_idea(sl, "Three free services, one repository, zero secrets in Git.", y=6.3, color=B)
    notes(sl, """SUDENAZ: Now deployment. The public demo needs three free services, and the whole setup takes about fifteen minutes. Our deployment guide describes every click; here is the summary.

SUDENAZ: Step one: create a Gemini API key in Google AI Studio, and keep it secret. Step two: create a free Supabase project in the Frankfurt region with a strong database password, and copy the session pooler connection string. We use the pooler because Render connects over IPv4. Step three: in Render, choose New Blueprint and select our repository. Render reads the render dot yaml file and asks for the three secrets: the database URL, the API key and the repository link. And step four: verify. Call the health endpoint, and run the evaluation script against the public URL.

SUDENAZ: On the right is the result. The browser talks HTTPS to the Render web service, which runs our Docker image. The application talks SQL over TLS to Supabase, and HTTPS to the Gemini API. Three free services, one repository, and not a single secret in Git.""")


def deploy_files(d):
    sl = d.slide()
    header(d, sl, "Infrastructure as code: render.yaml and the Dockerfile",
           "Two small files describe the whole deployment — reviewed and versioned like code.", B)
    code_panel(sl, 0.7, 2.2, 5.6, 3.95, """services:
  - type: web
    name: from-sql-to-rag
    runtime: docker
    plan: free
    region: frankfurt
    rootDir: examples/document-assistant
    healthCheckPath: /api/health
    autoDeploy: true
    envVars:
      - key: DATABASE_URL
        sync: false          # secret, entered in Render
      - key: GEMINI_API_KEY
        sync: false
      - key: AUTO_INIT
        value: "1"
      - key: RATE_LIMIT_PER_MINUTE
        value: "20\"""", size=10.5, label="render.yaml (shortened)", lang="txt", spacing=1.03)
    code_panel(sl, 6.55, 2.2, 6.08, 2.75, """FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY app ./app
COPY sql ./sql
RUN useradd --create-home appuser
USER appuser                       # not root
CMD uvicorn app.main:app --host 0.0.0.0 \\
    --port ${PORT:-8000} --proxy-headers""", size=10.5, label="Dockerfile (shortened)", lang="txt", spacing=1.03)
    text(sl, 6.55, 5.1, 6.08, 1.05, [[("autoDeploy: ", {"bold": True}),
                                      ("every push to main is built and deployed in about a minute — today we "
                                       "fixed two small UI bugs that way during the demo recording.", {})]], 11.5,
         T["fg"], spacing=1.1)
    key_idea(sl, "If the deployment is a file in the repository, anyone can review, repeat and roll it back.", y=6.3,
             color=B)
    notes(sl, """SUDENAZ: The deployment itself is described by two small files in the repository. This is called infrastructure as code.

SUDENAZ: Render dot yaml on the left defines one free web service, built from our Dockerfile, in Frankfurt. The health check path tells Render to call slash api slash health; if it fails, the new version is not put live. Auto deploy means every push to the main branch is built and deployed automatically. The environment variables come in two kinds. Secrets, marked sync false, are entered once in the Render dashboard and never appear in the repository. Normal settings, like auto init or the rate limit, are visible in the file.

SUDENAZ: The Dockerfile on the right is short on purpose. A slim Python image, install the requirements, copy the application and the SQL files, and, important for security, create a normal user and run as that user, not as root. Uvicorn reads the port that Render provides, and proxy headers gives us the real client IP for the rate limit.

SUDENAZ: Auto deploy saved us today: while recording the demo we noticed two small interface bugs, fixed them, pushed, and the fix was live about a minute later.""")


def troubleshooting(d):
    sl = d.slide()
    header(d, sl, "Troubleshooting: problems we really had", "Symptom → cause → fix. Each one is now handled in the code or in the docs.", R)
    rows = [("Gemini answers 404 for gemini-2.5-flash", "model closed to new API keys", "default gemini-3.5-flash-lite"),
            ("429 Too Many Requests in the live evaluation", "free per-minute quota", "fallback chain + EVAL_DELAY"),
            ("New-document form sent the wrong title", "form.title is the form's own property", "read fields via form.elements"),
            ("Keyword search: “how many vacation days” → 0", "full-text ANDs all words", "fewer words, or hybrid"),
            ("All hybrid scores look equal in the UI", "RRF scores are tiny ranks", "show cosine similarity too"),
            ("First page load takes ~1 minute", "free service sleeps after 15 min", "documented; wake it before use"),
            ("Swagger said 422, API returns 400", "FastAPI's default docs", "OpenAPI post-processing")]
    result_table(sl, 0.7, 2.15, 11.93, ["symptom", "cause", "fix"], rows, widths=[4.9, 3.35, 3.6], size=10.5,
                 row_h=0.47)
    key_idea(sl, "Write every problem down with its cause and fix — your troubleshooting guide writes itself.", y=6.3,
             color=R)
    notes(sl, """SUDENAZ: This table is the most practical slide of the chapter: problems we really had, with their cause and our fix.

SUDENAZ: The Gemini API answered four-oh-four for gemini two point five flash, because that model is closed to new API keys. We switched the default to three point five flash lite. During the first live evaluation we got four twenty-nine, too many requests, from the free quota, and added the fallback chain and a delay option in the evaluation script. In the web interface, the new document form first sent a wrong title, because in JavaScript form dot title is a property of the form element itself, not the input field. Reading the fields through form dot elements fixed it.

SUDENAZ: Keyword search returned nothing for "how many vacation days", because PostgreSQL's full-text search combines all words with AND, and the word many is not in the document. Fewer words, or hybrid search, solve that. In the interface, all hybrid scores looked equal, because reciprocal rank fusion produces tiny numbers, so we added the cosine similarity. The first page load after a pause takes about a minute, because the free service sleeps; that is documented. And today we noticed that Swagger documented four twenty-two for invalid input while our API returns four hundred, so we corrected the generated documentation.

SUDENAZ: The lesson: write every problem down with its cause and its fix, and your troubleshooting guide writes itself.""")


def debug_flow(d):
    sl = d.slide()
    header(d, sl, "Debugging a wrong answer: retrieval or generation?", "Use the sources panel first — it tells you where to look.", R)
    rbox(sl, 3.9, 2.15, 5.5, 0.6, r=0.3, fill=T["fg"])
    text(sl, 3.9, 2.15, 5.5, 0.6, "Wrong, missing or refused answer", 14, "FFFFFF", True, align="c", anchor="m")
    rbox(sl, 3.4, 3.0, 6.5, 0.6, r=0.12, fill=R, alpha=0.12)
    text(sl, 3.4, 3.0, 6.5, 0.6, "Is the right passage among the sources?", 13.5, T["fg"], True, align="c", anchor="m")
    arrow(sl, 6.65, 2.78, 6.65, 2.98, R, 2)
    cols = [("NO → retrieval problem", B, [
                "Documents tab: is the document indexed?",
                "GET /api/documents/{id}/chunks: is the fact inside one chunk?",
                "Search lab: does keyword or vector find it?",
                "Fix: re-index, smaller chunks, better title, hybrid, larger k."]),
            ("YES, but not cited → generation", A, [
                "Read the passage: is the fact stated clearly?",
                "Check the prompt rules and the model in the history.",
                "Fix: clearer document text, stricter prompt, larger model."]),
            ("Answered, but wrong → faithfulness", R, [
                "Compare every sentence with its cited passage.",
                "Invented number or outside knowledge?",
                "Fix: lower temperature, rule 1 and 4, faithfulness check."])]
    for i, (t, col, lines_) in enumerate(cols):
        x = 0.7 + i * 4.05
        arrow(sl, 6.65, 3.62, x + 1.9, 3.95, col, 1.75)
        card(sl, x, 4.0, 3.83, 2.15, shadow_=False)
        box(sl, x, 4.0, 3.83, 0.06, fill=col)
        text(sl, x + 0.2, 4.12, 3.5, 0.3, t, 11.5, col, True)
        text(sl, x + 0.2, 4.5, 3.5, 1.6, lines_, 11.5, T["fg"], spacing=1.05, after=6)
    key_idea(sl, "Most “AI errors” in RAG are retrieval errors — and retrieval errors are SQL and data problems.",
             y=6.3, color=R)
    notes(sl, """SUDENAZ: When an answer is wrong, the most useful question is: is it a retrieval problem or a generation problem? Our interface answers that immediately, because the sources panel shows every passage the model received.

SUDENAZ: If the right passage is not among the sources, it's a retrieval problem. Check in the documents tab that the document is indexed. Use the chunks endpoint to see whether the fact is inside one chunk or was cut in half. And use the search lab to see whether keyword or vector search finds it. Typical fixes: re-index, smaller chunks, a better title, hybrid search, or a larger k.

SUDENAZ: If the right passage is there but not cited, it's a generation problem. Read the passage: is the fact stated clearly? Check the prompt and which model answered in the history. And if the answer is cited but says something the passage doesn't, it's a faithfulness problem: compare every sentence with its passage, and look for invented numbers or outside knowledge.

SUDENAZ: In our experience, the key idea is true: most so-called AI errors in RAG are retrieval errors, and retrieval errors are SQL and data problems. Exactly the part of the system you can inspect and fix yourself.""")


def chapter_recap(d):
    sl = recap(d, [
        ("Four levels of evidence", "4 unit + 33 API tests, 27 evaluation questions, 3 manual scenarios."),
        ("Measure, then read", "15/15 cited, 5/5 refused — and still read the answers one by one."),
        ("Free, repeatable deployment", "render.yaml + Dockerfile; secrets only in Render; auto-deploy."),
        ("Debug in the right place", "Sources first: retrieval, generation or faithfulness?"),
    ], "Chapter 8 · Limits, summary & references", color=B)
    notes(sl, """SUDENAZ: Let's recap chapter seven. We collect evidence on four levels: unit tests, API and database tests with a real PostgreSQL, evaluation with real models, and manual scenarios. We measure, with fifteen of fifteen answers correct and cited and five of five refusals on the live demo, but we still read the answers one by one, because the numbers don't show everything.

SUDENAZ: The deployment is free and repeatable: two files in the repository describe it, secrets live only in Render, and every push is deployed automatically. And when something goes wrong, we debug in the right place: look at the sources first, and decide whether it's retrieval, generation or faithfulness.

SALIH: In the last chapter, we put everything together: the limits of our system, what we learned, and where to continue.""")


def build(d):
    d.chapter = "Chapter 7 · Deployment, testing & troubleshooting"
    divider(d)
    levels(d)
    running_tests(d)
    db_tests(d)
    manual(d)
    retrieval_eval(d)
    rag_eval_method(d)
    rag_eval_results(d)
    limits_of_numbers(d)
    deploy_steps(d)
    deploy_files(d)
    troubleshooting(d)
    debug_flow(d)
    chapter_recap(d)
