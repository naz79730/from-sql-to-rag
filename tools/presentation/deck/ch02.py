"""Chapter 2 · Relational databases & SQL (Sudenaz).

Every query and every result on these slides comes from the demo application:
examples/document-assistant/sql/003_practical_queries.sql and doc/sql-output/.
"""
from layouts import *

B = T["blue"]
A = T["amber"]
G = T["green"]
R = T["red"]


def divider(d):
    sl = section(d, 2, "Relational databases & SQL",
                 "Model the data well, query it precisely, keep it consistent — the foundation of every RAG system.",
                 "sude", 16)
    notes(sl, """SUDENAZ: Chapter two. Now I take over, and we start where every reliable RAG system starts: with the data. In this chapter we will design tables, connect them with keys, protect them with constraints, and query them with SQL. Every query you will see is part of our repository, and every result on the slides is the real output from our database.""")


def from_sheet(d):
    sl = d.slide()
    header(d, sl, "From one big sheet to related tables", "Normalisation: store every fact exactly once.", B)
    # left: flat sheet with repeated data
    text(sl, 0.7, 2.2, 5.6, 0.3, "ONE FLAT TABLE", 10.5, R, True)
    cols = ["collection", "collection_description", "title"]
    rows = [("Lumen Labs Handbook", "Employee handbook of…", "Remote Work Policy"),
            ("Lumen Labs Handbook", "Employee handbook of…", "Vacation and Leave"),
            ("Lumen Labs Handbook", "Employee handbook of…", "Expense Reimbursement"),
            ("Lumen Labs Handbok", "Employee handbook…", "Onboarding Checklist")]
    result_table(sl, 0.7, 2.55, 5.75, cols, rows, widths=[1.85, 2.05, 1.85], size=10)
    rbox(sl, 0.82, 3.0, 3.85, 1.45, r=0.08, fill=R, alpha=0.07, line=R, line_alpha=0.5)
    rbox(sl, 0.82, 4.07, 1.75, 0.36, r=0.08, fill=R, alpha=0.12)
    bullets(sl, 0.7, 4.75, 5.75, 1.4, [
        ("Repeated:", "the same description is stored again in every row."),
        ("Inconsistent:", "one typo (“Handbok”) creates a second collection."),
    ], size=13, gap=6, dot=R)
    arrow(sl, 6.65, 3.55, 7.25, 3.55, B, 2.5)
    # right: two tables
    text(sl, 7.45, 2.2, 5.2, 0.3, "TWO RELATED TABLES", 10.5, G, True)
    result_table(sl, 7.45, 2.55, 5.18, ["id", "name"], [("1", "Lumen Labs Handbook"), ("2", "Database Notes")],
                 widths=[0.6, 4.4], size=10.5, label="collections", row_h=0.34)
    result_table(sl, 7.45, 4.3, 5.18, ["id", "collection_id", "title"],
                 [("1", "1", "Remote Work Policy"), ("2", "1", "Vacation and Leave"), ("6", "2", "Relational Model…")],
                 widths=[0.6, 1.55, 2.85], size=10.5, label="documents")
    key_idea(sl, "A foreign key replaces repeated text with a reference: one fact, one place.", y=6.3, color=B)
    notes(sl, """SUDENAZ: Imagine we stored our documents the way many people start: in one big spreadsheet. Every row is a document, and next to it we write the name of its collection and the description of that collection.

SUDENAZ: Look at the left side. The same description is repeated in every row of the handbook. That wastes space, but the real problem is consistency. In the last row somebody typed Handbok, without the second o. For a computer, that is now a different collection. And if the description changes, we have to find and update every single copy.

SALIH: So how does a relational database solve this?

SUDENAZ: By splitting the data into two related tables. The collections table stores every collection exactly once, with its own id. The documents table stores only a reference: the column collection id, which points to a row in collections. That reference is called a foreign key. Now a collection name exists in exactly one place, and a typo can't silently create a new collection. This process is called normalisation, and its goal is simple: store every fact exactly once.""")


