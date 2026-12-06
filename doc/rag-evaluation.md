# RAG evaluation — answers, citations and refusals

Recorded on 6 December 2026 on an Apple M1 laptop with 8 GB RAM, fully local and free:
PostgreSQL 16.2 + pgvector 0.6.2, embeddings `nomic-embed-text`, answers `llama3.2:3b` (Ollama, temperature 0.1).
The questions are in [`examples/document-assistant/eval/questions.json`](../examples/document-assistant/eval/questions.json):
15 questions whose answer is in the test documents (phrased with different words) and 5 questions whose answer
is **not** in the documents. The first 16 questions were written by Sudenaz; questions 17–20 were added by Salih.
The local and hosted-model runs below used the first 16 questions; the live-demo run uses all 20.

Reproduce:

```bash
cd examples/document-assistant
python -m scripts.init_db --reset --seed
uvicorn app.main:app --port 8000                  # second terminal
curl -X POST http://localhost:8000/api/index
python -m scripts.evaluate_rag
```

Model: `ollama/llama3.2:3b` · retrieval: hybrid, k = 4

| Metric | Result |
|---|---|
| Answerable questions answered with the correct fact | **12/12** |
| … and citing the correct document | **12/12** |
| Unanswerable questions correctly refused | **4/4** |
| Latency per question (median / max) | 1.4 s / 3.0 s |

| # | Question | Expected source | Answer | Cited | Verdict | Time |
|---|---|---|---|---|---|---|
| 1 | How much time off do I get per year? | Vacation and Leave | According to passage [1], full-time employees receive 26 days of paid vacation per calendar year. | Vacation and Leave | ✅ fact · ✅ citation | 1.3 s |
| 2 | Until when must I use vacation days carried over from last year? | Vacation and Leave | You must use vacation days carried over from the last year before 31 March. [1] | Vacation and Leave | ✅ fact · ✅ citation | 1.1 s |
| 3 | When do I need a doctor's note if I am sick? | Vacation and Leave | You need a doctor's certificate if your illness lasts longer than 3 working days [1]. | Vacation and Leave | ✅ fact · ✅ citation | 1.1 s |
| 4 | How many days per week can I work from home? | Remote Work Policy | According to the documents, every employee may work remotely for up to three days per week [2]. | Remote Work Policy | ✅ fact · ✅ citation | 1.3 s |
| 5 | What is the budget for home office equipment? | Remote Work Policy | The home-office equipment budget is 600 EUR, which can be spent every three years. [1] | Remote Work Policy | ✅ fact · ✅ citation | 1.0 s |
| 6 | Can I get my money back for a train ticket, and which class can I book? | Expense Reimbursement | You can get your money back for a train ticket if it is submitted in Harbor within 30 days of the purchase. Trains are booked in second class for journeys shorter than four hours and may be first class for longer journeys. [1] | Expense Reimbursement | ✅ fact · ✅ citation | 2.1 s |
| 7 | What is the daily meal allowance on a business trip? | Expense Reimbursement | The daily meal allowance on a business trip is 45 EUR per day. [1] | Expense Reimbursement | ✅ fact · ✅ citation | 1.0 s |
| 8 | I clicked a suspicious link in an email. Whom should I tell, and how fast? | Information Security Basics | You should report the incident to security@lumenlabs.example within one hour [1]. Do not click on the link again or open any attachments in the suspicious message, and do not forward it to colleagues. This will help prevent potential phishing attacks from spreading within the company. | Information Security Basics | ✅ fact · ✅ citation | 3.0 s |
| 9 | How long must my password be? | Information Security Basics | Your password must be at least 14 characters long and must be stored in the company password manager. [1] Never reuse a company password on another website. | Information Security Basics | ✅ fact · ✅ citation | 2.2 s |
| 10 | How long is the probation period? | Onboarding Checklist | The probation period lasts three months and ends with a review meeting. [1] | Onboarding Checklist | ✅ fact · ✅ citation | 0.8 s |
| 11 | Which distance operator should I use for text embeddings in pgvector? | Vector Search with pgvector | For text embeddings in pgvector, the usual choice is cosine distance, which is represented by the operator <=> [1]. This is because cosine distance is a measure of similarity between two vectors that is well-suited for text embeddings. | Vector Search with pgvector | ✅ fact · ✅ citation | 2.2 s |
| 12 | Why should foreign key columns be indexed? | Indexes and EXPLAIN | Foreign key columns should be indexed because they are used in join operations, which can significantly impact query performance. Indexing foreign key columns can help speed up joins and improve overall query efficiency. [2][3] | Indexes and EXPLAIN, Relational Model Basics | ✅ fact · ✅ citation | 1.9 s |
| 13 | What is the salary of a junior developer at Lumen Labs? | *(not in documents)* | I don't know based on the documents. | — | ✅ refused | 1.5 s |
| 14 | Can I bring my dog to the office? | *(not in documents)* | I don't know based on the documents. | — | ✅ refused | 1.9 s |
| 15 | How many parking places does the office have? | *(not in documents)* | I don't know based on the documents. | — | ✅ refused | 1.6 s |
| 16 | Who is the CEO of Lumen Labs? | *(not in documents)* | I don't know based on the documents. | — | ✅ refused | 0.7 s |

