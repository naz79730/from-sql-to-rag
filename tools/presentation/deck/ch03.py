"""Chapter 3 · Embeddings & vector search (Salih).

All numbers are real: nomic-embed-text via Ollama on our test data (6 Dec 2026),
see doc/search-comparison.md and app/rag/.
"""
from layouts import *

A = T["amber"]
B = T["blue"]
G = T["green"]
R = T["red"]
V = T["violet"]

SIMS = [("leave", "26 days of paid vacation per year", 0.70),
        ("leave", "Request time off in Harbor", 0.64),
        ("leave", "Carry over at most 5 vacation days", 0.63),
        ("money", "Submit expenses within 30 days", 0.57),
        ("leave", "Doctor's certificate after 3 days of illness", 0.55),
        ("money", "Meal allowance of 45 EUR per day", 0.55),
        ("security", "Report phishing within one hour", 0.51),
        ("money", "Receipts required above 25 EUR", 0.49),
        ("security", "Passwords of at least 14 characters", 0.46),
        ("security", "Lost laptops must be reported", 0.43),
        ("money", "Train tickets in second class", 0.42),
        ("security", "Multi-factor authentication is mandatory", 0.41)]
TOPIC = {"leave": A, "money": B, "security": V}


def divider(d):
    sl = section(d, 3, "Embeddings & vector search",
                 "How a database learns to search by meaning: from text, to numbers, to nearest neighbours.",
                 "salih", 12)
    notes(sl, """SALIH: Chapter three. Sudenaz has just shown us the limit of keyword search: users ask with their own words, and those words are often not in the document. In this chapter we solve that problem. We will turn text into numbers that capture meaning, store those numbers in PostgreSQL, and search them with SQL.""")


def what_is_embedding(d):
    sl = d.slide()
    header(d, sl, "An embedding turns meaning into numbers",
           "A model reads a text and returns a fixed-length list of numbers: a vector.", A)
    card(sl, 0.7, 2.35, 3.3, 1.9, fill="FFFDF7")
    text(sl, 0.95, 2.5, 2.9, 0.3, "TEXT", 10.5, A, True)
    text(sl, 0.95, 2.85, 2.9, 1.3, "“Vacation and Leave: Full-time employees receive 26 days of paid vacation "
                                   "per calendar year.”", 13, T["fg"], spacing=1.1)
    arrow(sl, 4.1, 3.3, 4.75, 3.3, A, 2.5)
    rbox(sl, 4.85, 2.7, 2.4, 1.2, r=0.2, fill=A)
    text(sl, 4.85, 2.7, 2.4, 1.2, ["Embedding model", [("nomic-embed-text", {"size": 11, "bold": False})]], 15,
         "FFFFFF", True, align="c", anchor="m")
    arrow(sl, 7.35, 3.3, 8.0, 3.3, A, 2.5)
    nums = ["0.008", "0.045", "−0.206", "−0.004", "−0.037", "−0.026", "…"]
    card(sl, 8.1, 2.35, 4.53, 1.9)
    text(sl, 8.35, 2.5, 4.0, 0.3, "VECTOR · 768 NUMBERS", 10.5, A, True)
    for k, n in enumerate(nums):
        x = 8.35 + k * 0.58
        rbox(sl, x, 2.95, 0.52, 0.95, r=0.08, fill=A, alpha=0.06 + 0.04 * (k % 3))
        text(sl, x, 2.95, 0.52, 0.95, n, 10, T["fg"], font=MONO, align="c", anchor="m")
    text(sl, 8.35, 3.92, 4.0, 0.3, "length 1.0 (normalised)", 10.5, T["muted"])
    bullets(sl, 0.7, 4.6, 11.9, 1.6, [
        ("Same length for every text:", "a word, a sentence or a paragraph always becomes 768 numbers."),
        ("No single number means anything", "on its own; meaning lives in the direction of the whole vector."),
        ("Learned from billions of sentences:", "texts used in similar contexts end up with similar vectors."),
    ], size=14, gap=7, dot=A)
    key_idea(sl, "Similar meaning → similar vectors. Search by meaning becomes geometry.", y=6.3, color=A)
    notes(sl, """SALIH: An embedding is a list of numbers that represents the meaning of a text. We give a text to an embedding model, here the free model nomic embed text, and it returns a vector.

SALIH: This is a real example from our database. The passage about vacation becomes seven hundred sixty-eight numbers. You can see the first six on the slide: zero point zero zero eight, zero point zero four five, minus zero point two zero six, and so on.

SALIH: Three things are important. First, every text gets the same length. A single word, a sentence or a whole paragraph: always seven hundred sixty-eight numbers. Second, no single number has a meaning you could read. The meaning is in the direction of the whole vector. And third, the model learned these vectors from billions of sentences, so that texts used in similar contexts end up with similar vectors.

SUDENAZ: So if two texts mean the same thing with different words, their vectors are still close?

SALIH: Exactly. And that turns search by meaning into a geometry problem: find the vectors that are closest to the vector of the question.""")