def keys_relationships(d):
    sl = d.slide()
    header(d, sl, "Keys and relationships in our assistant",
           "Primary keys identify rows; foreign keys connect them.", B)

    def entity(x, y, w, name, cols, color):
        h = 0.5 + 0.3 * len(cols)
        card(sl, x, y, w, h)
        rbox(sl, x, y, w, 0.46, r=0.14, fill=color, alpha=0.12)
        text(sl, x + 0.2, y, w - 0.3, 0.46, name, 14, color, True, font=MONO, anchor="m")
        for k, (cname, tag) in enumerate(cols):
            yy = y + 0.52 + k * 0.3
            text(sl, x + 0.2, yy, w - 1.0, 0.28, cname, 11, T["fg"], font=MONO, anchor="m")
            if tag:
                text(sl, x + w - 0.75, yy, 0.6, 0.28, tag, 9, color if tag == "PK" else T["muted"], True,
                     align="r", anchor="m")
        return h

    entity(0.7, 2.35, 2.75, "collections", [("id", "PK"), ("name", "UQ"), ("description", "")], B)
    entity(4.05, 2.35, 2.75, "documents", [("id", "PK"), ("collection_id", "FK"), ("title", ""), ("content", "")], B)
    entity(7.4, 2.35, 2.75, "chunks", [("id", "PK"), ("document_id", "FK"), ("content", ""), ("embedding", "")], A)
    entity(7.4, 4.55, 2.75, "question_sources", [("question_id", "PK FK"), ("rank", "PK"), ("chunk_id", "FK")], G)
    entity(10.45, 4.55, 2.2, "questions", [("id", "PK"), ("question", ""), ("answer", "")], G)
    # relationships
    arrow(sl, 3.45, 3.0, 4.05, 3.0, B, 2)
    text(sl, 3.43, 2.62, 0.7, 0.3, "1 : N", 10, B, True, align="c")
    arrow(sl, 6.8, 3.0, 7.4, 3.0, A, 2)
    text(sl, 6.78, 2.62, 0.7, 0.3, "1 : N", 10, A, True, align="c")
    arrow(sl, 8.78, 3.95, 8.78, 4.55, G, 2)
    arrow(sl, 10.45, 5.05, 10.15, 5.05, G, 2)
    text(sl, 10.12, 4.2, 1.4, 0.3, "N : M", 10, G, True)
    bullets(sl, 0.7, 4.55, 6.4, 1.6, [
        ("Primary key (PK):", "a unique, never-changing id for each row."),
        ("Foreign key (FK):", "a column that must match a primary key in another table."),
        ("Many-to-many:", "one question cites many passages, one passage serves many questions → a junction table."),
    ], size=13, gap=7, dot=B)
    key_idea(sl, "Citations in RAG are just joins: chunk → document → collection.", y=6.3, color=B)
    notes(sl, """SUDENAZ: Here is the complete data model of our assistant. It has five tables, and each one has a primary key, usually a column called id. A primary key is unique and never changes, so it identifies exactly one row.

SUDENAZ: The arrows are foreign keys. A collection contains many documents: that is a one-to-many relationship, and the foreign key collection id lives in the child table, documents. In the same way, one document is split into many chunks, the small passages we will search later.

SUDENAZ: The green part is more interesting. One question can cite several passages, and one passage can be used to answer many different questions. That is a many-to-many relationship, and a relational database models it with a junction table. Our junction table is called question sources. Its primary key is a combination of two columns: the question id and the rank of the passage in the prompt.

SALIH: And this is where the RAG side benefits directly. When the model cites passage number one, we follow the keys: from the chunk, to its document, to its collection. A citation is just a join.""")


def constraints(d):
    sl = d.slide()
    header(d, sl, "Constraints: the database protects itself",
           "Rules declared once in the schema hold for every program that writes data.", B)
    code = """CREATE TABLE documents (
  id            BIGINT GENERATED ALWAYS AS IDENTITY
                PRIMARY KEY,
  collection_id BIGINT NOT NULL
                REFERENCES collections (id)
                ON DELETE RESTRICT,
  title   TEXT NOT NULL
          CHECK (length(btrim(title)) BETWEEN 1 AND 200),
  content TEXT NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (collection_id, title)
);"""
    code_panel(sl, 0.7, 2.2, 6.55, 3.95, code, size=12, label="sql/001_schema.sql")
    items = [("NOT NULL", "the value is required"),
             ("REFERENCES … ON DELETE RESTRICT", "a collection with documents can't be deleted"),
             ("CHECK", "a rule on the value: a title of 1–200 visible characters"),
             ("UNIQUE (collection_id, title)", "no two documents with the same title in one collection"),
             ("ON DELETE CASCADE (chunks)", "deleting a document deletes its passages")]
    for i, (t, desc) in enumerate(items):
        callout(sl, 7.6, 2.2 + i * 0.79, 5.05, i + 1, t, desc, B, h=0.75)
    key_idea(sl, "Validate in the API for good messages; enforce in the database for guaranteed truth.", y=6.3,
             color=B)
    notes(sl, """SUDENAZ: Keys are only the beginning. A relational database lets us declare rules, called constraints, directly in the schema. This is a shortened version of our documents table.

SUDENAZ: Not null means a value is required. References creates the foreign key, so a document can never point to a collection that doesn't exist. The option on delete restrict goes one step further: PostgreSQL refuses to delete a collection while it still contains documents. Check describes a rule on the value itself; here, a title must have between one and two hundred visible characters. And unique on the pair collection id and title means one collection cannot contain two documents with the same title.

SUDENAZ: For the chunks table we chose the opposite behaviour, on delete cascade: when a document is deleted, its passages are deleted automatically, because they make no sense on their own.

SALIH: But our API already validates the input. Why check twice?

SUDENAZ: Because they have different jobs. The API gives the user a friendly error message. The database guarantees the rule for every program, every script and every future bug. Validate in the API, enforce in the database.""")


