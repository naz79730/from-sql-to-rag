"""Capture the screenshots in doc/screenshots/ from the running application.

    pip install playwright          # uses your installed Google Chrome, no extra browser download
    python tools/capture_screenshots.py [http://localhost:8000]

The API must be running with indexed documents. The script asks real questions,
so every screenshot shows actual output of the application.
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
OUT = Path(__file__).resolve().parents[1] / "doc" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)


def ask(page, question: str) -> None:
    page.fill("#question", question)
    page.press("#question", "Enter")
    page.wait_for_selector(".msg.pending", state="detached", timeout=180_000)
    page.wait_for_timeout(600)


def shot(page, name: str) -> None:
    page.wait_for_timeout(350)  # let animations finish
    page.screenshot(path=OUT / name)
    print("saved", OUT / name)


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 1600, "height": 960}, device_scale_factor=2)

    # 1 · Ask — empty state
    page.goto(f"{BASE}/#ask")
    page.wait_for_selector(".status.ok")
    shot(page, "01-ask-start.png")

    # 2 · Ask — grounded answer with a citation, sources panel
    ask(page, "How much time off do I get per year, and can I keep unused days?")
    shot(page, "02-ask-answer-with-citations.png")

    # 3 · Ask — refusal for a question the documents cannot answer
    ask(page, "What is the salary of a junior developer at Lumen Labs?")
    shot(page, "03-ask-refusal.png")

    # 4 · Documents — table with index status
    page.click("[data-view=documents]")
    page.wait_for_selector("#doc-table tbody tr")
    shot(page, "04-documents.png")

    # 5 · Documents — validation messages from the API (empty form)
    page.click("#new-doc")
    page.click("#doc-save")
    page.wait_for_selector(".field-error:not(:empty)")
    shot(page, "05-validation-errors.png")
    page.keyboard.press("Escape")

    # 6 · Search lab — keyword vs vector vs hybrid
    page.click("[data-view=lab]")
    page.fill("#lab-q", "how much time off do I get")
    page.click("#lab-form button")
    page.wait_for_selector(".lab-col[data-mode=hybrid] .hit")
    shot(page, "06-search-lab.png")

    # 7 · History
    page.click("[data-view=history]")
    page.wait_for_selector("#history-table tbody tr")
    shot(page, "07-history.png")

    # 8 · API documentation (Swagger UI in the Paper theme)
    page.goto(f"{BASE}/docs")
    page.wait_for_selector(".opblock")
    shot(page, "08-api-docs.png")

    browser.close()
