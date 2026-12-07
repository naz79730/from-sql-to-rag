"""Chapter 1 · Why RAG?"""
from layouts import *

A = T["amber"]


def divider(d):
    sl = section(d, 1, "Why RAG?", "What language models can't do on their own, and the simplest reliable fix.",
                 "salih", 8)
    notes(sl, """SALIH: Chapter one. Before we write a single line of SQL, let's understand the problem we are trying to solve. Why do we need retrieval-augmented generation at all? Why can't we just ask a language model directly?""")


def what_is_llm(d):
    sl = d.slide()
    header(d, sl, "What a language model really is", "A very large function that predicts the next token.", A)
    steps = [("Training data", "web pages, books, code —\nup to a cutoff date"),
             ("Training", "weeks on thousands of GPUs"),
             ("Frozen weights", "billions of numbers;\nknowledge is compressed here"),
             ("Next-token prediction", "one token at a time,\nthe most likely continuation")]
    for i, (t, desc) in enumerate(steps):
        x = 0.7 + i * 3.05
        card(sl, x, 2.35, 2.7, 1.75)
        number_badge(sl, x + 0.42, 2.75, i + 1, A, d=0.4, size=12)
        text(sl, x + 0.25, 3.05, 2.3, 0.4, t, 16, T["fg"], True)
        text(sl, x + 0.25, 3.42, 2.35, 0.65, desc, 11.5, T["muted"], spacing=1.05)
        if i < 3:
            arrow(sl, x + 2.75, 3.22, x + 3.0, 3.22, A, 2)
    # example prediction
    card(sl, 0.7, 4.45, 11.93, 1.55, shadow_=False, fill="FFFDF7")
    text(sl, 1.0, 4.6, 5, 0.3, "EXAMPLE", 10.5, A, True)
    text(sl, 1.0, 4.95, 4.6, 0.5, [[("The capital of Poland is ", {}), ("…", {"color": T["muted"]})]], 20, T["fg"],
         True)
    for j, (tok, p) in enumerate([("Warsaw", 0.94), ("a", 0.03), ("Kraków", 0.01)]):
        y = 4.62 + j * 0.44
        text(sl, 6.2, y, 1.4, 0.36, tok, 14, T["fg"], j == 0, anchor="m")
        rbox(sl, 7.6, y + 0.08, 4.3 * p + 0.05, 0.22, r=0.11, fill=A if j == 0 else T["line"])
        text(sl, 7.7 + 4.3 * p + 0.1, y, 0.8, 0.36, f"{p:.2f}", 11, T["muted"], anchor="m")
    key_idea(sl, "A model produces the most likely text, which is not always the same as true text.", y=6.3, color=A)
    notes(sl, """SALIH: A large language model, or LLM, is at its core a very large mathematical function. Its job is surprisingly simple: given some text, predict the next small piece of text, called a token. Then it appends that token and predicts the next one, again and again.

SALIH: To learn this, the model is trained on an enormous amount of text: web pages, books and source code, collected up to a certain date. Training takes weeks on thousands of GPUs, and the result is a set of billions of numbers, the weights. Everything the model knows is compressed into these weights, and after training they are frozen.

SALIH: Look at the example at the bottom. For the input, the capital of Poland is, the model assigns a probability to every possible next token. Warsaw gets almost all of the probability, so the model continues with Warsaw.

SUDENAZ: So the model is not looking anything up. It is producing the most likely continuation. Most of the time, likely and true are the same thing. But not always, and that difference is the reason this presentation exists.""")


def limitations(d):
    sl = d.slide()
    header(d, sl, "Three things a model can't do on its own",
           "These limits come from how models are trained, so a bigger model alone doesn't remove them.", A)
    items = [
        ("Knowledge cutoff", "It knows nothing that happened after its training data was collected.",
         "“Who won yesterday's match?”", T["blue"]),
        ("No private data", "It has never seen your files, your database or your company's documents.",
         "“What does our refund policy say?”", A),
        ("Hallucination", "It produces fluent, confident text even when it doesn't know the answer.",
         "Invented facts, numbers and citations", T["red"]),
    ]
    for i, (t, desc, ex, col) in enumerate(items):
        x = 0.7 + i * 4.05
        card(sl, x, 2.3, 3.83, 3.65)
        rbox(sl, x + 0.3, 2.6, 0.62, 0.62, r=0.16, fill=col, alpha=0.14)
        text(sl, x + 0.3, 2.6, 0.62, 0.62, str(i + 1), 20, col, True, align="c", anchor="m")
        text(sl, x + 0.3, 3.4, 3.3, 0.45, t, 19, T["fg"], True)
        text(sl, x + 0.3, 3.9, 3.25, 1.0, desc, 13, T["muted"], spacing=1.1)
        rbox(sl, x + 0.3, 5.0, 3.23, 0.68, r=0.12, fill="F9FAFB", line=T["line"])
        text(sl, x + 0.45, 5.0, 3.0, 0.68, ex, 11.5, T["fg"], anchor="m")
    key_idea(sl, "All three are knowledge problems, so they need a knowledge solution.", y=6.3, color=A)
    notes(sl, """SALIH: Because of the way models are trained, they have three fundamental limitations.

SALIH: The first one is the knowledge cutoff. The training data was collected up to a certain date, and the model knows nothing after it. If you ask about yesterday's match, the model simply cannot know the result.

SALIH: The second one is private data. The model was trained on public text. It has never seen your company's internal documents, your database, or your lecture notes. So a question like, what does our refund policy say, cannot be answered from its weights, no matter how intelligent the model is.

SALIH: The third one is the most dangerous: hallucination. When the model doesn't know the answer, it does not stop. It still produces fluent and confident text, because that is exactly what it was trained to do.

SUDENAZ: And notice that a bigger or newer model doesn't remove these limits. A bigger model has a later cutoff, but it still has one. It still hasn't seen your private data. All three are knowledge problems, so they need a knowledge solution.""")


