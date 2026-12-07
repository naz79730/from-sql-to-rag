"""pptx -> PDF (LibreOffice, headless) -> PNG per slide (PyMuPDF).
    python render_slides.py deck.pptx out_dir [width]"""
import os, subprocess, sys, shutil, tempfile
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parent.parent
# LibreOffice: set SOFFICE to its binary, otherwise "soffice" must be on the PATH
SOFFICE = os.getenv("SOFFICE", "soffice")
PROFILE = (Path(tempfile.gettempdir()) / "lo_profile_from_sql_to_rag").as_uri()

def render(pptx, out_dir, width=1920):
    pptx, out_dir = Path(pptx).resolve(), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([str(SOFFICE), f"-env:UserInstallation={PROFILE}", "--headless",
                        "--convert-to", "pdf", "--outdir", tmp, str(pptx)],
                       check=True, capture_output=True, timeout=600)
        pdf = Path(tmp) / (pptx.stem + ".pdf")
        doc = fitz.open(pdf)
        for old in out_dir.glob("slide_*.png"):
            old.unlink()
        for i, page in enumerate(doc, 1):
            zoom = width / page.rect.width
            page.get_pixmap(matrix=fitz.Matrix(zoom, zoom)).save(out_dir / f"slide_{i:03d}.png")
        shutil.copy(pdf, out_dir / (pptx.stem + ".pdf"))
        return len(doc)

if __name__ == "__main__":
    n = render(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1920)
    print(f"{n} slides rendered")
