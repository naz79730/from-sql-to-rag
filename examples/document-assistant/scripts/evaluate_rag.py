"""Evaluate the whole RAG pipeline on eval/questions.json.

    python -m scripts.evaluate_rag            # API must be running on :8000

For every question it checks:
  * answerable questions: not refused, contains an expected fact, cites the right document
  * unanswerable questions: refused ("I don't know based on the documents.")
Prints a Markdown report (used in doc/rag-evaluation.md).
"""
import json
import os
import statistics
import time
from pathlib import Path

import httpx

API = os.getenv("API_URL", "http://localhost:8000").rstrip("/")

CASES = json.loads((Path(__file__).parents[1] / "eval" / "questions.json").read_text())


def main() -> None:
    rows, lat, models = [], [], set()
    ok_answer = ok_cite = ok_refuse = 0
    answerable = [c for c in CASES if c["expect"]]
    unanswerable = [c for c in CASES if not c["expect"]]
    delay = float(os.getenv("EVAL_DELAY", "0"))  # pause between questions (free API quotas)
    for case in CASES:
        time.sleep(delay)
        for _ in range(3):
            resp = httpx.post(f"{API}/api/ask", json={"question": case["question"]}, timeout=300)
            if resp.status_code == 429:  # public demo rate limit: wait and retry
                time.sleep(int(resp.headers.get("retry-after", "60")) + 1)
                continue
            break
        r = resp.json()
        if "error" in r:
            raise SystemExit(f"{case['question']!r}: HTTP {resp.status_code} {r['error']['message']}")
        lat.append(r["latency_ms"])
        models.add(r["llm_model"])
        cited = list(dict.fromkeys(s["title"] for s in r["sources"] if s["cited"]))
        if case["expect"]:
            fact = not r["refused"] and any(f.lower() in r["answer"].lower() for f in case["facts"])
            cite = case["expect"] in cited
            ok_answer += fact
            ok_cite += cite
            verdict = ("✅" if fact else "❌") + " fact · " + ("✅" if cite else "❌") + " citation"
        else:
            ok_refuse += r["refused"]
            verdict = "✅ refused" if r["refused"] else "❌ answered (hallucination risk)"
        rows.append((case["question"], case["expect"] or "*(not in documents)*", r["answer"], ", ".join(cited) or "—",
                     verdict, r["latency_ms"]))
    model = ", ".join(sorted(models))

    print(f"Model: `{model}` · retrieval: hybrid, k = 4\n")
    print("| Metric | Result |\n|---|---|")
    print(f"| Answerable questions answered with the correct fact | **{ok_answer}/{len(answerable)}** |")
    print(f"| … and citing the correct document | **{ok_cite}/{len(answerable)}** |")
    print(f"| Unanswerable questions correctly refused | **{ok_refuse}/{len(unanswerable)}** |")
    print(f"| Latency per question (median / max) | {statistics.median(lat)/1000:.1f} s / {max(lat)/1000:.1f} s |")
    print("\n| # | Question | Expected source | Answer | Cited | Verdict | Time |\n|---|---|---|---|---|---|---|")
    for i, (q, e, a, c, v, ms) in enumerate(rows, 1):
        a = a.replace("|", "\\|").replace("\n", " ")
        print(f"| {i} | {q} | {e} | {a} | {c} | {v} | {ms/1000:.1f} s |")


if __name__ == "__main__":
    main()