def crud(d):
    sl = d.slide()
    header(d, sl, "CRUD: four statements behind every REST API",
           "Create, read, update, delete — and how each one maps to HTTP.", B)
    rows = [("POST /api/documents", "INSERT … RETURNING id", "201 Created + Location"),
            ("GET /api/documents/9", "SELECT … WHERE id = $1", "200 OK · 404 if no row"),
            ("PUT / PATCH /api/documents/9", "UPDATE … SET … WHERE id = $1", "200 OK · 404 · 409"),
            ("DELETE /api/documents/9", "DELETE … WHERE id = $1 RETURNING id", "204 No Content · 404")]
    y = 2.25
    for i, (http, sql, status) in enumerate(rows):
        col = [G, B, A, R][i]
        card(sl, 0.7, y + i * 0.82, 11.93, 0.68, shadow_=False)
        box(sl, 0.7, y + i * 0.82 + 0.14, 0.06, 0.4, fill=col)
        text(sl, 0.95, y + i * 0.82, 3.7, 0.68, http, 13, T["fg"], True, font=MONO, anchor="m")
        text(sl, 4.75, y + i * 0.82, 4.3, 0.68, sql_runs(sql, T["code"] | {"fg": T["fg"], "kw": B, "param": A}),
             12.5, T["fg"], anchor="m")
        text(sl, 9.2, y + i * 0.82, 3.3, 0.68, status, 12.5, T["muted"], anchor="m")
    code_panel(sl, 0.7, 5.6, 11.93, 0.62, "INSERT INTO documents (collection_id, title, source, content) "
                                          "VALUES ($1, $2, $3, $4) RETURNING id;", size=12)
    notes(sl, """SUDENAZ: Every REST API we build in this project is, underneath, four SQL statements. Together they are called CRUD: create, read, update and delete.

SUDENAZ: A POST request creates a resource, and becomes an insert statement. Notice returning id at the end: PostgreSQL gives us the new primary key in the same statement, and we answer with status two hundred one, created, and a Location header pointing to the new document.

SUDENAZ: A GET request becomes a select with a where clause on the primary key. If no row comes back, the correct answer is four hundred four, not found. PUT and PATCH become an update. PUT replaces the whole document, PATCH changes only the fields that were sent. And DELETE becomes a delete statement. Here we use returning again: if no id comes back, nothing was deleted, so we answer four hundred four; otherwise two hundred four, no content.

SALIH: And the dollar one, dollar two in the statements?

SUDENAZ: Those are parameters. The values are sent separately from the SQL text. We will see at the end of this chapter why that matters so much for security.""")


def joins(d):
    sl = d.slide()
    header(d, sl, "Joins: combining related rows", "INNER JOIN keeps matches; LEFT JOIN keeps every row on the left.", B)
    code_panel(sl, 0.7, 2.2, 6.0, 1.55, """SELECT c.name AS collection, d.title
FROM documents d
JOIN collections c ON c.id = d.collection_id
ORDER BY c.name, d.title;""", size=12)
    result_table(sl, 0.7, 3.95, 6.0, ["collection", "title"],
                 [("Database Notes", "Indexes and EXPLAIN"), ("Database Notes", "Relational Model Basics"),
                  ("Database Notes", "Vector Search with pgvector"), ("Lumen Labs Handbook", "Expense Reimbursement"),
                  ("…", "8 rows")], widths=[2.4, 3.5], size=10.5, row_h=0.33)
    code_panel(sl, 7.0, 2.2, 5.63, 1.7, """SELECT c.name, count(d.id) AS documents
FROM collections c
LEFT JOIN documents d
       ON d.collection_id = c.id
GROUP BY c.id, c.name;""", size=12)
    result_table(sl, 7.0, 4.1, 5.63, ["name", "documents"],
                 [("Lumen Labs Handbook", "5"), ("Database Notes", "3"), ("Empty Collection", "0")],
                 widths=[3.9, 1.6], size=11, num_cols=("documents",),
                 label="After adding an empty collection — an INNER JOIN would drop it")
    key_idea(sl, "Choose the join by the question: “only matches” or “everything, even without matches”.", y=6.3,
             color=B)
    notes(sl, """SUDENAZ: Because the data is split into tables, we need a way to put it back together. That is a join.

SUDENAZ: On the left is an inner join between documents and collections. For every document, PostgreSQL finds the collection whose id equals the document's collection id, and returns them together as one row. An inner join only returns rows that have a match on both sides. The result is all eight documents with their collection names.

SUDENAZ: On the right is a left join, and the order matters. We start from collections, and for each collection we attach its documents. If a collection has no documents at all, a left join still keeps it, and the document columns are simply null. Counting the document ids then gives zero.

SALIH: So the empty collection only shows up with the left join.

SUDENAZ: Exactly. With an inner join it would disappear from the list, and a user interface would never show it. Our API uses this left join for the collections endpoint, and that is why new, empty collections appear immediately. Choose the join by the question you are asking.""")


