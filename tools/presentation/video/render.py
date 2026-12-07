"""Lecture-style video: slide + two talking portraits + subtitles + progress.

    python render.py script.json output.mp4

Layout (1920x1080):
  slide 1536x864 top-left | presenter sidebar on the right | subtitle bar at the bottom
Narration: Kokoro TTS, one clip per sentence (exact subtitle timing, cached).
"""
import hashlib
import json
import math
import random
import re
import subprocess
import sys
import wave
from functools import lru_cache
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).parent
ROOT = HERE.parent
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SR = 24000
FPS = 25
W, H = 1920, 1080
SLIDE = (24, 24, 1536, 864)            # x, y, w, h
FACE = 236                             # portrait diameter
SIDEBAR_X = 1584
FACE_X = SIDEBAR_X + (W - 24 - SIDEBAR_X - FACE) // 2
FACE_Y = [150, 600]                    # top of each portrait
DF = "/Applications/Microsoft PowerPoint.app/Contents/Resources/DFonts/"


def font(name, size):
    for p in (DF + name, "/System/Library/Fonts/Supplemental/Arial.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass


F_SUB = font("Aptos-SemiBold.ttf", 33)
F_SUB_S = font("Aptos-SemiBold.ttf", 28)
F_NAME = font("Aptos-Bold.ttf", 27)
F_SMALL = font("Aptos.ttf", 19)
F_TAG = font("Aptos-Bold.ttf", 15)
INK, MUTED, BG, CARD, LINE = (17, 24, 39), (107, 114, 128), (236, 240, 246), (255, 255, 255), (226, 231, 238)


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------- speech ----------------
_kokoro = None


def tts(text, voice, speed):
    import speech
    cache = HERE / "tts_cache"
    cache.mkdir(exist_ok=True)
    key = hashlib.sha1(f"kokoro2|{voice}|{speed}|{speech.phonemes(text)}".encode()).hexdigest()[:16]
    path = cache / f"{key}.npy"
    if path.exists():
        return np.load(path)
    a = speech.synth(text, voice, speed)
    np.save(path, a)
    return a


PEOPLE = {
    "sude": {"name": "Sudenaz", "student_id": "79730", "voice": "af_heart", "ring": "#2563EB", "portrait": "sude"},
    "salih": {"name": "Salih", "student_id": "79732", "voice": "am_michael", "ring": "#F59E0B", "portrait": "salih"},
}


def config_from_pptx(pptx, png_dir, only=None):
    """Narration = speaker notes. Paragraphs start with 'SUDENAZ:' or 'SALIH:'."""
    from pptx import Presentation
    chapters = json.loads((ROOT / "deck/build/chapters.json").read_text())
    slides = []
    for i, sl in enumerate(Presentation(pptx).slides, 1):
        if only and i not in only:
            continue
        raw = sl.notes_slide.notes_text_frame.text if sl.has_notes_slide else ""
        lines = []
        for para in re.split(r"\n\s*\n|\n(?=[A-Z]+:)", raw):
            m = re.match(r"\s*(SUDENAZ|SUDE|SALIH)\s*:\s*(.+)", para.strip(), re.S)
            if m:
                lines.append({"speaker": {"SUDENAZ": "sude"}.get(m.group(1), m.group(1).lower()), "text": " ".join(m.group(2).split())})
        slides.append({"image": str(Path(png_dir).resolve() / f"slide_{i:03d}.png"),
                       "chapter": chapters[i - 1], "lines": lines})
    return {"title": "From SQL to RAG", "accent": "#2563EB", "slide_pad": 0.6,
            "order": ["sude", "salih"], "people": PEOPLE, "slides": slides}


def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", text.strip())
    return [p for p in parts if p]


def silence(sec):
    return np.zeros(int(sec * SR), np.float32)


def build_audio(cfg):
    """Returns audio, cues [(start,end,speaker,text)], slide_spans [(start,end,idx)]"""
    chunks, cues, spans, pos = [], [], [], 0
    total = sum(len(sentences(l["text"])) for s in cfg["slides"] for l in s["lines"])
    n = 0
    for si, s in enumerate(cfg["slides"]):
        start = pos
        a = silence(cfg.get("slide_pad", 0.7)); chunks.append(a); pos += len(a)
        for line in s["lines"]:
            p = cfg["people"][line["speaker"]]
            for sent in sentences(line["text"]):
                n += 1
                print(f"\r  speech {n}/{total}", end="", flush=True)
                a = tts(sent, p["voice"], p.get("speed", 1.0))
                cues.append((pos, pos + len(a), line["speaker"], sent))
                chunks.append(a); pos += len(a)
                a = silence(0.18); chunks.append(a); pos += len(a)
            a = silence(0.35); chunks.append(a); pos += len(a)
        spans.append((start, pos, si))
    print()
    return np.concatenate(chunks), cues, spans


# ---------------- static background per segment ----------------
def rounded(img, r):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], r, fill=255)
    out = Image.new("RGBA", img.size)
    out.paste(img, (0, 0), m)
    return out