def hallucination(d):
    sl = d.slide()
    header(d, sl, "Hallucination, concretely", "The answer sounds right, and that is exactly the problem.", A)
    card(sl, 0.7, 2.3, 6.6, 3.7, r=0.2)
    text(sl, 1.0, 2.5, 4, 0.3, "WITHOUT RETRIEVAL", 10.5, T["red"], True)
    rbox(sl, 2.1, 2.9, 4.95, 0.78, r=0.2, fill=T["blue"])
    text(sl, 2.25, 2.9, 4.7, 0.78, "What is the late-submission penalty for the Team Project presentation?",
         12, "FFFFFF", anchor="m", spacing=1.05)
    rbox(sl, 0.95, 3.9, 5.6, 1.15, r=0.16, fill="F8FAFC", line=T["line"])
    text(sl, 1.15, 3.97, 5.3, 1.05, "Late submissions lose 10% of the grade per day, up to a maximum of three days. "
                                     "After that, the work is graded as zero.", 12.5, T["fg"], spacing=1.1)
    rbox(sl, 0.95, 5.25, 4.2, 0.5, r=0.25, fill=T["red"], alpha=0.12)
    text(sl, 0.95, 5.25, 4.2, 0.5, "✕  Invented — no source, no way to check", 12, T["red"], True,
         align="c", anchor="m")
    text(sl, 7.75, 2.35, 4.9, 0.4, "Why does this happen?", 18, T["fg"], True)
    bullets(sl, 7.75, 2.9, 4.9, 3.0, [
        ("Trained for fluency,", "not for truth: plausible text gets high probability."),
        ("No built-in ‘I don't know’:", "the model always produces a continuation."),
        ("No sources:", "the answer comes from compressed weights, so there is nothing to cite."),
    ], size=14.5, gap=12, dot=A)
    key_idea(sl, "Fluency is not evidence. We need answers that come with their sources.", y=6.3, color=T["red"],
             label="Lesson")
    notes(sl, """SUDENAZ: Let's make hallucination concrete with a question from our own course. Imagine a student asks a general chatbot: what is the late-submission penalty for the Team Project presentation?

SUDENAZ: The model answers immediately: ten percent per day, up to three days, and then zero. It sounds completely reasonable. It has the format of a real university rule. But the model has never seen our course regulations. It has simply produced the kind of answer that usually follows this kind of question. The number is invented, and there is no source the student could check.

SALIH: Why does this happen? First, the model was trained to produce fluent, plausible text, not to verify facts. Second, it has no built-in way to say I don't know: it always produces some continuation. And third, the answer comes from compressed weights, not from a document, so there is nothing it could cite.

SUDENAZ: The lesson is on the bottom of the slide: fluency is not evidence. If we want to trust an answer, it has to come together with its sources.""")