def aggregation(d):
    sl = d.slide()
    header(d, sl, "Aggregation: GROUP BY and HAVING", "Turn many rows into one summary row per group.", B)
    code_panel(sl, 0.7, 2.2, 6.4, 2.2, """SELECT c.name,
       count(d.id)            AS documents,
       sum(length(d.content)) AS total_chars,
       round(avg(length(d.content))) AS avg_chars
FROM collections c
JOIN documents d ON d.collection_id = c.id
GROUP BY c.name
HAVING avg(length(d.content)) > 900;""", size=12)
    result_table(sl, 0.7, 4.6, 6.4, ["name", "documents", "total_chars", "avg_chars"],
                 [("Database Notes", "3", "3070", "1023")], widths=[2.3, 1.3, 1.4, 1.2], size=11,
                 num_cols=("documents", "total_chars", "avg_chars"), label="Result: only one group passes HAVING")
    steps = [("FROM / JOIN", "build the rows"), ("WHERE", "filter rows"), ("GROUP BY", "form groups"),
             ("HAVING", "filter groups"), ("SELECT", "compute columns"), ("ORDER BY / LIMIT", "sort and cut")]
    text(sl, 7.55, 2.2, 5, 0.35, "The order PostgreSQL evaluates a query", 14, T["fg"], True)
    for i, (t, desc) in enumerate(steps):
        y = 2.7 + i * 0.56
        number_badge(sl, 7.75, y + 0.2, i + 1, B, d=0.34, size=10)
        text(sl, 8.1, y, 2.2, 0.4, t, 13, T["fg"], True, font=MONO, anchor="m")
        text(sl, 10.35, y, 2.3, 0.4, desc, 12, T["muted"], anchor="m")
    key_idea(sl, "WHERE filters rows before grouping; HAVING filters groups after grouping.", y=6.3, color=B)
    notes(sl, """SUDENAZ: Joins combine rows. Aggregation does the opposite: it collapses many rows into one summary row per group. The aggregate functions are count, sum, average, minimum and maximum.

SUDENAZ: This query groups the documents by collection, and for each collection computes the number of documents, the total number of characters and the average length. The last line, having, keeps only the groups whose average length is above nine hundred characters. In our data, only the Database Notes collection passes, with three documents and an average of one thousand twenty-three characters.

SALIH: Why can't we write that condition in the where clause?

SUDENAZ: Because of the order in which PostgreSQL evaluates a query, shown on the right. It is not the order we write it. First the rows are built from the tables and joins, then where filters individual rows, then the rows are grouped, then having filters whole groups, and only then the select list is computed, sorted and limited. At the time where runs, the groups and their averages don't exist yet. So the rule is: where filters rows, having filters groups.""")


def windows(d):
    sl = d.slide()
    header(d, sl, "Window functions and CTEs", "Calculations across rows — without collapsing them.", B)
    code_panel(sl, 0.7, 2.2, 5.9, 1.55, """SELECT id, title,
       count(*) OVER () AS total
FROM documents
ORDER BY id LIMIT 3 OFFSET 0;""", size=12)
    result_table(sl, 0.7, 3.95, 5.9, ["id", "title", "total"],
                 [("1", "Remote Work Policy", "8"), ("2", "Vacation and Leave", "8"), ("3", "Expense Reimbursement", "8")],
                 widths=[0.6, 4.0, 1.0], size=11, num_cols=("total",), label="Page 1 of the list + the total count")
    code_panel(sl, 6.9, 2.2, 5.73, 2.35, """WITH ranked AS (
  SELECT c.name AS collection, d.title,
    row_number() OVER (PARTITION BY c.id
      ORDER BY length(d.content) DESC) AS rn
  FROM documents d
  JOIN collections c ON c.id = d.collection_id
)
SELECT collection, title FROM ranked WHERE rn = 1;""", size=11.5)
    result_table(sl, 6.9, 4.75, 5.73, ["collection", "title"],
                 [("Lumen Labs Handbook", "Remote Work Policy"), ("Database Notes", "Relational Model Basics")],
                 widths=[2.6, 3.0], size=10.5, label="The longest document per collection")
    key_idea(sl, "GROUP BY collapses rows; OVER (…) keeps every row and adds a value computed across rows.", y=6.3,
             color=B)
    notes(sl, """SUDENAZ: Window functions are one of the most useful features of modern SQL, and our API uses one in its list endpoint.

SUDENAZ: On the left, count star over empty brackets counts all rows of the result, but unlike group by, it does not collapse them. Every row keeps its own id and title, and gets the total as an extra column. Then limit and offset cut out one page. So with a single query, our API returns the first page of documents and also knows that there are eight in total, which the user interface needs for paging.

SUDENAZ: On the right, the window is partitioned by collection, and ordered by length. Row number numbers the documents inside each collection, from the longest to the shortest. To filter on that number, we first give the query a name with the keyword with. This is called a common table expression, or CTE. It reads like a temporary table: first rank the documents, then keep rank one. The result is the longest document of each collection.

SALIH: So partition by is a bit like group by, but without losing the rows.

SUDENAZ: Exactly.""")


