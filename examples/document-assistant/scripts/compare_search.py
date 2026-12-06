"""Compare keyword, vector and hybrid search on paraphrased questions.

    python -m scripts.compare_search          # API must be running on :8000

Prints a Markdown table (used in the presentation and in doc/).
"""
import os

import httpx

API = os.getenv("API_URL", "http://localhost:8000").rstrip("/")

QUESTIONS = [
    ("How much time off do I get?", "Vacation and Leave"),
    ("Can I get my money back for a train ticket?", "Expense Reimbursement"),
    ("I clicked a suspicious link in an email. What now?", "Information Security Basics"),
    ("What happens on my first day?", "Onboarding Checklist"),
    ("Can I work from home?", "Remote Work Policy"),
    ("How do I make my queries faster?", "Indexes and EXPLAIN"),
    ("What does the arrow operator <=> compute?", "Vector Search with pgvector"),
    ("Who is responsible for paying the bill for my laptop repair?", None),  # not in the documents
]


def hits(q: str, mode: str) -> list[dict]:
    return httpx.get(f"{API}/api/search", params={"q": q, "mode": mode, "k": 3}, timeout=60).json()["hits"]


def cell(hit, expected) -> str:
    if hit is None:
        return "— *(no result)*"
    mark = "✅" if hit["title"] == expected else ("⚠️" if expected is None else "❌")
    return f"{mark} {hit['title']} ({hit['score']:.3g})"


print("| Question | Expected | Keyword (ts_rank) | Vector (cosine similarity) | Hybrid (RRF) |")
print("|---|---|---|---|---|")
score = {m: [0, 0] for m in ("keyword", "vector", "hybrid")}   # [top-1, top-3]
for q, expected in QUESTIONS:
    cells = []
    for mode in ("keyword", "vector", "hybrid"):
        found = hits(q, mode)
        hit = found[0] if found else None
        score[mode][0] += bool(hit and expected and hit["title"] == expected)
        score[mode][1] += bool(expected and any(h["title"] == expected for h in found))
        cells.append(cell(hit, expected))
    print(f"| {q} | {expected or '*not in the documents*'} | " + " | ".join(cells) + " |")
n = sum(1 for _, e in QUESTIONS if e)
print(f"\n| | Keyword | Vector | Hybrid |\n|---|---|---|---|")
print(f"| Correct document ranked 1st (hit@1) | {score['keyword'][0]}/{n} | {score['vector'][0]}/{n} | {score['hybrid'][0]}/{n} |")
print(f"| Correct document in the top 3 (hit@3) | {score['keyword'][1]}/{n} | {score['vector'][1]}/{n} | {score['hybrid'][1]}/{n} |")
