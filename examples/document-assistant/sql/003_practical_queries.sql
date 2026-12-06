-- =====================================================================
-- Practical SQL on the Document Assistant database (chapter 2).
-- Run after 001_schema.sql and 002_seed.sql:
--     python scripts/run_sql.py sql/003_practical_queries.sql
-- Every query is independent; read the comment, then the result.
-- =====================================================================

-- Q1. Basic SELECT with filter and sort ------------------------------
SELECT id, title, length(content) AS chars
FROM documents
WHERE collection_id = 1
ORDER BY title;

-- Q2. INNER JOIN: every document with the name of its collection -----
SELECT c.name AS collection, d.title, d.updated_at::date AS updated
FROM documents d
JOIN collections c ON c.id = d.collection_id
ORDER BY c.name, d.title;

-- Q3. LEFT JOIN + GROUP BY: collections with document counts ----------
--     LEFT JOIN keeps collections that have no documents (count = 0).
SELECT c.name, count(d.id) AS documents, coalesce(sum(length(d.content)), 0) AS total_chars
FROM collections c
LEFT JOIN documents d ON d.collection_id = c.id
GROUP BY c.id, c.name
ORDER BY documents DESC;

-- Q4. HAVING filters groups (WHERE filters rows) ----------------------
SELECT c.name, round(avg(length(d.content))) AS avg_chars
FROM collections c
JOIN documents d ON d.collection_id = c.id
GROUP BY c.name
HAVING avg(length(d.content)) > 900;

-- Q5. Window function: total count next to each row (used for paging) -
SELECT id, title, count(*) OVER () AS total
FROM documents
ORDER BY id
LIMIT 3 OFFSET 0;

-- Q6. Keyword search with PostgreSQL full-text search -----------------
--     websearch_to_tsquery understands "quotes", OR and -minus.
SELECT title, round(ts_rank(search, q)::numeric, 3) AS rank
FROM documents, websearch_to_tsquery('english', 'vacation days carry over') AS q
WHERE search @@ q
ORDER BY rank DESC;

-- Q7. The limit of keyword search: same meaning, different words -----
--     "time off" never appears in the text, so nothing is found.
--     This is exactly the gap that vector (semantic) search closes.
SELECT title
FROM documents
WHERE search @@ websearch_to_tsquery('english', 'how much time off do I get');

-- Q8. CTE (WITH): the longest document in every collection ------------
WITH ranked AS (
    SELECT c.name AS collection, d.title, length(d.content) AS chars,
           row_number() OVER (PARTITION BY c.id ORDER BY length(d.content) DESC) AS rn
    FROM documents d JOIN collections c ON c.id = d.collection_id
)
SELECT collection, title, chars FROM ranked WHERE rn = 1;

-- Q9. A transaction: changes are all-or-nothing -----------------------
BEGIN;
UPDATE documents SET source = 'handbook/remote-work-v2.md'
WHERE title = 'Remote Work Policy'
RETURNING id, title, source, updated_at > created_at AS touched_by_trigger;
ROLLBACK;  -- undo: nothing above is saved

-- Q10. Constraints protect the data: this INSERT is rejected ----------
--      (collection 999 does not exist → foreign key violation)
--      Uncomment to try:
-- INSERT INTO documents (collection_id, title, content) VALUES (999, 'x', 'y');

-- Q11. Query plan: is the index used? ----------------------------------
--      With only 8 rows, reading the whole table is cheapest, so the
--      planner chooses a sequential scan even though an index exists.
EXPLAIN
SELECT title FROM documents
WHERE search @@ websearch_to_tsquery('english', 'phishing');

--      For a demo we forbid sequential scans: now the GIN index is used.
--      On a table with thousands of rows the planner does this by itself.
SET enable_seqscan = off;
EXPLAIN
SELECT title FROM documents
WHERE search @@ websearch_to_tsquery('english', 'phishing');
RESET enable_seqscan;