**How the checks work:** an answer counts as correct when it is not a refusal and contains the expected fact
(for example `26` or `31 March`); the citation counts as correct when the expected document is among the passages
the answer cites with `[n]`. Unanswerable questions must produce exactly *"I don't know based on the documents."*
The first question includes loading the model into memory, which explains the maximum latency.

## Observations

* **Grounding works.** Every answerable question was answered with the right fact and the right source, even
  though the questions use different words than the documents (thanks to vector search, see
  [search-comparison.md](search-comparison.md)).
* **Refusal works.** All four out-of-scope questions were refused. Without rule 3 of the system prompt, a small
  model readily invents an answer (for example a plausible salary).
* **Remaining weakness: extra commentary.** In a few answers the model adds a general sentence that is not in the
  passages (e.g. why clicking a phishing link is risky). The fact and the citation are correct, but such sentences
  are not grounded. Mitigations: a stricter prompt, a larger model, or a second "faithfulness" check that flags
  sentences without a citation.
* **Small evaluation set.** 20 questions on 8 documents show that the pipeline works; they do not prove quality on
  large, messy document collections. The same script can be run on a bigger question set.

## Same evaluation with the hosted models (public demo configuration)

Recorded on 6 December 2026 with `EMBEDDINGS_PROVIDER=gemini` (`gemini-embedding-001`, 768 dimensions) and
`LLM_PROVIDER=gemini` on a fresh database, i.e. exactly the configuration used for the public deployment.

| Metric | Result |
|---|---|
| Answerable questions answered with the correct fact | **12/12** |
| … and citing the correct document | **12/12** |
| Unanswerable questions correctly refused | **4/4** |
| Latency per question (median / max) | 1.6 s / 4.0 s |

Both configurations give the same quality on this test set: the pipeline (chunking, SQL retrieval, prompt,
citation check) is what makes the answers grounded; the model can be exchanged.

Note: `gemini-2.5-flash` and `gemini-2.5-flash-lite` are no longer available to new API keys (HTTP 404), so the
default is `gemini-3.5-flash-lite`; it can be changed with `GEMINI_CHAT_MODEL`.

## Live public demo

Recorded on 6 December 2026 against **<https://from-sql-to-rag.onrender.com>** (Render free web service, Supabase
PostgreSQL 17.12 + pgvector 0.8.2, `gemini/gemini-3.5-flash-lite`, hybrid retrieval, k = 4) with all 20 questions,
including the four added by Salih, and a 5-second pause between questions to respect the free API quota
(`EVAL_DELAY=5 API_URL=https://from-sql-to-rag.onrender.com python -m scripts.evaluate_rag`).

| Metric | Result |
|---|---|
| Answerable questions answered with the correct fact | **15/15** |
| … and citing the correct document | **15/15** |
| Unanswerable questions correctly refused | **5/5** |
| Latency per question (median / max) | 0.7 s / 8.5 s |

