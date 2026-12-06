"""Reproducible live-demo scenario (chapter 6 of the presentation).

    pip install playwright          # uses your installed Google Chrome
    python tools/capture_demo.py [https://from-sql-to-rag.onrender.com]

Runs the demo story against a running instance and saves one screenshot per step
to doc/demo/. The script cleans up after itself: the document it adds is deleted
at the end, so the demo data returns to the seed state.

Story: ask → open a citation → paraphrase → refusal → add the missing document
→ ask again → validation → search lab → history → API docs → delete.
"""
import sys
from pathlib import Path

import httpx                      # already a dependency of the app
from playwright.sync_api import sync_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else "https://from-sql-to-rag.onrender.com").rstrip("/")
OUT = Path(__file__).resolve().parents[1] / "doc" / "demo"
OUT.mkdir(parents=True, exist_ok=True)

NEW_TITLE = "Office Parking"
NEW_CONTENT = (
    "Lumen Labs rents 12 parking spaces in the garage below the Warsaw office. "
    "Spaces are booked in Harbor at least one working day in advance.\n\n"
    "Two of the spaces have chargers for electric cars. An electric car may use a charging space "
    "for at most four hours per day, so that other colleagues can charge as well.\n\n"
    "Bicycles can be parked for free in the locked bicycle room next to the entrance."
)


def ask(page, question: str) -> None:
    page.fill("#question", question)
    page.press("#question", "Enter")
    page.wait_for_selector(".msg.pending", state="detached", timeout=180_000)
    page.wait_for_timeout(800)


def shot(page, name: str) -> None:
    page.wait_for_timeout(450)
    page.screenshot(path=OUT / name)
    print("saved", name)


def remove_demo_document() -> None:
    """Safety net: delete the demo document through the API if a step failed before step 14."""
    items = httpx.get(f"{BASE}/api/documents", params={"limit": 100}, timeout=180).json()["items"]
    for d in items:
        if d["title"] == NEW_TITLE:
            httpx.delete(f"{BASE}/api/documents/{d['id']}", timeout=60).raise_for_status()
            print("demo document removed through the API")


remove_demo_document()  # start from the seed state
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1600, "height": 960}, device_scale_factor=2)

        # 01 · the public application, backend connected
        page.goto(f"{BASE}/#ask", timeout=180_000)
        page.wait_for_selector(".status.ok", timeout=180_000)
        shot(page, "01-start.png")

        # 02 · a grounded answer with citations
        ask(page, "How much time off do I get per year, and can I keep unused days?")
        shot(page, "02-answer.png")

        # 03 · click citation [1] → the source card is highlighted
        page.locator(".msg .cite").last.click()
        page.wait_for_timeout(700)
        shot(page, "03-citation.png")

        # 04 · different words than the document
        ask(page, "I clicked a strange link in an e-mail. Who do I tell, and how quickly?")
        shot(page, "04-paraphrase.png")

        # 05 · the documents do not know → honest refusal
        ask(page, "How many parking spaces does the office have?")
        shot(page, "05-refusal.png")

        # 06 · documents view
        page.click("[data-view=documents]")
        page.wait_for_selector("#doc-table tbody tr")
        shot(page, "06-documents.png")

        # 07 · validation: save an empty form
        page.click("#new-doc")
        page.click("#doc-save")
        page.wait_for_selector(".field-error:not(:empty)")
        shot(page, "07-validation.png")

        # 08 · fill in the missing document
        page.select_option("#doc-form select[name=collection_id]", label="Lumen Labs Handbook")
        page.fill("#doc-form input[name=title]", NEW_TITLE)
        page.fill("#doc-form input[name=source]", "handbook/parking.md")
        page.fill("#doc-form textarea[name=content]", NEW_CONTENT)
        page.wait_for_timeout(300)
        shot(page, "08-new-document.png")

        # 09 · saved and indexed
        page.click("#doc-save")
        page.wait_for_selector(f"#doc-table tbody tr:has-text('{NEW_TITLE}') .badge.green-soft", timeout=120_000)
        shot(page, "09-indexed.png")

        # 10 · the same question again → now answered from the new document
        page.click("[data-view=ask]")
        ask(page, "How many parking spaces does the office have?")
        shot(page, "10-answer-new-document.png")

        # 11 · search lab: everyday words, three retrieval modes
        page.click("[data-view=lab]")
        page.fill("#lab-q", "Where can I leave my car at work?")
        page.click("#lab-form button")
        page.wait_for_selector(".lab-col[data-mode=hybrid] .hit", timeout=120_000)
        page.wait_for_timeout(800)
        shot(page, "11-search-lab.png")

        # 12 · history: every question, refused or answered, with its model and latency
        page.click("[data-view=history]")
        page.wait_for_selector("#history-table tbody tr")
        shot(page, "12-history.png")

        # 13 · the same API, called from its documentation at /docs (Try it out → Execute)
        page.goto(f"{BASE}/docs")
        page.wait_for_selector(".opblock")
        op = page.locator(".opblock:has(.opblock-summary-path[data-path='/api/ask'])")
        op.locator(".opblock-summary").click()
        op.locator(".try-out__btn").click()
        op.locator("textarea.body-param__text").fill(
            '{\n  "question": "What is the daily meal allowance on a business trip?",\n  "k": 4,\n  "mode": "hybrid"\n}')
        op.locator(".execute").click()
        op.locator(".live-responses-table .response-col_status").first.wait_for(timeout=120_000)
        op.locator(".live-responses-table").evaluate("e => e.scrollIntoView({block: 'start'})")
        page.mouse.wheel(0, -150)
        page.wait_for_timeout(800)
        shot(page, "13-api-docs.png")

        # 14 · clean up: delete the demo document (confirmation dialog)
        page.goto(f"{BASE}/#documents")
        page.wait_for_selector(f"#doc-table tbody tr:has-text('{NEW_TITLE}')")
        page.locator(f"#doc-table tbody tr:has-text('{NEW_TITLE}') [data-act=delete]").click()
        page.wait_for_selector("#confirm-dialog[open]")
        shot(page, "14-delete.png")
        page.click("#confirm-dialog button[value=ok]")
        page.wait_for_selector(f"#doc-table tbody tr:has-text('{NEW_TITLE}')", state="detached")
        print("demo document deleted")

        browser.close()
finally:
    remove_demo_document()
