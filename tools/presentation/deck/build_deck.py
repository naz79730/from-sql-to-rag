"""Build the full presentation -> from-sql-to-rag/presentation.pptx

    python build_deck.py            # all chapters written so far
"""
import sys
from pathlib import Path

from layouts import Deck
import ch00
import ch01
import ch02
import ch03
import ch04
import ch05
import ch06
import ch07
import ch08

CHAPTERS = [ch00, ch01, ch02, ch03, ch04, ch05, ch06, ch07, ch08]
OUT = Path(__file__).resolve().parents[3] / "presentation.pptx"   # repository root

if __name__ == "__main__":
    d = Deck()
    for ch in CHAPTERS:
        ch.build(d)
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    d.save(out)
    print(f"{d.page} slides -> {out}")
