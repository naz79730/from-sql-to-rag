-- =====================================================================
-- Test data for the Document Assistant.
--
-- "Lumen Labs" is a FICTIONAL company invented for this tutorial; all
-- policies, names and e-mail addresses below are made up (.example is a
-- reserved domain). The second collection contains our own study notes.
--
-- Idempotent: ON CONFLICT DO NOTHING lets you run the file repeatedly.
-- =====================================================================

INSERT INTO collections (name, description) VALUES
    ('Lumen Labs Handbook',
     'Employee handbook of Lumen Labs, a fictional software company used as demo data.'),
    ('Database Notes',
     'Our study notes on relational databases, indexes and vector search.')
ON CONFLICT (name) DO NOTHING;

-- Helper: insert a document into a collection identified by its name.
INSERT INTO documents (collection_id, title, source, content)
SELECT c.id, d.title, d.source, btrim(d.content, E'\n')
FROM (SELECT v.*, row_number() OVER () AS pos FROM (VALUES
-- ---------------------------------------------------------------------
('Lumen Labs Handbook', 'Remote Work Policy', 'handbook/remote-work.md', $doc$
# Remote Work Policy

Lumen Labs is a hybrid company. Every employee may work remotely for up to three days per week. Tuesday is the team day: all members of a team are expected in the Warsaw office on Tuesdays so that planning meetings happen face to face.

Core hours are 10:00 to 15:00 Central European Time. Outside core hours you may organise your day freely, as long as your team knows when you are reachable. Update your status in the team chat when you start and finish work.

Working from another country is allowed for at most 20 working days per calendar year and must be approved by your manager and by HR at least two weeks in advance, because of tax and insurance rules.

Each employee receives a home-office equipment budget of 600 EUR every three years. It can be spent on a desk, a chair, a monitor or headphones. Laptops are provided by the IT team and are not paid from this budget.

When working outside the office you must connect through the company VPN, lock your screen whenever you leave the laptop, and never join customer calls from public places where others can hear confidential information.
$doc$),
-- ---------------------------------------------------------------------
('Lumen Labs Handbook', 'Vacation and Leave', 'handbook/vacation.md', $doc$
# Vacation and Leave

Full-time employees receive 26 days of paid vacation per calendar year. Part-time employees receive a proportional number of days.

Unused vacation days can be carried over to the next year, but at most 5 days, and carried-over days must be used before 31 March. Days that are not used by then expire.

Vacation requests are submitted in the HR portal called Harbor at least 10 working days before the first day off. Requests for more than 10 consecutive working days need approval from both your manager and the head of your department.

Sick leave: inform your manager before 10:00 on the first day of illness. A doctor's certificate is required when the illness lasts longer than 3 working days.

Parental leave, compassionate leave and other special leave follow the Polish Labour Code. Lumen Labs additionally grants 2 days of paid leave per year for volunteering at a registered charity.
$doc$),
-- ---------------------------------------------------------------------
('Lumen Labs Handbook', 'Expense Reimbursement', 'handbook/expenses.md', $doc$
# Expense Reimbursement

Business expenses are reimbursed when they are submitted in Harbor within 30 days of the purchase. Expenses submitted later are not reimbursed.

A receipt or invoice is required for every expense above 25 EUR. Invoices must be issued to Lumen Labs Sp. z o.o. with the company tax number.

Travel rules: trains are booked in second class for journeys shorter than four hours and may be first class for longer journeys. Flights are always economy class. Hotels are reimbursed up to 140 EUR per night in capital cities and up to 100 EUR per night elsewhere.

On business trips the meal allowance is 45 EUR per day. Alcohol is never reimbursed.

Every expense is approved by your manager. Approved expenses are paid together with the next monthly salary.
$doc$),
-- ---------------------------------------------------------------------
('Lumen Labs Handbook', 'Information Security Basics', 'handbook/security.md', $doc$
# Information Security Basics

Passwords must be at least 14 characters long and must be stored in the company password manager. Never reuse a company password on another website.

Multi-factor authentication (MFA) is mandatory for e-mail, source code hosting, the VPN and Harbor.

Report suspected phishing e-mails to security@lumenlabs.example within one hour. Do not click links or open attachments in a suspicious message, and do not forward it to colleagues.

All laptops use full-disk encryption. A lost or stolen device must be reported to the IT team within 24 hours so that it can be locked and wiped remotely.

Customer data must never be copied to personal cloud storage, personal e-mail or USB drives. Production databases may only be accessed through the bastion host, and every access is logged.
$doc$),
-- ---------------------------------------------------------------------
('Lumen Labs Handbook', 'Onboarding Checklist', 'handbook/onboarding.md', $doc$
# Onboarding Checklist

Day 1: collect your laptop from the IT desk on the second floor, activate your accounts and set up multi-factor authentication. Your manager introduces you to the team at the daily stand-up at 10:15.

Every new employee gets an onboarding buddy: an experienced colleague from another team who answers practical questions during the first three months.

Week 1: complete the security training (about 90 minutes) and the data-protection course in Harbor. Read the Remote Work Policy, the Vacation and Leave policy and the Expense Reimbursement rules.

Week 2: pair-program with a team member and ship a first small change to production.

After 30 days you have a feedback conversation with your manager. The probation period lasts three months and ends with a review meeting.
$doc$),
-- ---------------------------------------------------------------------
('Database Notes', 'Relational Model Basics', 'notes/relational-model.md', $doc$
# Relational Model Basics

A relational database stores data in tables. Each row is one record and each column has a data type. A primary key identifies every row uniquely; a foreign key is a column that references the primary key of another table and so expresses a relationship.

In a one-to-many relationship one row of the parent table is related to many rows of the child table, for example one collection contains many documents. The foreign key lives in the child table. A many-to-many relationship needs a junction table with two foreign keys.

Constraints protect data quality inside the database: NOT NULL, UNIQUE, CHECK and FOREIGN KEY constraints reject invalid data no matter which application writes it.

Transactions group several statements into one unit of work. ACID means atomicity (all or nothing), consistency (constraints always hold), isolation (concurrent transactions do not see each other's partial work) and durability (committed data survives a crash).

Normalisation removes duplicated data by splitting it into related tables, so every fact is stored exactly once.
$doc$),
-- ---------------------------------------------------------------------
('Database Notes', 'Indexes and EXPLAIN', 'notes/indexes.md', $doc$
# Indexes and EXPLAIN

Without an index PostgreSQL answers a query by reading the whole table, which is called a sequential scan. An index is an extra data structure that lets the database find matching rows quickly, like the index at the back of a book.

The default index type is a B-tree. It supports equality and range conditions such as =, <, > and BETWEEN, and it can also return rows already sorted. A GIN index is used for full-text search and for arrays and JSON documents.

Indexes are not free: they use disk space and make INSERT, UPDATE and DELETE slower, because every index must be updated too. Index the columns you filter, join and sort on, and foreign key columns in particular.

EXPLAIN shows the plan the query planner has chosen. EXPLAIN ANALYZE actually runs the query and shows the real time and number of rows for every step, which is the best way to see whether an index is used.
$doc$),
-- ---------------------------------------------------------------------
('Database Notes', 'Vector Search with pgvector', 'notes/pgvector.md', $doc$
# Vector Search with pgvector

pgvector is an open-source extension that adds a vector data type to PostgreSQL. A column declared as vector(768) stores an embedding with 768 numbers.

An embedding model turns a piece of text into a vector so that texts with similar meaning get vectors that are close to each other. Searching by meaning therefore becomes a nearest-neighbour search.

pgvector provides three distance operators: <-> for Euclidean distance, <#> for negative inner product and <=> for cosine distance. Cosine distance is the usual choice for text embeddings. A query such as ORDER BY embedding <=> query_vector LIMIT 5 returns the five most similar passages.

For large tables an approximate index makes the search fast. An HNSW index builds a navigable graph of vectors and gives a very good balance of speed and recall; an IVFFlat index splits vectors into lists and is faster to build but needs data before it is created.

Because vectors live next to ordinary columns, one SQL query can combine semantic search with normal filters, joins and permissions.
$doc$)
) AS v (collection_name, title, source, content)) AS d
JOIN collections c ON c.name = d.collection_name
ORDER BY d.pos   -- keep the order above, so ids are predictable
ON CONFLICT (collection_id, title) DO NOTHING;