def similarity(d):
    sl = d.slide()
    header(d, sl, "Measuring closeness: cosine similarity",
           "How small is the angle between two vectors?", A)
    # angle illustration
    card(sl, 0.7, 2.25, 4.6, 3.85)
    ox, oy = 1.4, 5.45
    arrow(sl, ox, oy, ox + 3.3, oy - 2.35, A, 3)
    arrow(sl, ox, oy, ox + 3.6, oy - 1.65, B, 3)
    arrow(sl, ox, oy, ox + 1.0, oy - 2.85, V, 3)
    text(sl, ox + 3.15, oy - 2.75, 1.4, 0.3, "question", 11, A, True)
    text(sl, ox + 3.45, oy - 1.65, 1.3, 0.3, "vacation", 11, B, True)
    text(sl, ox + 0.65, oy - 3.15, 1.6, 0.3, "passwords", 11, V, True)
    text(sl, 0.95, 5.7, 4.2, 0.3, "small angle = similar meaning", 11, T["muted"])
    text(sl, 5.65, 2.25, 6.9, 0.4, "cosine similarity = (a · b) / (‖a‖ · ‖b‖)", 17, T["fg"], True, font=MONO)
    bullets(sl, 5.65, 2.85, 6.9, 1.5, [
        ("1.0", "same direction · 0 unrelated · −1 opposite"),
        ("cosine distance = 1 − similarity", "— the value pgvector sorts by"),
        ("Normalised vectors:", "the similarity is simply the dot product"),
    ], size=13.5, gap=5, dot=A)
    result_table(sl, 5.65, 4.25, 6.98, ["question: “How much time off do I get?”  vs.", "similarity"],
                 [("Full-time employees receive 26 days of paid vacation…", "0.756"),
                  ("A receipt or invoice is required for every expense…", "0.543"),
                  ("Report suspected phishing e-mails to security…", "0.532"),
                  ("An index lets the database find matching rows…", "0.488")],
                 widths=[5.5, 1.3], size=10.5, num_cols=("similarity",), row_h=0.34)
    key_idea(sl, "No shared word with “time off”, yet the vacation passage is clearly the closest.", y=6.3, color=A)
    notes(sl, """SALIH: How do we measure that two vectors are close? For text embeddings, the standard is cosine similarity. Imagine every vector as an arrow from the origin. Cosine similarity measures the angle between two arrows. If they point in the same direction, the similarity is one. If they are unrelated, it is around zero.

SALIH: The formula is the dot product of the two vectors, divided by their lengths. Our vectors are normalised to length one, so the similarity is simply the dot product. pgvector works with the cosine distance, which is one minus the similarity, so the smallest distance is the best match.

SALIH: Now the real numbers at the bottom. We embedded the question, how much time off do I get, and compared it with four passages. The vacation passage has a similarity of zero point seven five six. The expense, phishing and index passages are all between zero point four nine and zero point five four.

SUDENAZ: Even though the question and the vacation passage don't share a single important word.

SALIH: Exactly. That is the difference to keyword search. The model has learned that time off and vacation mean nearly the same thing.""")