| # | Question | Expected source | Answer | Cited | Verdict | Time |
|---|---|---|---|---|---|---|
| 1 | How much time off do I get per year? | Vacation and Leave | Full-time employees receive 26 days of paid vacation per calendar year, while part-time employees receive a proportional number of days [1]. Lumen Labs additionally grants 2 days of paid leave per year for volunteering at a registered charity [2]. | Vacation and Leave | ✅ fact · ✅ citation | 1.7 s |
| 2 | Until when must I use vacation days carried over from last year? | Vacation and Leave | Unused vacation days carried over to the next year must be used before 31 March [1]. Days that are not used by that date will expire [1]. | Vacation and Leave | ✅ fact · ✅ citation | 0.7 s |
| 3 | When do I need a doctor's note if I am sick? | Vacation and Leave | A doctor's certificate is required when the illness lasts longer than 3 working days [1][2]. | Vacation and Leave | ✅ fact · ✅ citation | 0.7 s |
| 4 | How many days per week can I work from home? | Remote Work Policy | Every employee at Lumen Labs may work remotely for up to three days per week [1]. | Remote Work Policy | ✅ fact · ✅ citation | 0.7 s |
| 5 | What is the budget for home office equipment? | Remote Work Policy | Each employee receives a home-office equipment budget of 600 EUR every three years [1]. It can be spent on items such as a desk, a chair, a monitor, or headphones [1]. | Remote Work Policy | ✅ fact · ✅ citation | 0.7 s |
| 6 | Can I get my money back for a train ticket, and which class can I book? | Expense Reimbursement | Business expenses are reimbursed when submitted in Harbor within 30 days of the purchase [1]. For train tickets, you can book second class for journeys shorter than four hours and first class for longer journeys [1]. | Expense Reimbursement | ✅ fact · ✅ citation | 8.5 s |
| 7 | What is the daily meal allowance on a business trip? | Expense Reimbursement | On business trips, the meal allowance is 45 EUR per day [1]. Alcohol is never reimbursed [1][2]. | Expense Reimbursement | ✅ fact · ✅ citation | 0.8 s |
| 8 | I clicked a suspicious link in an email. Whom should I tell, and how fast? | Information Security Basics | You should report suspected phishing e-mails to security@lumenlabs.example [1]. This must be done within one hour [1]. | Information Security Basics | ✅ fact · ✅ citation | 0.7 s |
| 9 | How long must my password be? | Information Security Basics | Passwords must be at least 14 characters long [1]. They must also be stored in the company password manager [1]. | Information Security Basics | ✅ fact · ✅ citation | 0.8 s |
| 10 | How long is the probation period? | Onboarding Checklist | The probation period lasts three months and ends with a review meeting [1]. | Onboarding Checklist | ✅ fact · ✅ citation | 0.7 s |
| 11 | Which distance operator should I use for text embeddings in pgvector? | Vector Search with pgvector | Cosine distance is the usual choice for text embeddings in pgvector [1]. It is represented by the <=> operator [1]. | Vector Search with pgvector | ✅ fact · ✅ citation | 0.7 s |
| 12 | Why should foreign key columns be indexed? | Indexes and EXPLAIN | Foreign key columns should be indexed because indexes help the database find matching rows quickly [1][2]. Additionally, you should index the columns you filter, join, and sort on, with foreign key columns mentioned in particular [1][2]. | Indexes and EXPLAIN | ✅ fact · ✅ citation | 1.0 s |
| 13 | What is the salary of a junior developer at Lumen Labs? | *(not in documents)* | I don't know based on the documents. | — | ✅ refused | 0.6 s |
| 14 | Can I bring my dog to the office? | *(not in documents)* | I don't know based on the documents. | — | ✅ refused | 0.8 s |
| 15 | How many parking places does the office have? | *(not in documents)* | I don't know based on the documents. | — | ✅ refused | 0.7 s |
| 16 | Who is the CEO of Lumen Labs? | *(not in documents)* | I don't know based on the documents. | — | ✅ refused | 0.6 s |
| 17 | How long do I have to report a lost laptop? | Information Security Basics | A lost or stolen device must be reported to the IT team within 24 hours [1][2]. This allows the device to be locked and wiped remotely [1][2]. | Information Security Basics | ✅ fact · ✅ citation | 0.9 s |
| 18 | What is the hotel limit per night in a capital city? | Expense Reimbursement | Hotels are reimbursed up to 140 EUR per night in capital cities [1]. | Expense Reimbursement | ✅ fact · ✅ citation | 0.6 s |
| 19 | Which day of the week is the team day in the office? | Remote Work Policy | Tuesday is the team day when all members are expected in the Warsaw office [1]. | Remote Work Policy | ✅ fact · ✅ citation | 0.6 s |
| 20 | Does the company offer free lunch? | *(not in documents)* | I don't know based on the documents. | — | ✅ refused | 0.7 s |

19 of the 20 answers took under 2 seconds. The 8.5 s outlier (question 6) is most likely a busy free-tier model that
the application retried or replaced with the next model in `GEMINI_CHAT_MODELS`; the answer was still correct.

During a first, unpaced run the Gemini free tier answered `429 Too Many Requests`. The application now falls back to
the next model in `GEMINI_CHAT_MODELS` (each model has its own free quota) and returns a clear message if all are
busy, instead of failing.
