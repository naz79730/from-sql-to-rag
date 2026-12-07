"""Text -> speech with Kokoro, including pronunciation fixes.

* Turkish names get explicit IPA (Kokoro would say "Sood" and "Sally").
* Technical terms get a spoken form (pgvector -> "P G vector").
* 5-digit student IDs are read digit by digit.
Subtitles always show the original text; only the audio uses these forms.
"""
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SR = 24000

# Exact phonemes (Kokoro / misaki IPA). Final-syllable stress, as in Turkish.
NAME_IPA = {
    "Sudenaz": "sudɛnˈɑz",
    "Sude": "sudˈɛ",
    "Salih": "sɑːlˈih",
}

SPOKEN = [  # (regex, spoken form) applied before phonemizing
    (r"\bIT Elective IV\b", "I T Elective four"),
    (r"\bIT\b", "I T"),
    (r"\bpgvector\b", "P G vector"),
    (r"\bPostgreSQL\b", "Postgres Q L"),
    (r"\bSQL\b", "S Q L"),
    (r"\bLLMs\b", "L L Ms"),
    (r"\bLLM\b", "L L M"),
    (r"\bRAG\b", "rag"),
    (r"\bFastAPI\b", "Fast A P I"),
    (r"\bAPIs\b", "A P Is"),
    (r"\bAPI\b", "A P I"),
    (r"\bJSON\b", "jay-son"),
    (r"\bCRUD\b", "crud"),
    (r"\bOllama\b", "oh-lah-ma"),
    (r"\bpytest\b", "pie-test"),
    (r"\bHNSW\b", "H N S W"),
    (r"\bIVFFlat\b", "I V F flat"),
    (r"\bACID\b", "acid"),
    (r"\bGPU\b", "G P U"),
    (r"\bUI\b", "U I"),
    (r"\bCTEs\b", "C T Es"),
    (r"\bCTE\b", "C T E"),
    (r"\bids\b", "I Ds"),
    (r"\bid\b", "I D"),
    (r"\bGIN\b", "gin"),
    (r"\bHTTP\b", "H T T P"),
    (r"\bREST\b", "rest"),
    (r"\bPATCH\b", "patch"),
    (r"\bPUT\b", "put"),
    (r"\bGET\b", "get"),
    (r"\bPOST\b", "post"),
    (r"\bDELETE\b", "delete"),
    (r"\bk-NN\b", "K N N"),
    (r"\btop-k\b", "top K"),
    (r"\bvs\.?", "versus"),
    (r"\be\.g\.", "for example"),
    (r"\bi\.e\.", "that is"),
    (r"(?<![\d.])(\d{5})(?!\d)", lambda m: " ".join(m.group(1))),  # student IDs
]

_NAME_RE = re.compile(r"\b(" + "|".join(NAME_IPA) + r")('s)?\b")
_kokoro = None


def _engine():
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(str(ROOT / "models/kokoro-v1.0.onnx"), str(ROOT / "models/voices-v1.0.bin"))
    return _kokoro


def spoken_text(text):
    for pat, rep in SPOKEN:
        text = re.sub(pat, rep, text)
    return text


def phonemes(text, lang="en-us"):
    tok = _engine().tokenizer
    text = spoken_text(text)
    out, pos = [], 0
    for m in _NAME_RE.finditer(text):
        before = text[pos:m.start()]
        if before.strip():
            out.append(tok.phonemize(before, lang))
        ipa = NAME_IPA[m.group(1)]
        if m.group(2):
            ipa += "ɪz" if ipa[-1] in "zs" else "z"
        out.append(ipa)
        pos = m.end()
    rest = text[pos:]
    if rest.strip():
        out.append(tok.phonemize(rest, lang))
    ph = " ".join(p.strip() for p in out)
    return re.sub(r"\s+([.,!?;:])", r"\1", ph)


def synth(text, voice, speed=1.0, lang="en-us"):
    a, sr = _engine().create(phonemes(text, lang), voice=voice, speed=speed, lang=lang, is_phonemes=True)
    assert sr == SR
    return a.astype(np.float32)


if __name__ == "__main__":
    for t in ["Hello, I'm Sudenaz, student number 79730.", "And I'm Salih. Sudenaz's part covers SQL and pgvector."]:
        print(t, "->", phonemes(t))