def ranking(d):
    sl = d.slide()
    header(d, sl, "Similarity is a ranking, not a yes or no",
           "Question “How much time off do I get?” against twelve short sentences from the handbook.", A)
    x0, y0 = 0.7, 2.2
    for i, (g, t, s) in enumerate(SIMS):
        y = y0 + i * 0.32
        col = TOPIC[g]
        text(sl, x0, y, 4.9, 0.3, t, 11.5, T["fg"] if g == "leave" else T["muted"], g == "leave", anchor="m")
        w = (s - 0.35) / 0.4 * 4.6
        rbox(sl, 5.7, y + 0.06, w, 0.18, r=0.09, fill=col, alpha=1.0 if g == "leave" else 0.45)
        text(sl, 5.75 + w, y, 0.6, 0.3, f"{s:.2f}", 10.5, T["muted"], font=MONO, anchor="m")
    for k, (lab, col) in enumerate([("leave & vacation", A), ("expenses", B), ("security", V)]):
        circle(sl, 11.0, 2.4 + k * 0.4, 0.18, fill=col)
        text(sl, 11.2, 2.25 + k * 0.4, 1.5, 0.3, lab, 11.5, T["fg"])
    card(sl, 11.0 - 0.15, 3.65, 1.95, 2.25, fill="FFFDF7", shadow_=False)
    text(sl, 11.0, 3.75, 1.7, 2.1, "The top 3 are about leave. But an expense sentence beats the sick-leave "
                                   "sentence: similarity is useful, not perfect.", 11, T["fg"], spacing=1.1)
    key_idea(sl, "We never ask “is it relevant?”, only “what are the k closest?” — then the LLM decides.", y=6.3,
             color=A)
    notes(sl, """SALIH: An important point about similarity: it is a ranking, not a yes or no. Here we compared the same question with twelve short sentences from the handbook. Orange sentences are about leave, blue ones about expenses, and violet ones about security.

SALIH: The top three are all about leave: twenty-six days of paid vacation, request time off in Harbor, and carry over at most five vacation days. So far, perfect. But look at place four. A sentence about expenses, submit expenses within thirty days, is slightly more similar than the sentence about the doctor's certificate, which is actually about leave as well.

SUDENAZ: So the model is not always right?

SALIH: It is good, but not perfect, and the differences between the scores are small. That is why a RAG system does not ask whether a passage is relevant. It asks: which k passages are the closest? We take the best few, usually three to five, and give them all to the language model. Later we will see that the model then decides which of them actually answer the question, and cites only those.""")


