# How the slides and the video were produced

These scripts generated `presentation.pptx` and the recording. The speaker notes in the PowerPoint file are the
narration script, so the slides, the notes and the video always match.

```text
tools/presentation/
├── deck/                  # python-pptx: one file per chapter (ch00.py … ch08.py)
│   ├── build_deck.py      # → presentation.pptx in the repository root
│   ├── layouts.py         # "Paper" design system: colours, headers, code panels, tables
│   ├── pptkit.py          # low-level shapes, text, SQL highlighting
│   └── render_slides.py   # pptx → PDF → one PNG per slide (LibreOffice + PyMuPDF)
└── video/
    ├── speech.py          # Kokoro TTS (local, open source), pronunciation rules
    └── render.py          # slide PNGs + narration + presenter panel + subtitles → MP4, .srt, chapter list
```

## Rebuild

```bash
pip install python-pptx pymupdf pillow numpy imageio-ffmpeg kokoro-onnx
cd tools/presentation/deck
python build_deck.py                                   # writes ../../../presentation.pptx
SOFFICE=/path/to/soffice python render_slides.py ../../../presentation.pptx build/png
cd ../video
python render.py ../../../presentation.pptx full.mp4 ../deck/build/png      # optional slide range: 1-16
```

* **Voices:** Kokoro-82M (Apache-2.0), voices `af_heart` (Sudenaz) and `am_michael` (Salih). Download
  `kokoro-v1.0.onnx` and `voices-v1.0.bin` into `tools/presentation/models/`.
* **Presenter portraits are not included.** They are illustrations made from the authors' own photos and are kept
  out of the repository as personal data. `render.py` expects `video/portraits/<sude|salih>_<mouth>_<blink>.png`.
* The demo screenshots used in chapter 6 come from [`tools/capture_demo.py`](../capture_demo.py).
