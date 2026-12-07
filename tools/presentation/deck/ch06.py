"""Chapter 6 · Live demo (Salih).

Every screenshot is a real capture of the public application
https://from-sql-to-rag.onrender.com, made by tools/capture_demo.py (reproducible).
"""
from pathlib import Path

from layouts import *

A = T["amber"]
B = T["blue"]
G = T["green"]
R = T["red"]
DEMO = Path(__file__).resolve().parents[3] / "doc" / "demo"   # screenshots from tools/capture_demo.py
STEPS = 14


def demo(d, step, img, title, points, color=A):
    sl = d.slide()
    tag(sl, 0.7, 0.4, d.chapter.upper(), A)
    text(sl, 0.7, 0.78, 12.0, 0.6, title, 25, T["fg"], True)
    c = rbox(sl, 0.66, 1.46, 8.68, 5.24, r=0.06, fill="FFFFFF", line=T["line"])
    shadow(c, blur=16, dist=3, alpha=0.10)
    picture(sl, str(DEMO / img), 0.7, 1.5, 8.6, 5.16)
    text(sl, 9.6, 1.5, 3.0, 0.3, f"STEP {step} / {STEPS}", 10.5, color, True)
    box(sl, 9.6, 1.85, 0.9, 0.04, fill=color)
    paras = []
    for lead, rest in points:
        paras.append([(lead + " ", {"bold": True}), (rest, {})])
    text(sl, 9.6, 2.05, 3.03, 4.6, paras, 12.5, T["fg"], spacing=1.12, after=12)
    footer(d, sl)
    return sl


def divider(d):
    sl = section(d, 6, "Live demo",
                 "The public application, used like a real user would: answers, citations, refusals and new documents.",
                 "salih", 15)
    notes(sl, """SALIH: Chapter six: the live demo. Until now we have explained the theory, the design and the code. Now let's use the application, exactly as a user would.

SALIH: Everything you'll see runs on the public demo at from dash sql dash to dash rag dot onrender dot com, which you can open yourself right now. And the demo is reproducible: a small script in our repository, tools slash capture demo dot py, runs exactly these steps in a browser and saves a screenshot of each one.""")