def chunking(d):
    sl = d.slide()
    header(d, sl, "Chunking: what exactly do we embed?",
           "Whole documents are too coarse; single sentences lose context.", A)
    card(sl, 0.7, 2.2, 6.6, 3.95)
    text(sl, 0.95, 2.32, 6.1, 0.3, "REMOTE WORK POLICY → 2 CHUNKS (REAL) · bold = overlapping sentence", 10.5, A,
         True)
    rbox(sl, 0.95, 2.7, 6.1, 1.45, r=0.1, fill=A, alpha=0.07)
    text(sl, 1.1, 2.75, 5.85, 1.35, [[("#0 · 662 chars  ", {"bold": True, "color": A}),
                                      ("Lumen Labs is a hybrid company. Every employee may work remotely for up to "
                                       "three days per week. … ", {}),
                                      ("…approved by your manager and by HR at least two weeks in advance, because of "
                                       "tax and insurance rules.", {"bold": True})]], 11.5, T["fg"], spacing=1.08)
    rbox(sl, 0.95, 4.3, 6.1, 1.7, r=0.1, fill=B, alpha=0.07)
    text(sl, 1.1, 4.35, 5.85, 1.6, [[("#1 · 636 chars  ", {"bold": True, "color": B}),
                                     ("Working from another country is allowed for at most 20 working days per "
                                      "calendar year and must be approved by your manager and by HR… ",
                                      {"bold": True}),
                                     ("Each employee receives a home-office equipment budget of 600 EUR… ", {}),
                                     ("…where others can hear confidential information.", {})]], 11.5, T["fg"],
         spacing=1.08)
    text(sl, 7.65, 2.2, 5.0, 0.35, "Our strategy (app/rag/chunking.py)", 15, T["fg"], True)
    bullets(sl, 7.65, 2.7, 5.0, 2.6, [
        ("Split at paragraphs,", "long paragraphs at sentence ends."),
        ("Pack up to 700 characters", "per chunk (≈ 150 tokens)."),
        ("Overlap one sentence:", "a fact cut at a border is still found."),
        ("Embed with the title:", "“Remote Work Policy: …”."),
    ], size=13, gap=6, dot=A)
    result_table(sl, 7.65, 4.85, 4.98, ["8 documents →", "chunks", "avg", "max"], [("result", "16", "509", "698")],
                 widths=[1.9, 1.0, 0.9, 0.9], size=11, num_cols=("chunks", "avg", "max"))
    key_idea(sl, "A chunk should answer one question well: small enough to be precise, big enough to be understood.",
             y=6.3, color=A)
    notes(sl, """SALIH: Before we can embed anything, we have to decide what a unit of search is. If we embed a whole document, its vector is an average of many topics, and a question about one detail gets lost. If we embed single sentences, we lose the context around them. The solution is chunking: we split each document into passages of a useful size.

SALIH: Our strategy is simple and explainable. We split at paragraphs, and very long paragraphs at the end of sentences. Then we pack consecutive pieces into chunks of at most seven hundred characters, which is about one hundred fifty tokens. Every new chunk starts with the last sentence of the previous one. This overlap means that a fact cut at a border can still be found. And when we embed a chunk, we put the document title in front of it, so the vector knows what the passage is about.

SALIH: On the left you see the real result for the remote work policy: two chunks, of six hundred sixty-two and six hundred thirty-six characters. The sentence in bold, about working from another country, is the overlap: it ends chunk zero and starts chunk one. All eight documents became sixteen chunks, with five hundred nine characters on average.

SUDENAZ: And each chunk is one row in the chunks table from chapter two.

SALIH: Exactly. Which brings us to storage.""")