def shadowed(canvas, box, r, blur=16, alpha=40, offset=6):
    x, y, w, h = box
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x, y + offset, x + w, y + h + offset], r, fill=(15, 23, 42, alpha))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            lines.append(cur); cur = w_
    lines.append(cur)
    return lines


@lru_cache(maxsize=8)
def slide_img(path):
    im = Image.open(path).convert("RGB").resize(SLIDE[2:], Image.LANCZOS)
    return rounded(im, 18)


def background(cfg, base, slide_idx, speaker, text, progress, chapter):
    c = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(c)
    shadowed(c, SLIDE, 18)
    c.alpha_composite(slide_img(str(base / cfg["slides"][slide_idx]["image"])), SLIDE[:2])
    # sidebar
    sx, sw = SIDEBAR_X, W - 24 - SIDEBAR_X
    shadowed(c, (sx, 24, sw, 1032), 18, alpha=25)
    d.rounded_rectangle([sx, 24, sx + sw, 1056], 18, fill=CARD)
    d.text((sx + 24, 50), "PRESENTERS", font=F_TAG, fill=MUTED)
    d.text((sx + 24, 72), cfg.get("title", ""), font=F_SMALL, fill=INK)
    for i, key in enumerate(cfg["order"]):
        p = cfg["people"][key]
        ring = hexrgb(p["ring"])
        cx, top = FACE_X + FACE // 2, FACE_Y[i]
        active = key == speaker
        if active:
            d.ellipse([FACE_X - 9, top - 9, FACE_X + FACE + 9, top + FACE + 9], fill=ring)
            d.ellipse([FACE_X - 4, top - 4, FACE_X + FACE + 4, top + FACE + 4], fill=CARD)
        else:
            d.ellipse([FACE_X - 3, top - 3, FACE_X + FACE + 3, top + FACE + 3], fill=LINE)
        name = p["name"]
        tw = d.textlength(name, font=F_NAME)
        d.text((cx - tw / 2, top + FACE + 20), name, font=F_NAME, fill=INK if active else MUTED)
        sid = f"Student ID {p['student_id']}"
        tw = d.textlength(sid, font=F_SMALL)
        d.text((cx - tw / 2, top + FACE + 56), sid, font=F_SMALL, fill=MUTED)
        if active:
            lab = "SPEAKING"
            tw = d.textlength(lab, font=F_TAG)
            y0 = top + FACE + 90
            d.rounded_rectangle([cx - tw / 2 - 14, y0, cx + tw / 2 + 14, y0 + 28], 14, fill=ring)
            d.text((cx - tw / 2, y0 + 5), lab, font=F_TAG, fill=(255, 255, 255))
    # bottom bar: chapter + progress + subtitle
    bx, by, bw = 24, 912, SLIDE[2]
    d.text((bx + 4, by), chapter.upper(), font=F_TAG, fill=MUTED)
    # the progress bar starts after the chapter label, however long the label is
    px = bx + max(300, int(d.textlength(chapter.upper(), font=F_TAG)) + 24)
    d.rounded_rectangle([px, by + 6, bx + bw, by + 12], 3, fill=LINE)
    d.rounded_rectangle([px, by + 6, px + max(6, int((bx + bw - px) * progress)), by + 12], 3,
                        fill=hexrgb(cfg.get("accent", "#2563EB")))
    if text:
        fnt, step = F_SUB, 44
        lines = wrap(d, text, fnt, bw - 120)
        if len(lines) > 2:  # long sentence: smaller type, still inside the bar
            fnt, step = F_SUB_S, 36
            lines = wrap(d, text, fnt, bw - 60)[:3]
        y = by + 32 + (2 - len(lines)) * 22 if len(lines) <= 2 else by + 26
        for ln in lines:
            tw = d.textlength(ln, font=fnt)
            d.text((bx + (bw - tw) / 2, y), ln, font=fnt, fill=INK)
            y += step
    return c.convert("RGB")


# ---------------- talking portraits ----------------
class Faces:
    def __init__(self, cfg):
        self.order = cfg["order"]
        self.img = {}
        mask = Image.new("L", (FACE * 2, FACE * 2), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, FACE * 2 - 1, FACE * 2 - 1], fill=255)
        mask = mask.resize((FACE, FACE), Image.LANCZOS)
        for key in self.order:
            prefix = cfg["people"][key]["portrait"]
            for m in range(3):
                for b in range(2):
                    im = Image.open(HERE / f"portraits/{prefix}_{m}_{b}.png").convert("RGBA").resize((FACE, FACE), Image.LANCZOS)
                    im.putalpha(mask)
                    self.img[key, m, b, True] = im
                    dim = im.copy()
                    rgb = Image.blend(dim.convert("RGB"), Image.new("RGB", dim.size, (255, 255, 255)), 0.35)
                    rgb.putalpha(mask)
                    self.img[key, m, b, False] = rgb
        self.h = FACE_Y[1] - FACE_Y[0] + FACE

    @lru_cache(maxsize=None)
    def frame(self, active, states):
        c = Image.new("RGBA", (FACE, self.h), (0, 0, 0, 0))
        for i, key in enumerate(self.order):
            m, b = states[i]
            c.alpha_composite(self.img[key, m, b, key == active], (0, FACE_Y[i] - FACE_Y[0]))
        return c.tobytes()