def fanout(d):
    sl = d.slide()
    header(d, sl, "A classic mistake: the fan-out trap",
           "Joining two one-to-many relationships multiplies rows — and silently breaks your totals.", R)
    card(sl, 0.7, 2.2, 5.85, 3.9)
    text(sl, 0.95, 2.35, 5.4, 0.3, "WRONG", 10.5, R, True)
    code_panel(sl, 0.95, 2.7, 5.35, 1.6, """SELECT c.name, sum(length(d.content))
FROM collections c
LEFT JOIN documents d ON d.collection_id = c.id
LEFT JOIN chunks ch   ON ch.document_id = d.id
GROUP BY c.name;""", size=10.5)
    result_table(sl, 0.95, 4.45, 5.35, ["name", "sum (wrong)", "correct"],
                 [("Lumen Labs Handbook", "8834", "4417"), ("Database Notes", "6140", "3070")],
                 widths=[2.55, 1.35, 1.25], size=10.5, num_cols=("sum (wrong)", "correct"))
    text(sl, 0.95, 5.65, 5.4, 0.4, "Every document has 2 chunks → every length is counted twice.", 11.5, R)
    card(sl, 6.8, 2.2, 5.83, 3.9)
    text(sl, 7.05, 2.35, 5.4, 0.3, "RIGHT — aggregate each level first (our /api/stats)", 10.5, G, True)
    code_panel(sl, 7.05, 2.7, 5.33, 3.2, """WITH doc_stats AS (
  SELECT collection_id, count(*) AS documents,
         sum(length(content))     AS chars
  FROM documents GROUP BY collection_id
), chunk_stats AS (
  SELECT d.collection_id, count(ch.id) AS chunks
  FROM chunks ch JOIN documents d ON d.id = ch.document_id
  GROUP BY d.collection_id
)
SELECT c.name, ds.documents, ds.chars, cs.chunks
FROM collections c
LEFT JOIN doc_stats ds   ON ds.collection_id = c.id
LEFT JOIN chunk_stats cs ON cs.collection_id = c.id;""", size=9.5, spacing=1.08)
    key_idea(sl, "Never aggregate across two independent one-to-many joins in one step.", y=6.3, color=R,
             label="Rule")
    notes(sl, """SUDENAZ: Now a mistake that I find very instructive, because the query runs without any error, and still returns wrong numbers. It's called the fan-out trap.

SUDENAZ: On the left, we want the total length of all documents per collection, and we also join chunks, because we would like to count them in the same query. The problem: a document with two chunks now appears in two rows after the join, so its length is added twice. In our database every document has exactly two chunks, and the result is exactly double: eight thousand eight hundred thirty-four characters for the handbook, instead of the correct four thousand four hundred seventeen. And the more passages we index, the bigger the total grows, although the documents themselves haven't changed at all.

SALIH: And nothing warns you.

SUDENAZ: Nothing. That is why it is dangerous. The fix is on the right, and it is exactly the query behind our statistics endpoint. We aggregate each level separately in its own CTE: documents per collection in one, chunks per collection in the other. Each CTE returns at most one row per collection. Only then we join them to the collections. Now no row can be multiplied. The rule: never aggregate across two independent one-to-many joins in a single step.""")