def options(d):
    sl = d.slide()
    header(d, sl, "Three ways to give a model new knowledge",
           "Each has a place, but only one fits large, private, changing knowledge.", A)
    cols = ["", "Put it in the prompt", "Fine-tune the model", "RAG"]
    rows = [
        ("How it works", "Paste documents into every request", "Train the weights on your data",
         "Retrieve relevant passages per question"),
        ("Amount of data", "Limited by context size", "Large, but slow to add", "Very large"),
        ("Updating knowledge", "Paste again", "Retrain the model", "Insert or update a row"),
        ("Citations", "Possible, manual", "No", "Yes, built in"),
        ("Cost", "High per request", "High training cost", "Low"),
        ("Best for", "Small, fixed documents", "Style, format, behaviour", "Facts that change"),
    ]
    x0, y0, cw0, cw, rh = 0.7, 2.2, 2.35, 3.19, 0.58
    rbox(sl, x0 + cw0 + 2 * cw + 0.03, y0 - 0.08, cw - 0.06, rh * 7 + 0.1, r=0.14, fill=A, alpha=0.10, line=A)
    for j, c in enumerate(cols):
        if j:
            x = x0 + cw0 + (j - 1) * cw
            text(sl, x + 0.2, y0, cw - 0.3, rh, c, 15, A if j == 3 else T["fg"], True, anchor="m")
    for i, row in enumerate(rows):
        y = y0 + (i + 1) * rh
        line(sl, x0, y, x0 + cw0 + 3 * cw, y, T["line"], 0.75)
        text(sl, x0, y, cw0, rh, row[0], 12.5, T["muted"], True, anchor="m")
        for j, val in enumerate(row[1:]):
            x = x0 + cw0 + j * cw
            text(sl, x + 0.2, y, cw - 0.3, rh, val, 12.5, T["fg"], j == 2, anchor="m", spacing=1.0)
    key_idea(sl, "Fine-tuning teaches a model how to behave; RAG gives it what to know.", y=6.42, color=A)
    notes(sl, """SALIH: So how can we give a model knowledge it doesn't have? There are three main options, and it is worth comparing them honestly.

SALIH: The simplest option is to put the documents directly into the prompt. For a few pages this works well. But the context window of a model is limited, every request becomes long and expensive, and with hundreds of documents it is simply impossible.

SALIH: The second option is fine-tuning: training the model further on your own data. Fine-tuning is excellent for changing how a model behaves, for example its style or output format. But it is slow and expensive for adding facts, every update means retraining, and the model still cannot tell you where a fact came from.

SALIH: The third option is RAG. We keep the knowledge outside the model, in a database. For every question we retrieve only the few passages that are relevant, and give them to the model together with the question. Updating knowledge is as simple as inserting a row, and because we know which passages were used, citations come for free.

SUDENAZ: A good way to remember the difference: fine-tuning teaches a model how to behave, RAG gives it what to know. In practice, the two are often combined, but for our assistant, RAG is clearly the right choice.""")


def rag_picture(d):
    sl = d.slide()
    header(d, sl, "RAG in one picture", "Retrieve, then augment, then generate.", A)
    steps = [("Retrieve", "Find the passages most similar to the question in your documents.", T["blue"]),
             ("Augment", "Put those passages into the prompt, next to the question.", A),
             ("Generate", "The model writes an answer using only that context, with citations.", T["green"])]
    for i, (t, desc, col) in enumerate(steps):
        x = 0.7 + i * 2.75
        card(sl, x, 2.3, 2.45, 2.55)
        number_badge(sl, x + 0.5, 2.8, i + 1, col, d=0.5, size=15)
        text(sl, x + 0.25, 3.25, 2.1, 0.45, t, 19, T["fg"], True)
        text(sl, x + 0.25, 3.75, 2.05, 1.0, desc, 12, T["muted"], spacing=1.08)
        if i < 2:
            arrow(sl, x + 2.5, 3.57, x + 2.7, 3.57, col, 2.2)
    text(sl, 0.7, 5.1, 8, 0.35, "The model's job changes", 14, T["fg"], True)
    text(sl, 0.7, 5.45, 8, 0.75, [[("from ", {}), ("“remember the answer”", {"bold": True, "color": T["red"]}),
                                   ("  to  ", {}), ("“read these passages and answer from them”", {"bold": True,
                                                                                               "color": T["green"]})]],
         14, T["muted"])

    def analogy():
        card(sl, 9.05, 2.3, 3.58, 3.9, fill="FFFDF7")
        text(sl, 9.3, 2.45, 3.1, 0.3, "ANALOGY", 10.5, A, True)
        for k, (t, desc, col) in enumerate([("Closed-book exam", "Answers from memory.\nConfident, sometimes wrong.",
                                              T["red"]),
                                             ("Open-book exam", "Looks up the right page,\nthen answers and quotes it.",
                                              T["green"])]):
            y = 2.85 + k * 1.6
            rbox(sl, 9.3, y, 3.1, 1.4, r=0.12, fill=col, alpha=0.08)
            text(sl, 9.5, y + 0.15, 2.8, 0.35, t, 14.5, col, True)
            text(sl, 9.5, y + 0.55, 2.8, 0.8, desc, 12, T["fg"], spacing=1.05)
    image_or(sl, "open_book_exam", 9.05, 2.3, 3.58, 3.9, analogy)
    notes(sl, """SALIH: Here is RAG in one picture. The name already describes the three steps: retrieval-augmented generation.

SALIH: Step one, retrieve. When a question arrives, we search our documents and find the passages that are most similar to it. In chapter three we will see that similar means similar in meaning, not just sharing the same words.

SALIH: Step two, augment. We build a prompt that contains the question, and right next to it, the retrieved passages, each with an identifier.

SALIH: Step three, generate. The language model writes the answer, and we instruct it to use only the provided passages, to cite them, and to say so when they don't contain the answer.

SUDENAZ: The best analogy is an exam. Without RAG, the model takes a closed-book exam: it answers from memory, it sounds confident, and sometimes it is wrong. With RAG, it takes an open-book exam: first it finds the right page, then it answers and quotes the page. The model's job changes from remember the answer, to read these passages and answer from them. And that is a job language models are very good at.""")