def storing(d):
    sl = d.slide()
    header(d, sl, "Vectors live in PostgreSQL, next to the data",
           "pgvector adds a vector type, distance operators and indexes.", A)
    code_panel(sl, 0.7, 2.2, 6.4, 2.85, """CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE chunks (
  id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  document_id BIGINT NOT NULL REFERENCES documents (id)
              ON DELETE CASCADE,
  chunk_index INT    NOT NULL,
  content     TEXT   NOT NULL,
  embedding   vector(768),
  embedding_model TEXT
);""", size=10.5, label="sql/001_schema.sql", spacing=1.08)
    code_panel(sl, 0.7, 5.2, 6.4, 0.98, """INSERT INTO chunks (document_id, chunk_index, content,
                    embedding, embedding_model)
VALUES (%s, %s, %s, %s::vector, %s);""", size=10.5, spacing=1.05)
    text(sl, 7.45, 2.2, 5.2, 0.35, "Why not a separate vector database?", 15, T["fg"], True)
    bullets(sl, 7.45, 2.7, 5.2, 3.4, [
        ("One system:", "one backup, one connection, one set of permissions."),
        ("Transactions:", "a document and its vectors are written together, or not at all."),
        ("Joins and filters:", "“only this collection” is a normal WHERE clause."),
        ("Cascades:", "delete a document → its vectors disappear too."),
        ("Model name per row:", "vectors of different models are never mixed."),
    ], size=13, gap=6, dot=A)
    key_idea(sl, "For most applications, PostgreSQL + pgvector is the simplest vector database.", y=6.3, color=A)
    notes(sl, """SALIH: Where do we store the vectors? Many tutorials use a separate vector database. We store them directly in PostgreSQL, thanks to the pgvector extension. It adds a new data type, vector, plus distance operators and special indexes.

SALIH: Our chunks table has a column embedding of type vector seven hundred sixty-eight. Writing a vector is a normal insert: the Python list is sent as text, and cast to the vector type. We also store the name of the model that produced the vector.

SUDENAZ: Why is the model name important?

SALIH: Because vectors from different models live in different spaces. A vector from nomic embed text and a vector from Gemini cannot be compared, even if both have seven hundred sixty-eight numbers. So we only ever compare vectors with the same model name. In fact, our public demo uses Gemini embeddings, and our laptop version uses nomic, with exactly the same code.

SALIH: Keeping vectors in PostgreSQL has big practical advantages: one system to back up and secure, transactions that write a document and its vectors together, normal SQL filters and joins, and cascading deletes. For most applications, this is the simplest vector database there is.""")


def operators(d):
    sl = d.slide()
    header(d, sl, "Nearest-neighbour search is one SQL query",
           "Order by distance, take the top k — with joins and filters like any other query.", A)
    code_panel(sl, 0.7, 2.2, 7.3, 3.95, """SELECT ch.id, d.title, c.name AS collection,
       ch.content,
       1 - (ch.embedding <=> %(qv)s::vector) AS score
FROM chunks ch
JOIN documents d   ON d.id = ch.document_id
JOIN collections c ON c.id = d.collection_id
WHERE ch.embedding_model = %(model)s
  AND (%(cid)s::bigint IS NULL OR d.collection_id = %(cid)s)
ORDER BY ch.embedding <=> %(qv)s::vector
LIMIT %(k)s;""", size=11.5, label="app/rag/retrieval.py · VECTOR_SQL")
    ops = [("<=>", "cosine distance", "text embeddings — our choice", A),
           ("<->", "Euclidean (L2) distance", "images, some embeddings", B),
           ("<#>", "negative inner product", "normalised vectors, fastest", V)]
    for i, (op, t, desc, col) in enumerate(ops):
        y = 2.2 + i * 1.0
        card(sl, 8.35, y, 4.28, 0.85, shadow_=False)
        text(sl, 8.5, y, 0.9, 0.85, op, 18, col, True, font=MONO, anchor="m")
        text(sl, 9.45, y + 0.1, 3.1, 0.35, t, 13, T["fg"], True)
        text(sl, 9.45, y + 0.45, 3.1, 0.35, desc, 11.5, T["muted"])
    text(sl, 8.35, 5.3, 4.28, 0.85, "The question's vector is a parameter, like every other user value.", 12,
         T["muted"], spacing=1.1)
    key_idea(sl, "Semantic search, filters, joins and citations — in a single statement.", y=6.3, color=A)
    notes(sl, """SALIH: Now the search itself. Nearest-neighbour search sounds complicated, but in PostgreSQL it is one query, and this is the exact query our application runs.

SALIH: We embed the question, and pass its vector as a parameter. Then we order all chunks by their distance to the question, using the cosine distance operator, the arrow with an equals sign. And we keep the top k. One minus the distance gives the similarity score, which our interface shows next to every source.

SALIH: Look at what else happens in the same statement. Two joins bring in the document title and the collection name, which we need for citations. The where clause makes sure we only compare vectors from the same model, and optionally restricts the search to one collection.

SUDENAZ: That is everything from chapter two, in one query: joins, filters, parameters.

SALIH: Right. pgvector has three distance operators. The cosine distance is the usual choice for text. The Euclidean distance and the negative inner product are used for other kinds of vectors. For normalised vectors, all three give the same ranking, but cosine is the clearest to explain.""")