def mouth_track(audio, cues, n_frames):
    hop = SR / FPS
    rms = np.array([math.sqrt(float(np.mean(audio[int(f * hop):int((f + 1) * hop)] ** 2) or 0.0))
                    for f in range(n_frames)], np.float32)
    who = [None] * n_frames
    for s, e, spk, _ in cues:
        for f in range(int(s / hop), min(n_frames, int(e / hop) + 1)):
            who[f] = spk
    level = np.zeros(n_frames, np.float32)
    for spk in {c[2] for c in cues}:
        idx = np.array([i for i, w in enumerate(who) if w == spk])
        level[idx] = rms[idx] / (np.percentile(rms[idx], 90) or 1)
    level = np.convolve(level, [0.25, 0.5, 0.25], mode="same")
    mouth = np.where(level < 0.16, 0, np.where(level < 0.48, 1, 2))
    mouth[[w is None for w in who]] = 0
    return mouth, who


def blinks(n, seed):
    rnd, b, f = random.Random(seed), np.zeros(n, bool), 0
    f = int(rnd.uniform(1, 3) * FPS)
    while f < n:
        b[f:f + 3] = True
        f += int(rnd.uniform(2.8, 6.0) * FPS)
    return b


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    if src.suffix == ".pptx":
        only = None
        if len(sys.argv) > 4:  # optional slide range, e.g. 1-13
            a, b = map(int, sys.argv[4].split("-"))
            only = set(range(a, b + 1))
        cfg, base = config_from_pptx(src, sys.argv[3], only), Path("/")
    else:
        cfg, base = json.loads(src.read_text()), src.parent
    print("1/4 speech")
    audio, cues, spans = build_audio(cfg)
    total = len(audio)
    n_frames = math.ceil(total / SR * FPS)
    print(f"   {total / SR / 60:.1f} min, {len(cues)} subtitles")
    # chapter timestamps for the README / YouTube description, plus an .srt subtitle file
    stamps, seen = [], set()
    for s, e, si in spans:
        ch = cfg["slides"][si].get("chapter", "")
        if ch not in seen:
            seen.add(ch)
            t = int(s / SR)
            stamps.append(f"{t // 3600:d}:{t // 60 % 60:02d}:{t % 60:02d} {ch}" if t >= 3600
                          else f"{t // 60:02d}:{t % 60:02d} {ch}")
    out.with_suffix(".chapters.txt").write_text("\n".join(stamps) + "\n")

    def ts(x):
        ms = int(x / SR * 1000)
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    out.with_suffix(".srt").write_text("".join(
        f"{i}\n{ts(s)} --> {ts(e)}\n{t}\n\n" for i, (s, e, _, t) in enumerate(cues, 1)))
    wav = HERE / "build_narration.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())

    print("2/4 backgrounds")
    bgdir = HERE / "build_bg"
    bgdir.mkdir(exist_ok=True)
    for f in bgdir.glob("*.jpg"):
        f.unlink()
    segs = []  # (start_sample, slide_idx, speaker, text)
    for s, e, si in spans:
        segs.append((s, si, None, ""))
        for cs, ce, spk, txt in cues:
            if s <= cs < e:
                segs.append((cs, si, spk, txt))
    lines = []
    for i, (st, si, spk, txt) in enumerate(segs):
        end = segs[i + 1][0] if i + 1 < len(segs) else total
        img = background(cfg, base, si, spk, txt, st / total, cfg["slides"][si].get("chapter", ""))
        p = bgdir / f"{i:05d}.jpg"
        img.save(p, quality=92)
        lines += [f"file '{p.resolve()}'", f"duration {(end - st) / SR:.4f}"]
    lines.append(f"file '{p.resolve()}'")
    (HERE / "build_bg.txt").write_text("\n".join(lines) + "\n")

    print("3/4 render")
    mouth, who = mouth_track(audio, cues, n_frames)
    bl = {k: blinks(n_frames, i + 3) for i, k in enumerate(cfg["order"])}
    faces = Faces(cfg)
    active_speaker, last = [], None
    seg_i = 0
    for f in range(n_frames):
        if who[f]:
            last = who[f]
        active_speaker.append(who[f] or last)
    cmd = [FFMPEG, "-y", "-v", "error", "-stats",
           "-f", "concat", "-safe", "0", "-i", str(HERE / "build_bg.txt"),
           "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{FACE}x{faces.h}", "-r", str(FPS), "-i", "-",
           "-i", str(wav),
           "-filter_complex", f"[0:v]fps={FPS},format=rgba[bg];[bg][1:v]overlay={FACE_X}:{FACE_Y[0]},format=yuv420p[v]",
           "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(n_frames):
        spk = active_speaker[f]
        states = tuple((int(mouth[f]) if who[f] == k else 0, int(bl[k][f])) for k in cfg["order"])
        proc.stdin.write(faces.frame(spk, states))
    proc.stdin.close()
    if proc.wait():
        sys.exit("ffmpeg failed")
    print(f"4/4 done -> {out}")


if __name__ == "__main__":
    main()