def where_sql_fits(d):
    sl = d.slide()
    header(d, sl, "Where SQL fits in", "RAG is a data problem before it is an AI problem.", A)
    cx, cy = 4.3, 4.15
    sats = [("Documents & metadata", "titles, owners, dates, permissions", T["blue"], (-2.7, -1.35)),
            ("Chunks & embeddings", "passages and their vectors (pgvector)", A, (2.7, -1.35)),
            ("Questions & answers", "history, citations, audit trail", T["green"], (-2.7, 1.35)),
            ("Evaluation results", "metrics for every experiment", T["violet"], (2.7, 1.35))]
    for t, desc, col, (dx, dy) in sats:
        line(sl, cx, cy, cx + dx, cy + dy, col, 2)
    for t, desc, col, (dx, dy) in sats:
        x, y = cx + dx - 1.55, cy + dy - 0.5
        card(sl, x, y, 3.1, 1.0)
        box(sl, x, y + 0.2, 0.06, 0.6, fill=col)
        text(sl, x + 0.25, y + 0.12, 2.8, 0.35, t, 13.5, T["fg"], True)
        text(sl, x + 0.25, y + 0.48, 2.8, 0.45, desc, 11, T["muted"])
    circle(sl, cx, cy, 1.55, fill=T["blue"])
    text(sl, cx - 0.75, cy - 0.3, 1.5, 0.6, ["PostgreSQL", [("+ pgvector", {"size": 11})]], 14, "FFFFFF", True,
         align="c", anchor="m")
    text(sl, 8.65, 2.35, 4.0, 0.4, "Why this matters", 18, T["fg"], True)
    bullets(sl, 8.65, 2.9, 4.0, 3.3, [
        ("Bad data, bad answers:", "retrieval can only find what was stored well."),
        ("Filters are SQL:", "‘only my documents’, ‘only this year’."),
        ("Citations are joins:", "chunk → document → title and page."),
        ("Trust needs history:", "store what was asked and answered."),
    ], size=13.5, gap=10, dot=A)
    key_idea(sl, "A good RAG system starts with a well-designed relational database.", y=6.4, color=A)
    notes(sl, """SALIH: Now you can see why this presentation starts with SQL. In our assistant, almost everything that matters is data, and all of it lives in one PostgreSQL database.

SALIH: The documents and their metadata, like title, owner, date and permissions, are classic relational tables. The chunks, the small passages we retrieve, are stored together with their embeddings in a vector column, thanks to pgvector. Every question and answer is saved with its citations, so we have a history and an audit trail. And when we evaluate the system, the results of every experiment are stored as well.

SALIH: This has practical consequences. Retrieval can only find what was stored well, so bad data means bad answers. Filters like only my documents, or only documents from this year, are just SQL where clauses. And citations are simply joins, from a chunk back to its document, title and page.

SUDENAZ: So before we talk about vectors and language models, we need solid foundations: how to model data, how to query it, and how to keep it consistent. That is exactly what the next chapter is about.""")


def chapter_recap(d):
    sl = recap(d, [
        ("Models predict likely text", "Knowledge is frozen in weights at training time."),
        ("Three limits", "Knowledge cutoff, no private data, hallucination."),
        ("RAG = retrieve → augment → generate", "Answers come from retrieved passages, with citations."),
        ("Data comes first", "Retrieval quality depends on how well the data is modelled."),
    ], "Chapter 2 · Relational foundations & SQL", color=A)
    notes(sl, """SALIH: Let's recap chapter one in four points. First, a language model predicts likely text, and its knowledge is frozen at training time. Second, this leads to three limits: a knowledge cutoff, no access to private data, and hallucination.

SALIH: Third, RAG solves these by retrieving relevant passages first, and then generating an answer from them, with citations. And fourth, the quality of retrieval depends on how well our data is modelled.

SUDENAZ: Which brings us to chapter two. Let's build those foundations: relational databases and SQL.""")


def build(d):
    d.chapter = "Chapter 1 · Why RAG?"
    divider(d)
    what_is_llm(d)
    limitations(d)
    hallucination(d)
    options(d)
    rag_picture(d)
    where_sql_fits(d)
    chapter_recap(d)