def transactions(d):
    sl = d.slide()
    header(d, sl, "Transactions and triggers", "All or nothing — and rules that run inside the database.", B)
    code_panel(sl, 0.7, 2.2, 6.3, 2.2, """BEGIN;
UPDATE documents
   SET source = 'handbook/remote-work-v2.md'
 WHERE title = 'Remote Work Policy'
RETURNING id, source,
          updated_at > created_at AS touched;
ROLLBACK;   -- undo: nothing is saved""", size=12)
    result_table(sl, 0.7, 4.6, 6.3, ["id", "source", "touched"],
                 [("1", "handbook/remote-work-v2.md", "true")], widths=[0.5, 4.3, 1.2], size=10.5,
                 num_cols=())
    acid = [("A", "Atomicity", "all statements succeed, or none does"),
            ("C", "Consistency", "constraints hold after every transaction"),
            ("I", "Isolation", "others never see half-finished work"),
            ("D", "Durability", "committed data survives a crash")]
    for i, (l, t, desc) in enumerate(acid):
        y = 2.2 + i * 0.62
        rbox(sl, 7.35, y, 0.5, 0.5, r=0.12, fill=B, alpha=0.12)
        text(sl, 7.35, y, 0.5, 0.5, l, 16, B, True, align="c", anchor="m")
        text(sl, 8.0, y - 0.02, 1.8, 0.3, t, 13, T["fg"], True)
        text(sl, 8.0, y + 0.25, 4.6, 0.3, desc, 11.5, T["muted"])
    code_panel(sl, 7.35, 4.75, 5.28, 1.35, """CREATE TRIGGER documents_touch_updated_at
  BEFORE UPDATE ON documents
  FOR EACH ROW EXECUTE FUNCTION touch_updated_at();""", size=10)
    key_idea(sl, "One HTTP request = one transaction: our API commits on success and rolls back on error.", y=6.3,
             color=B)
    notes(sl, """SUDENAZ: A transaction groups several statements into one unit of work. Between begin and commit, either everything succeeds, or nothing is saved.

SUDENAZ: In this example, we start a transaction and update the source of a document. Returning shows the new value, and a column called touched, which tells us that updated at is now later than created at. But then we roll back, and the change disappears completely, as if it never happened.

SUDENAZ: Transactions give us the four ACID guarantees. Atomicity: all or nothing. Consistency: constraints hold after every transaction. Isolation: other users never see half-finished work. And durability: once committed, data survives even a crash.

SALIH: And who changed updated at? We didn't set it in the update.

SUDENAZ: A trigger did. At the bottom right, a trigger runs a small function before every update of a document, and sets updated at to the current time. So the timestamp is always correct, no matter which program changes the row. In our API, every HTTP request runs in its own transaction: it commits when the request succeeds, and rolls back when anything fails.""")


def indexes(d):
    sl = d.slide()
    header(d, sl, "Indexes and EXPLAIN", "How PostgreSQL finds rows fast — and how to check that it does.", B)
    code_panel(sl, 0.7, 2.2, 6.2, 1.1, """EXPLAIN SELECT title FROM documents
WHERE search @@ websearch_to_tsquery('english', 'phishing');""", size=11)
    result_table(sl, 0.7, 3.45, 6.2, ["QUERY PLAN — 8 rows: whole table is cheapest"],
                 [("Seq Scan on documents  (cost=0.00..15.38)",), ("  Filter: (search @@ 'phish'::tsquery)",)],
                 widths=[6.0], size=10.5)
    result_table(sl, 0.7, 4.75, 6.2, ["QUERY PLAN — with SET enable_seqscan = off"],
                 [("Bitmap Heap Scan on documents",), ("  -> Bitmap Index Scan on documents_search_idx",)],
                 widths=[6.0], size=10.5)
    text(sl, 7.25, 2.2, 5.4, 0.35, "Rules of thumb", 16, T["fg"], True)
    bullets(sl, 7.25, 2.65, 5.4, 3.5, [
        ("B-tree", "(default): =, <, >, BETWEEN, ORDER BY."),
        ("GIN:", "full-text search, arrays, JSON."),
        ("HNSW:", "nearest neighbours of vectors (chapter 3)."),
        ("Foreign keys", "are not indexed automatically — index them yourself."),
        ("Indexes cost", "disk space and slower writes: index what you filter, join and sort on."),
        ("Measure", "with EXPLAIN ANALYZE instead of guessing."),
    ], size=12.5, gap=6, dot=B)
    key_idea(sl, "The planner chooses: an index is used only when it is cheaper than reading the table.", y=6.3,
             color=B)
    notes(sl, """SUDENAZ: Without an index, PostgreSQL answers a query by reading the whole table, row by row. That is called a sequential scan. An index is an additional data structure, like the index at the back of a book, that leads directly to the matching rows.

SUDENAZ: Explain shows the plan that PostgreSQL has chosen. Here we search the documents for the word phishing. Interestingly, the plan is a sequential scan, although we created an index. Why? Because our table has only eight rows. Reading eight rows is cheaper than using the index. The planner estimates the cost of every option and picks the cheapest one.

SUDENAZ: To prove that the index works, we temporarily forbid sequential scans. Now the plan uses a bitmap index scan on our full-text index. On a table with thousands of documents, the planner chooses this plan by itself.

SALIH: Which index should I use when?

SUDENAZ: The default B-tree for equality, ranges and sorting. GIN for full-text search. And HNSW for vectors, which Salih explains in the next chapter. One trap: PostgreSQL does not index foreign keys automatically, so we did it ourselves. And always measure with explain analyze, instead of guessing.""")