def hnsw(d):
    sl = d.slide()
    header(d, sl, "Making it fast: approximate indexes",
           "Exact search compares the question with every vector. HNSW visits only a few.", A)
    card(sl, 0.7, 2.2, 6.0, 3.95)
    text(sl, 0.95, 2.32, 5.5, 0.3, "HNSW · HIERARCHICAL NAVIGABLE SMALL WORLD", 10.5, A, True)
    layers = [(2.85, 4, "layer 2 · few nodes, long jumps"), (3.85, 8, "layer 1"), (4.85, 14, "layer 0 · all vectors")]
    import random
    rnd = random.Random(7)
    prev = None
    for k, (y, n, lab) in enumerate(layers):
        rbox(sl, 0.95, y - 0.05, 5.5, 0.82, r=0.12, fill=A, alpha=0.05 + 0.03 * k)
        text(sl, 1.05, y + 0.52, 3.5, 0.25, lab, 9.5, T["muted"])
        xs = sorted(rnd.uniform(1.25, 6.2) for _ in range(n))
        for i in range(len(xs) - 1):
            line(sl, xs[i], y + 0.28, xs[i + 1], y + 0.28, T["line"], 1)
        for x in xs:
            circle(sl, x, y + 0.28, 0.13, fill=A if k < 2 else T["faint"])
        if prev:
            arrow(sl, prev, y - 0.65, prev + 0.25, y + 0.15, R, 1.75, dash=True)
        prev = xs[len(xs) // 2]
    text(sl, 1.0, 5.75, 5.5, 0.35, "Start at the top, greedily move closer, then go one layer down.", 11,
         T["fg"])
    code_panel(sl, 7.0, 2.2, 5.63, 0.95, """CREATE INDEX ON chunks
  USING hnsw (embedding vector_cosine_ops);""", size=11)
    rows = [("Exact (no index)", "100 %", "slow on millions", "small tables"),
            ("HNSW", "typ. 95–99 %", "very fast", "default choice"),
            ("IVFFlat", "typ. 90–98 %", "fast", "fast to build")]
    result_table(sl, 7.0, 3.35, 5.63, ["method", "recall", "speed", "when"], rows,
                 widths=[1.45, 1.3, 1.45, 1.3], size=10.5)
    text(sl, 7.0, 4.95, 5.63, 1.2, "With 16 chunks PostgreSQL still scans the table — just like the full-text "
                                   "index in chapter 2. The index starts to pay off with thousands of rows.", 12,
         T["muted"], spacing=1.1)
    key_idea(sl, "Approximate = trading a tiny bit of recall for a huge gain in speed.", y=6.3, color=A)
    notes(sl, """SALIH: Our query has to compute the distance between the question and every stored vector. With sixteen chunks that takes no time. With ten million chunks, it does. The solution is an approximate nearest-neighbour index, and the most popular one is HNSW: hierarchical navigable small world.

SALIH: The picture shows the idea. HNSW builds a graph in several layers. The top layer contains only a few vectors, connected by long links. Each lower layer contains more vectors, and the bottom layer contains all of them. A search starts at the top, jumps greedily towards the question, and then goes down one layer and repeats, with shorter and shorter steps. Like using motorways first, and small streets only at the end.

SUDENAZ: And approximate means it can miss the true nearest neighbour?

SALIH: Occasionally, yes. That is the trade-off: with typical settings HNSW finds well over ninety-five percent of the true neighbours, but much faster, and the settings let you trade speed for recall. The alternative, IVFFlat, is faster to build but a bit less accurate. Creating the index is one line of SQL. And just like the full-text index in chapter two, with our sixteen chunks PostgreSQL still prefers a simple scan; the index pays off with thousands of rows.""")


def hybrid(d):
    sl = d.slide()
    header(d, sl, "Hybrid search: the best of both",
           "Combine keyword ranks and vector ranks with Reciprocal Rank Fusion.", A)
    text(sl, 0.7, 2.2, 6.0, 0.45, "score = 1/(60 + rank_vector) + 1/(60 + rank_keyword)", 13, T["fg"], True,
         font=MONO)
    rows = [("passage A", "1", "3", "0.0323  (both)"),
            ("passage B", "2", "—", "0.0161"),
            ("passage C", "—", "1", "0.0164")]
    result_table(sl, 0.7, 2.85, 6.0, ["", "vector rank", "keyword rank", "RRF score"], rows,
                 widths=[1.3, 1.3, 1.4, 1.9], size=11)
    bullets(sl, 0.7, 4.45, 6.0, 1.7, [
        ("Found by both", "→ rises to the top."),
        ("Found by one", "→ still counts."),
        ("Ranks, not scores:", "ts_rank and cosine are on different scales, ranks are comparable."),
    ], size=13, gap=6, dot=A)
    code_panel(sl, 7.0, 2.2, 5.63, 3.95, """WITH vector AS (
  SELECT id, row_number() OVER (
    ORDER BY embedding <=> %(qv)s::vector) AS rank
  FROM chunks … LIMIT 20
), keyword AS (
  SELECT id, row_number() OVER (
    ORDER BY ts_rank(search, q) DESC) AS rank
  FROM chunks … WHERE search @@ q LIMIT 20
), fused AS (
  SELECT coalesce(v.id, k.id) AS id,
    coalesce(1.0 / (60 + v.rank), 0)
  + coalesce(1.0 / (60 + k.rank), 0) AS score
  FROM vector v FULL OUTER JOIN keyword k
       ON k.id = v.id
)
SELECT … FROM fused ORDER BY score DESC LIMIT %(k)s;""", size=10, label="HYBRID_SQL (shortened)", spacing=1.05)
    key_idea(sl, "Vectors understand meaning; keywords catch exact names, codes and numbers. Use both.", y=6.3,
             color=A)
    notes(sl, """SALIH: Vector search understands meaning, but it has a weakness of its own: exact names, product codes and numbers. To an embedding model, error code four zero four and error code four zero three look almost the same. Keyword search is very good at exactly these cases. So the best systems use both. That is called hybrid search.

SALIH: The problem is that the two scores are on completely different scales. A cosine similarity of zero point seven and a ts rank of zero point zero six can't simply be added. The solution is reciprocal rank fusion. We ignore the scores and use only the ranks. Every passage gets one divided by sixty plus its rank in the vector list, plus one divided by sixty plus its rank in the keyword list. A passage found by both methods rises to the top, and a passage found by only one still counts.

SUDENAZ: And the sixty?

SALIH: It is a constant from the original paper that keeps the first places from dominating too much. On the right you see that the whole fusion is again SQL: two CTEs with window functions, a full outer join, and an order by. Hybrid is the default mode of our assistant.""")


def results(d):
    sl = d.slide()
    header(d, sl, "Does it work? Seven paraphrased questions",
           "Same questions as in chapter 2. Real results from scripts/compare_search.py.", A)
    rows = [("How much time off do I get?", "—", "✓ 0.79", "✓"),
            ("Money back for a train ticket?", "—", "✓ 0.59", "✓"),
            ("I clicked a suspicious link…", "—", "✓ 0.63", "✓"),
            ("What happens on my first day?", "—", "✓ 0.60", "✓"),
            ("Can I work from home?", "✓", "✓ 0.74", "✓"),
            ("How do I make my queries faster?", "✗", "✗ (2nd)", "✗ (2nd)"),
            ("What does the operator <=> compute?", "—", "✗ (2nd)", "✗ (2nd)")]
    result_table(sl, 0.7, 2.2, 7.4, ["question", "keyword", "vector", "hybrid"], rows,
                 widths=[4.1, 1.0, 1.15, 1.05], size=10.5, row_h=0.4)
    for i, (lab, vals, col) in enumerate([("top-1 correct", ("1/7", "5/7", "5/7"), B),
                                          ("in the top 3", ("1/7", "7/7", "7/7"), G)]):
        y = 2.2 + i * 1.35
        card(sl, 8.45, y, 4.18, 1.15, shadow_=False)
        text(sl, 8.65, y + 0.1, 3.8, 0.3, lab.upper(), 10, col, True)
        for j, (m, v) in enumerate(zip(("keyword", "vector", "hybrid"), vals)):
            text(sl, 8.65 + j * 1.3, y + 0.4, 1.2, 0.45, v, 20, T["fg"] if j else T["muted"], True)
            text(sl, 8.65 + j * 1.3, y + 0.8, 1.2, 0.3, m, 10, T["muted"])
    card(sl, 8.45, 4.95, 4.18, 1.2, fill="FFF5F5", shadow_=False)
    text(sl, 8.65, 5.0, 3.85, 1.1, "Question not in the documents (“laptop repair bill”): the nearest passage "
                                   "still scores 0.59. Retrieval can't say “I don't know”.", 11, T["fg"], spacing=1.1)
    key_idea(sl, "Retrieval finds candidates; the language model must still read, choose and refuse.", y=6.3,
             color=A)
    notes(sl, """SALIH: Let's test it. These are the same seven questions that Sudenaz used at the end of chapter two, written the way real users ask. The result: keyword search found one of seven. Vector search ranks the right document first for five of seven, and, more importantly, the right document is in the top three for all seven questions. Hybrid search gives the same result on this small data set.

SALIH: The two failures are instructive. How do I make my queries faster lands first on the pgvector note, because it talks about making search fast; the note on indexes is second. And a question about the symbol arrow equals is hard for any embedding model, because a symbol carries little meaning. In both cases, the right answer is still in second place.

SUDENAZ: What about a question whose answer is not in the documents at all?

SALIH: That is the most important lesson. We asked who pays for a laptop repair, which our documents don't cover. The nearest passage still has a similarity of zero point five nine, which is as high as some correct answers. Retrieval always returns something. It can't say I don't know. That job belongs to the language model, and to the pipeline we design in the next chapter.""")


def chapter_recap(d):
    sl = recap(d, [
        ("Embeddings capture meaning", "Text → 768 numbers; similar meaning → small angle."),
        ("Chunk, embed, store in PostgreSQL", "vector(768) next to the data, with the model name."),
        ("Search = ORDER BY distance LIMIT k", "<=> plus joins and filters; HNSW makes it fast."),
        ("Hybrid and honest", "RRF combines both; retrieval alone can't refuse."),
    ], "Chapter 4 · Architecture & design", color=A)
    notes(sl, """SALIH: Let's recap chapter three. Embeddings turn text into vectors, and similar meaning becomes a small angle between vectors, measured by cosine similarity.

SALIH: We split documents into overlapping chunks, embed them together with their title, and store the vectors directly in PostgreSQL, next to the data, together with the name of the model. Searching is one SQL query: order by distance, limit k, with joins and filters, and an HNSW index makes it fast on large tables. Hybrid search combines keyword and vector ranks with reciprocal rank fusion.

SUDENAZ: And retrieval alone can't say I don't know. So in chapter four we put all the pieces together and design the complete system: the database, the RAG pipeline and the API.""")


def build(d):
    d.chapter = "Chapter 3 · Embeddings & vector search"
    divider(d)
    what_is_embedding(d)
    similarity(d)
    ranking(d)
    chunking(d)
    storing(d)
    operators(d)
    hnsw(d)
    hybrid(d)
    results(d)
    chapter_recap(d)