def plan(d):
    sl = d.slide()
    header(d, sl, "The demo story", "Fourteen steps, one question at a time — on the public URL.", A)
    steps = [("Open the app", "status: database and models connected"),
             ("Ask a question", "answer with a numbered citation"),
             ("Click the citation", "see the exact passage"),
             ("Use other words", "retrieval by meaning"),
             ("Ask what isn't there", "an honest refusal"),
             ("Look at the documents", "8 documents, 16 chunks"),
             ("Save an empty form", "validation from the API"),
             ("Fill in the missing document", "Office Parking"),
             ("Save and index it", "1 chunk, seconds later"),
             ("Ask again", "now it is answered"),
             ("Search lab", "keyword vs vector vs hybrid"),
             ("History", "every answer is stored"),
             ("Swagger", "call the API directly"),
             ("Delete the document", "back to the start")]
    for i, (t, s) in enumerate(steps):
        col_x = 0.7 + (i // 7) * 6.05
        y = 2.2 + (i % 7) * 0.56
        number_badge(sl, col_x + 0.2, y + 0.22, i + 1, A, d=0.36, size=11)
        text(sl, col_x + 0.55, y, 2.6, 0.44, t, 13.5, T["fg"], True, anchor="m")
        text(sl, col_x + 3.15, y, 2.8, 0.44, s, 11.5, T["muted"], anchor="m")
    key_idea(sl, "python tools/capture_demo.py runs all 14 steps again and saves a screenshot of each.", y=6.3,
             color=A, label="Re-run it")
    notes(sl, """SALIH: Here is the plan. We start by opening the application and asking a normal question. Then we click a citation to check the source, ask with different words than the document, and ask something the documents don't know.

SALIH: Then we switch to the documents. We try to save an empty form, add the missing information as a new document, index it, and ask the same question again. We finish with the search lab, the history, the Swagger documentation, and finally we delete the new document, so the demo data is back where it started.

SUDENAZ: And anyone can repeat it?

SALIH: Yes, with the command at the bottom: python tools slash capture demo dot py. It runs all fourteen steps in a browser and saves a screenshot of each. A demo you can re-run is evidence; a demo you can't is just an anecdote.""")


def build(d):
    d.chapter = "Chapter 6 · Live demo"
    divider(d)
    plan(d)

    sl = demo(d, 1, "01-start.png", "Open the application", [
        ("Status, top right:", "PostgreSQL 17.12 · pgvector 0.8.2 · gemini-3.5-flash-lite — from /api/health."),
        ("Four tabs:", "Ask, Documents, Search lab, History."),
        ("Example chips", "start a question with one click."),
        ("Free hosting:", "after 15 idle minutes the first load takes about a minute."),
    ])
    notes(sl, """SALIH: Step one: we open the application. This is the Ask tab. In the top right corner you see a green status: PostgreSQL seventeen point twelve, pgvector zero point eight point two, and the Gemini model. The interface reads this from the health endpoint, so green means the database and the models are really connected.

SALIH: There are four tabs: Ask, Documents, Search lab and History. And the example chips start a question with one click. One practical note: the demo runs on a free hosting plan. After fifteen minutes without visitors it goes to sleep, and the first page load can take about a minute. After that, it's fast.""")

    sl = demo(d, 2, "02-answer.png", "Ask a question — get an answer with a citation", [
        ("Answer:", "26 days per year (part-time: proportional); at most 5 days carried over."),
        ("[1]", "after each claim → passage 1, “Vacation and Leave”."),
        ("Sources panel:", "4 passages retrieved, 1 cited, the others marked “not used”."),
        ("Under the answer:", "time (≈ 1 s) and the model that answered."),
    ])
    notes(sl, """SALIH: Step two. I ask: how much time off do I get per year, and can I keep unused days? About one second later, the answer: full-time employees receive twenty-six days of paid vacation per year, part-time employees a proportional number, and unused days can be carried over to the next year, but at most five days. Every sentence ends with a small citation number, one.

SALIH: On the right is the sources panel. Four passages were retrieved and given to the model. Only one was actually cited, so it is marked cited, and the other three are marked not used. Each card shows the cosine similarity; the cited one has zero point seven. Under the answer, you see the response time and the exact model that answered.

SUDENAZ: So the user sees not only the answer, but also everything the model was allowed to read.

SALIH: Exactly. Nothing is hidden.""")

    sl = demo(d, 3, "03-citation.png", "Click the citation — check the source yourself", [
        ("Click [1]:", "the source card is highlighted and scrolled into view."),
        ("Every number is there:", "26 days, carry-over of at most 5."),
        ("The passage says more:", "carried-over days must be used before 31 March."),
        ("Trust, but verify:", "one click from claim to evidence."),
    ])
    notes(sl, """SALIH: Step three. I click on citation one in the answer. The matching source card on the right is highlighted with a blue frame and scrolled into view.

SALIH: Now I can check the claim myself. The passage says twenty-six days of paid vacation per calendar year, and carry-over of at most five days, so every number in the answer is in the passage. And the passage tells me something the short answer left out: carried-over days must be used before the thirty-first of March. Our prompt asks for two or three short sentences, so the model chose the most important facts, and the citation leads me to the rest.

SUDENAZ: That's the difference to a normal chatbot, where you have to believe the answer.

SALIH: Right. Trust, but verify, with one click from the claim to the evidence. For a company handbook, or for legal or medical documents, that is exactly what users need.""")

    sl = demo(d, 4, "04-paraphrase.png", "Different words, same meaning", [
        ("Question:", "“I clicked a strange link in an e-mail. Who do I tell, and how quickly?”"),
        ("Document says:", "“Report suspected phishing e-mails to security@lumenlabs.example within one hour.”"),
        ("No shared keyword", "like “phishing” — vector search still ranks it first."),
    ])
    notes(sl, """SALIH: Step four tests retrieval by meaning. I ask like a worried employee would: I clicked a strange link in an e-mail. Who do I tell, and how quickly?

SALIH: The answer: report suspected phishing e-mails to security at lumenlabs dot example, within one hour, with a citation to Information Security Basics. Notice that my question never says phishing, and never says report. The document never says strange link. Keyword search alone would struggle here. But the embeddings place my question close to the phishing passage, and the hybrid search ranks it first.

SUDENAZ: That's chapter three, working live.""")

    sl = demo(d, 5, "05-refusal.png", "Ask something the documents don't know", [
        ("Question:", "“How many parking spaces does the office have?”"),
        ("Answer:", "“I don't know based on the documents.” — marked “Not in the documents”."),
        ("Retrieval still found 4 passages", "(best similarity ≈ 0.58) — the model refused to guess."),
    ])
    notes(sl, """SALIH: Step five is the most important one for trust. I ask: how many parking spaces does the office have? Our handbook says nothing about parking.

SALIH: The answer is exactly our refusal sentence: I don't know based on the documents, marked in yellow as not in the documents. Look at the sources panel: retrieval still returned four passages, the best one about remote work, with a similarity of about zero point five eight. As we said in chapter three, retrieval always returns something. It was the language model, following rule three of our prompt, that recognised that none of these passages answers the question, and refused instead of inventing a number.

SUDENAZ: A general chatbot would probably just invent a plausible number.

SALIH: And that is exactly what we want to avoid.""")

    sl = demo(d, 6, "06-documents.png", "The documents behind the answers", [
        ("Two collections:", "Lumen Labs Handbook (5) and Database Notes (3)."),
        ("Index column:", "every document is split into 2 chunks — 16 in total."),
        ("Keyword search", "box filters the list with PostgreSQL full-text search."),
    ])
    notes(sl, """SALIH: Step six: the Documents tab. On the left are the two collections, the Lumen Labs handbook with five documents and the database notes with three. On the right, the table of all eight documents, with their collection, their size in characters, and the index status.

SALIH: The index column shows that every document was split into two chunks, sixteen in total, the numbers we saw in chapter three. The keyword search box above the table filters this list with the full-text query from chapter two. And each row has edit and delete buttons, which call the PUT, PATCH and DELETE endpoints.""")

    sl = demo(d, 7, "07-validation.png", "Save an empty form — the API explains what is wrong", [
        ("Messages come from the API:", "400 validation_error with one entry per field."),
        ("Not from the browser:", "the form has novalidate on purpose."),
        ("Same rules everywhere:", "web UI, curl, scripts."),
    ])
    notes(sl, """SALIH: Step seven: I open the new document form and press save without filling anything in. Red messages appear under the title and the content: string should have at least one character.

SALIH: These messages don't come from the browser. We switched off the browser's own validation on purpose, so the request really goes to the API. The API answers four hundred, validation error, with one entry per field, and the interface shows each message under the right field. That way, the web interface, curl and every script get exactly the same rules, defined once in the Pydantic models from chapter five.""")

    sl = demo(d, 8, "08-new-document.png", "Add the missing knowledge", [
        ("Collection:", "Lumen Labs Handbook."),
        ("Title:", "Office Parking · source handbook/parking.md."),
        ("Content:", "12 spaces below the Warsaw office, 2 with chargers, bicycle room."),
        ("“Index after saving”", "is checked: save, then chunk + embed."),
    ])
    notes(sl, """SALIH: Step eight. The assistant didn't know about parking, so let's teach it. I fill in the form: collection Lumen Labs Handbook, title Office Parking, a source name, and three short paragraphs. Twelve parking spaces in the garage below the Warsaw office, booked in Harbor one day in advance. Two spaces with chargers for electric cars, for at most four hours per day. And a bicycle room.

SALIH: As I type, the old error messages disappear. The checkbox, index after saving, is on. So when I press save, the interface first creates the document with POST, and then calls the index endpoint, which chunks and embeds it.""")

    sl = demo(d, 9, "09-indexed.png", "Saved and indexed in about a second", [
        ("Toast:", "“Document created”."),
        ("New row:", "Office Parking · 390 characters · 1 chunk · just now."),
        ("Collection count", "Lumen Labs Handbook: 5 → 6."),
    ])
    notes(sl, """SALIH: Step nine. A moment later the toast says document created, and the new row appears at the top of the table: Office Parking, three hundred ninety characters, one chunk, updated just now. The document is short, so it fits into a single chunk. The collection count on the left changed from five to six.

SUDENAZ: And there was no training, no fine-tuning?

SALIH: None. The model is exactly the same. We only added a row to the documents table, and one row with a vector to the chunks table.""")

    sl = demo(d, 10, "10-answer-new-document.png", "Same question, new answer", [
        ("Before:", "“I don't know based on the documents.”"),
        ("Now:", "12 parking spaces below the Warsaw office; 2 with chargers [1]."),
        ("Cited:", "Office Parking (similarity ≈ 0.74), seconds after it was added."),
    ])
    notes(sl, """SALIH: Step ten, the moment of truth. I go back to Ask, and type exactly the same question as before: how many parking spaces does the office have?

SALIH: This time the answer is: Lumen Labs rents twelve parking spaces in the garage below the Warsaw office, and two of these spaces have chargers for electric cars. With a citation to the new Office Parking document, which is the top source with a similarity of about zero point seven four. You can see both answers in the conversation: first the refusal, then the answer.

SUDENAZ: That's the whole idea of RAG in one picture.

SALIH: Yes. Knowledge lives in the database, not in the model. Update the data, and the answers change seconds later. That's why we said in chapter one that RAG is the right tool when knowledge changes often.""")

    sl = demo(d, 11, "11-search-lab.png", "Search lab: why we need vectors", [
        ("Query:", "“Where can I leave my car at work?”"),
        ("Keyword:", "no result — the document says “parking spaces”, not “car” or “leave”."),
        ("Vector and hybrid:", "Office Parking first (0.705)."),
    ])
    notes(sl, """SALIH: Step eleven: the search lab, which runs the same query with all three retrieval methods side by side. I type: where can I leave my car at work?

SALIH: The keyword column shows no result. Full-text search needs the words of the query in the document, and our document talks about parking spaces, not about leaving a car. The vector column ranks Office Parking first with a similarity of zero point seven zero five. The hybrid column agrees: Office Parking first, with its fused score and its similarity.

SUDENAZ: Exactly the limit of keyword search from the end of chapter two.

SALIH: And the reason why we added vectors in chapter three. Here you can see the difference with your own query in a few seconds.""")

    sl = demo(d, 12, "12-history.png", "History: every answer is stored", [
        ("Each row:", "question, answer, answered or refused, cited sources, time, model."),
        ("Both parking questions:", "refused first, answered after the new document."),
        ("Evaluation questions", "from chapter 7 are here as well."),
    ])
    notes(sl, """SALIH: Step twelve: the History tab. Every question is stored in the questions table, with its sources in question sources, and this page shows them, newest first.

SALIH: Each row shows the question, the beginning of the answer, whether it was answered or refused, how many sources were cited, the time and the model. You can see our two parking questions: the first one refused, the second one answered after we added the document. Further down are the questions of our evaluation run, which we discuss in chapter seven.

SALIH: For a real company, this history is valuable: refused questions show which documents are missing.""")

    sl = demo(d, 13, "13-api-docs.png", "The same API, called from Swagger", [
        ("POST /api/ask", "→ Try it out → Execute."),
        ("Response 201", "with the answer, refused = false and all sources as JSON."),
        ("Same endpoint", "the web UI uses — no hidden features."),
    ], color=B)
    notes(sl, """SALIH: Step thirteen. Everything the interface does is available through the REST API, and the API is documented at slash docs. I open POST slash api slash ask, click try it out, and send a question about the daily meal allowance on a business trip.

SALIH: The response code is two-oh-one created, and the body is the same JSON our web interface receives: the answer with its citation, refused false, the model, the latency and the list of sources with their scores. So another team could build a chat bot for their messenger, or a mobile app, on top of exactly this endpoint.""")

    sl = demo(d, 14, "14-delete.png", "Clean up: delete the demo document", [
        ("Confirmation:", "“Office Parking” and its indexed passages will be deleted permanently."),
        ("DELETE /api/documents/{id}", "→ 204; ON DELETE CASCADE removes the chunk."),
        ("History survives:", "its sources keep title and excerpt (SET NULL)."),
    ], color=R)
    notes(sl, """SALIH: The last step: we clean up. In the documents table I click delete on Office Parking. A confirmation dialog warns that the document and its indexed passages will be deleted permanently.

SALIH: After confirming, the interface sends DELETE to the document endpoint, which answers two-oh-four. In the database, on delete cascade removes its chunk automatically. But the history entries stay: their sources keep the title and the excerpt, because that foreign key uses set null. That is the delete design from chapter four, visible in the user interface.

SALIH: The demo data is now exactly as it was before the demo, so the next visitor, maybe our lecturer, can run the same story again.""")

    sl = recap(d, [
        ("Grounded and cited", "26 days, at most 5 carried over — every claim one click from its passage."),
        ("Meaning, not keywords", "“strange link” found the phishing rule; “leave my car” found parking."),
        ("Honest refusal", "no parking document → “I don't know based on the documents.”"),
        ("Update data, not the model", "one new document → the same question answered seconds later."),
    ], "Chapter 7 · Deployment, testing & troubleshooting", color=A)
    notes(sl, """SALIH: Let's recap the demo. The answers are grounded and cited: every claim is one click away from its passage. Retrieval works by meaning: a strange link found the phishing rule, and leave my car found the parking document, although keyword search found nothing.

SALIH: The assistant refuses honestly when the documents don't contain the answer. And to teach it something new, we didn't touch the model at all. We added one document, and the same question was answered seconds later.

SUDENAZ: A demo shows that it works once. In chapter seven, I'll show how we know it works every time: how we deployed it, how we test it, how we measure its quality, and what to do when something goes wrong.""")