def fulltext(d):
    sl = d.slide()
    header(d, sl, "Full-text search: keywords, done properly",
           "PostgreSQL understands words, not just characters.", B)
    code_panel(sl, 0.7, 2.2, 6.6, 2.0, """search tsvector GENERATED ALWAYS AS (
    setweight(to_tsvector('english', title), 'A') ||
    setweight(to_tsvector('english', content), 'B')
) STORED

CREATE INDEX ON documents USING gin (search);""", size=11.5, label="column in documents + index")
    code_panel(sl, 0.7, 4.4, 6.6, 1.25, """SELECT title, ts_rank(search, q) AS rank
FROM documents, websearch_to_tsquery('english',
     'vacation days carry over') AS q
WHERE search @@ q ORDER BY rank DESC;""", size=11)
    result_table(sl, 7.6, 2.2, 5.03, ["title", "rank"], [("Vacation and Leave", "0.995")], widths=[3.5, 1.2],
                 size=11.5, num_cols=("rank",), label="Result")
    bullets(sl, 7.6, 3.55, 5.03, 2.6, [
        ("Stemming:", "“days”, “day” → day; “receipts” → receipt."),
        ("Stop words", "like “the”, “over” are ignored."),
        ("Weights:", "a match in the title counts more than in the text."),
        ("websearch_to_tsquery:", "Google-like syntax: \"quotes\", OR, -minus."),
    ], size=12.5, gap=6, dot=B)
    key_idea(sl, "Better than LIKE '%…%': indexed, ranked and language-aware.", y=6.3, color=B)
    notes(sl, """SUDENAZ: Now let's come back to search, because this is where SQL meets RAG. Most beginners search with like and percent signs. That is slow, because it cannot use a normal index, and it is naive, because it compares characters, not words.

SUDENAZ: PostgreSQL has real full-text search built in. We added a generated column called search, of type ts vector. PostgreSQL fills it automatically from the title and the content, and keeps it up to date. It splits the text into words, reduces every word to its stem, so days and day become the same word, and removes stop words like the. The title gets weight A, the content weight B, so a match in the title counts more. A GIN index makes the search fast.

SUDENAZ: The query below uses web search to ts query, which understands the syntax people know from search engines, like quotes and minus. Searching for vacation days carry over finds the Vacation and Leave document, ranked by ts rank.

SALIH: So keyword search is solved?

SUDENAZ: For keywords, yes. But look at the next slide.""")


def keyword_limit(d):
    sl = d.slide()
    header(d, sl, "Where keyword search stops", "Users ask with their words, not with the words of the document.", R)
    code_panel(sl, 0.7, 2.2, 6.4, 1.15, """SELECT title FROM documents
WHERE search @@ websearch_to_tsquery('english',
                 'how much time off do I get');""", size=11.5)
    result_table(sl, 0.7, 3.55, 6.4, ["title"], [("(0 rows)",)], widths=[6.2], size=12, label="Result")
    card(sl, 0.7, 4.95, 6.4, 1.15, fill="FFFDF7", shadow_=False)
    text(sl, 0.95, 5.02, 6.0, 1.0, [[("The document says ", {}), ("“26 days of paid vacation”", {"bold": True}),
                                      (". The question says ", {}), ("“time off”", {"bold": True}),
                                      (". Same meaning — no shared word.", {})]], 13.5, T["fg"], spacing=1.15)
    text(sl, 7.45, 2.2, 5.2, 0.35, "Paraphrased questions, keyword search", 14, T["fg"], True)
    rows = [("How much time off do I get?", "—"), ("Money back for a train ticket?", "—"),
            ("I clicked a suspicious link…", "—"), ("What happens on my first day?", "—"),
            ("Can I work from home?", "✓"), ("How do I make queries faster?", "✗"),
            ("What does <=> compute?", "—")]
    result_table(sl, 7.45, 2.6, 5.18, ["question", "found"], rows, widths=[4.1, 0.9], size=10.5, row_h=0.4)
    key_idea(sl, "Keyword search found the right document for 1 of 7 questions. We need search by meaning.", y=6.3,
             color=R, label="Result")
    notes(sl, """SUDENAZ: Here is the limit of keyword search. A user asks: how much time off do I get? The answer is clearly in our documents: full-time employees receive twenty-six days of paid vacation. But the result is zero rows.

SUDENAZ: The reason is simple. The document says vacation. The question says time off. The meaning is the same, but the two texts don't share a single important word, and keyword search only matches words.

SUDENAZ: On the right is a small experiment from our repository. We wrote seven questions the way real users ask them, with their own words. Keyword search found the right document for only one of them: can I work from home, because the word home really appears in the remote work policy. For one question it even found the wrong document, and for five it found nothing at all.

SALIH: And this is exactly what users do all the time. They don't know the words of the document.

SUDENAZ: Right. So SQL gives us a solid, consistent and fast store for our data. What we still need is a way to search by meaning.""")


def security(d):
    sl = d.slide()
    header(d, sl, "One more thing: never build SQL from strings",
           "Parameters keep data and code apart — SQL injection becomes impossible.", R)
    card(sl, 0.7, 2.2, 5.85, 3.85)
    text(sl, 0.95, 2.35, 5.4, 0.3, "DANGEROUS", 10.5, R, True)
    code_panel(sl, 0.95, 2.7, 5.35, 1.0, """sql = f"SELECT * FROM documents WHERE title = '{title}'"
db.execute(sql)""", size=10.5, lang="py")
    text(sl, 0.95, 3.85, 5.4, 0.35, "title =", 12, T["muted"])
    code_panel(sl, 0.95, 4.2, 5.35, 0.62, "x'; DROP TABLE documents; --", size=11.5)
    text(sl, 0.95, 4.95, 5.4, 1.0, "The input becomes part of the SQL text, so the database runs the attacker's "
                                   "statement.", 12.5, T["fg"], spacing=1.1)
    card(sl, 6.8, 2.2, 5.83, 3.85)
    text(sl, 7.05, 2.35, 5.4, 0.3, "SAFE — how every query in our app is written", 10.5, G, True)
    code_panel(sl, 7.05, 2.7, 5.33, 1.0, """db.execute("SELECT * FROM documents WHERE title = %s",
           (title,))""", size=10.5, lang="py")
    bullets(sl, 7.05, 3.95, 5.4, 2.0, [
        ("The SQL text is fixed;", "values travel separately."),
        ("The input is only ever data,", "never code."),
        ("Column names", "in our UPDATE come from the model, never from the user."),
    ], size=12.5, gap=6, dot=G)
    key_idea(sl, "Every value from a user is a parameter. No exceptions.", y=6.3, color=R, label="Rule")
    notes(sl, """SUDENAZ: Before we come back to search, one security rule that every developer must know. Never build SQL by pasting user input into a string.

SUDENAZ: On the left, the title from the request is inserted into the SQL text with a Python f-string. Now imagine somebody sends this title: x, quote, semicolon, drop table documents. The quote closes our string, and the rest becomes a second SQL statement, which the database happily executes. This attack is called SQL injection, and for decades it has been one of the most common security problems on the web.

SUDENAZ: On the right is the safe version, and every query in our application is written like this. The SQL text is fixed and contains only a placeholder. The value is passed separately, and the driver sends it to PostgreSQL as data. Whatever the user types, it can never become code.

SALIH: What about the dynamic update in PATCH, where the columns change?

SUDENAZ: Good question. There, the column names come from our own validated model, never from the user, and all the values are still parameters. The rule is simple: every value from a user is a parameter. No exceptions.""")


def chapter_recap(d):
    sl = recap(d, [
        ("Normalise and relate", "Store each fact once; connect tables with primary and foreign keys."),
        ("Let the database enforce rules", "NOT NULL, CHECK, UNIQUE, FOREIGN KEY, transactions, triggers."),
        ("Query precisely", "Joins, GROUP BY / HAVING, window functions, CTEs — and avoid fan-out."),
        ("Keyword search has a limit", "Indexed full-text search finds words, not meaning."),
    ], "Chapter 3 · Embeddings & vector search", color=B)
    notes(sl, """SUDENAZ: Let's recap chapter two. First, normalise your data and connect the tables with primary and foreign keys, so that every fact is stored exactly once.

SUDENAZ: Second, let the database enforce the rules: constraints, transactions and triggers protect the data from every program, not only from our API. Third, query precisely: joins, aggregation, window functions and CTEs, and watch out for the fan-out trap. And never build SQL from strings.

SUDENAZ: And fourth, full-text search is fast and language-aware, but it finds words, not meaning. That is the gap Salih closes in chapter three: embeddings and vector search.""")


def build(d):
    d.chapter = "Chapter 2 · Relational databases & SQL"
    divider(d)
    from_sheet(d)
    keys_relationships(d)
    constraints(d)
    crud(d)
    joins(d)
    aggregation(d)
    windows(d)
    fanout(d)
    transactions(d)
    indexes(d)
    security(d)
    fulltext(d)
    keyword_limit(d)
    chapter_recap(d)
