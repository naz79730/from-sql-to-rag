"""'Paper' design system: reusable slide layouts on top of pptkit.

Every layout writes native, editable PowerPoint shapes. Speaker notes use
"SUDENAZ:" / "SALIH:" paragraphs; the video renderer reads exactly these notes,
so the recording always matches the notes.
"""
from pathlib import Path

from pptkit import *  # noqa: F401,F403
from pptkit import MSO_SHAPE

HERE = Path(__file__).parent
IMAGES = HERE / "images"

T = dict(
    bg="FBFAF7", fg="111827", muted="6B7280", faint="9CA3AF",
    blue="2563EB", amber="F59E0B", green="10B981", red="EF4444", violet="7C3AED",
    card="FFFFFF", line="E5E7EB", soft="EEF4FF", soft2="FFF7E6", soft3="ECFDF5",
    code_bg="0F172A",
    code=dict(kw="7DD3FC", type="FCD34D", str="86EFAC", param="FDBA74", op="F472B6",
              cmt="64748B", fg="E2E8F0", num="FDBA74"),
)
PRESENTER = {"sude": ("Sudenaz", T["blue"]), "salih": ("Salih", T["amber"]), "both": ("Sudenaz & Salih", T["green"])}
TITLE = "From SQL to RAG"


class Deck:
    def __init__(self):
        self.prs = new_deck()
        self.page = 0
        self.chapter = ""
        self.chapters = []  # (number, title, first page)
        self.meta = []      # chapter label per slide (used by the video renderer)

    def slide(self, chapter_tag=None):
        self.page += 1
        self.meta.append(self.chapter)
        sl = blank(self.prs, bg=T["bg"])
        return sl

    def save(self, path):
        # Drop theme style references (they add theme shadows); every shape sets its own fill/line.
        from pptx.oxml.ns import qn as _qn
        for sl in self.prs.slides:
            for el in sl.shapes._spTree.iter(_qn("p:sp"), _qn("p:cxnSp")):
                st = el.find(_qn("p:style"))
                if st is not None:
                    el.remove(st)
        self.prs.save(path)
        import json
        (HERE / "build" / "chapters.json").write_text(json.dumps(self.meta, indent=1))


# ---------- chrome ----------
def tag(sl, x, y, text_, color=None, fill_alpha=0.12):
    color = color or T["blue"]
    w = 0.115 * len(text_) + 0.45
    rbox(sl, x, y, w, 0.34, r=0.17, fill=color, alpha=fill_alpha)
    text(sl, x, y, w, 0.34, text_, 10.5, color, True, align="c", anchor="m")
    return w


def header(d, sl, title, subtitle=None, color=None):
    tag(sl, 0.7, 0.45, d.chapter.upper(), color)
    text(sl, 0.7, 0.88, 11.9, 0.75, title, 32, T["fg"], True)
    if subtitle:
        text(sl, 0.7, 1.58, 11.9, 0.5, subtitle, 15.5, T["muted"])
    footer(d, sl)


def footer(d, sl):
    text(sl, 0.7, 7.02, 6, 0.28, f"{TITLE}  ·  IT Elective IV: Team Project  ·  Sudenaz 79730 & Salih 79732", 9.5, T["faint"])
    text(sl, 11.63, 7.02, 1.0, 0.28, f"{d.page:02d}", 9.5, T["faint"], True, align="r")


def card(sl, x, y, w, h, fill=None, line_=None, shadow_=True, r=0.14):
    c = rbox(sl, x, y, w, h, r=r, fill=fill or T["card"], line=line_ or T["line"])
    if shadow_:
        shadow(c, blur=14, dist=3, alpha=0.07)
    return c


def number_badge(sl, cx, cy, n, color, d=0.42, size=13):
    circle(sl, cx, cy, d, fill=color)
    text(sl, cx - d / 2, cy - d / 2, d, d, str(n), size, "FFFFFF", True, align="c", anchor="m")


def key_idea(sl, txt, y=6.3, color=None, label="Key idea"):
    color = color or T["blue"]
    rbox(sl, 0.7, y, 11.93, 0.52, r=0.12, fill=color, alpha=0.10)
    box(sl, 0.7, y + 0.1, 0.06, 0.32, fill=color)
    text(sl, 0.95, y, 11.5, 0.52, [[(label + "   ", {"bold": True, "color": color}), (txt, {})]],
         13.5, T["fg"], anchor="m")


def bullets(sl, x, y, w, h, items, size=17, color=None, gap=10, dot=None):
    """items: str or (bold_lead, rest)"""
    paras = []
    for it in items:
        lead, rest = (it if isinstance(it, tuple) else (None, it))
        runs = [("•  ", {"color": dot or T["blue"], "bold": True})]
        if lead:
            runs.append((lead + " ", {"bold": True}))
        runs.append((rest, {}))
        paras.append(runs)
    return text(sl, x, y, w, h, paras, size, color or T["fg"], after=gap, spacing=1.08)


def image_or(sl, name, x, y, w, h, fallback):
    """Use an AI illustration from deck/images/<name>.png|jpg if present, else draw fallback()."""
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = IMAGES / f"{name}.{ext}"
        if p.exists():
            pic = picture(sl, str(p), x, y, w, h)
            return pic
    fallback()


# ---------- whole-slide layouts ----------
def section(d, number, title, subtitle, presenter, minutes):
    sl = d.slide()
    d.chapters.append((number, title, d.page))
    name, color = PRESENTER[presenter]
    box(sl, 0, 0, 4.6, 7.5, fill=color, alpha=0.08)
    text(sl, 0.7, 1.2, 3.8, 2.4, f"{number:02d}", 120, color, True)
    text(sl, 0.75, 3.55, 3.6, 0.4, "CHAPTER", 13, color, True)
    # anchored at the bottom: a two-line title grows upwards and never touches the subtitle
    text(sl, 5.3, 0.8, 7.4, 2.7, title, 44 if len(title) <= 30 else 38, T["fg"], True, spacing=0.95, anchor="b")
    text(sl, 5.3, 3.75, 7.2, 1.2, subtitle, 18, T["muted"], spacing=1.15)
    rbox(sl, 5.3, 5.2, 2.9, 0.46, r=0.23, fill=T["card"], line=T["line"])
    circle(sl, 5.56, 5.43, 0.22, fill=color)
    text(sl, 5.78, 5.2, 2.4, 0.46, f"Presented by {name}", 12, T["fg"], True, anchor="m")
    rbox(sl, 8.35, 5.2, 1.5, 0.46, r=0.23, fill=T["card"], line=T["line"])
    text(sl, 8.35, 5.2, 1.5, 0.46, f"~{minutes} min", 12, T["muted"], True, align="c", anchor="m")
    footer(d, sl)
    return sl


def recap(d, items, next_title, color=None):
    color = color or T["blue"]
    sl = d.slide()
    header(d, sl, "Recap", f"What to remember from {d.chapter.split('·')[-1].strip()}", color)
    for i, (t, desc) in enumerate(items):
        y = 2.35 + i * 1.12
        card(sl, 0.7, y, 8.2, 0.95)
        number_badge(sl, 1.18, y + 0.475, i + 1, color)
        text(sl, 1.6, y + 0.12, 7.1, 0.35, t, 16, T["fg"], True)
        text(sl, 1.6, y + 0.48, 7.1, 0.4, desc, 12.5, T["muted"])
    rbox(sl, 9.3, 2.35, 3.33, 3.22, r=0.2, fill=color, alpha=0.08)
    text(sl, 9.6, 2.6, 2.8, 0.3, "UP NEXT", 11, color, True)
    text(sl, 9.6, 2.95, 2.8, 2.4, next_title, 20, T["fg"], True, spacing=1.05)
    return sl


# ---------- code and data ----------
PY_KW = set("""def return for in if elif else import from class raise with as not and or is None True False
try except finally yield lambda while pass async await""".split())
PY_TOKEN = None


def py_runs(code, theme):
    """Minimal Python highlighter for slides."""
    import re as _re
    tok = _re.compile(r"(#[^\n]*)|(\"\"\"[^\n]*|'[^']*'|\"[^\"]*\")|(@\w+)|(\w+)|(\s+)|(.)")
    paras = []
    for ln in code.split("\n"):
        runs = []
        for m in tok.finditer(ln):
            cmt, st_, deco, word, ws, other = m.groups()
            t = m.group(0)
            if cmt:
                stl = {"color": theme["cmt"], "italic": True}
            elif st_:
                stl = {"color": theme["str"]}
            elif deco:
                stl = {"color": theme["param"]}
            elif word and word in PY_KW:
                stl = {"color": theme["kw"], "bold": True}
            elif word and word[:1].isupper():
                stl = {"color": theme["type"]}
            elif word and word.isdigit():
                stl = {"color": theme["num"]}
            else:
                stl = {"color": theme["fg"]}
            stl["font"] = MONO
            runs.append((t, stl))
        paras.append(runs or [(" ", {"font": MONO, "color": theme["fg"]})])
    return paras


def code_panel(sl, x, y, w, h, code, size=12.5, label=None, lang="sql", spacing=1.12):
    """Dark code card like on the title slides; label = file name shown on top."""
    c = rbox(sl, x, y, w, h, r=0.16, fill=T["code_bg"])
    shadow(c, blur=16, dist=4, alpha=0.18)
    top = y + 0.22
    if label:
        for k, col in enumerate(("EF4444", "F59E0B", "10B981")):
            circle(sl, x + 0.3 + k * 0.2, y + 0.27, 0.11, fill=col, alpha=0.85)
        text(sl, x + 0.95, y + 0.1, w - 1.2, 0.34, label, 10.5, T["code"]["cmt"], font=MONO, anchor="m")
        top = y + 0.55
    # shrink the font if the code would not fit (height: lines, width: longest line in a monospace font)
    lines_ = code.split("\n")
    avail_h = h - (top - y) - 0.15
    avail_w = w - 0.55
    size = min(size, avail_h / (len(lines_) * 0.0168 * spacing),
               avail_w / (max(len(l) for l in lines_) * 0.55 / 72))
    size = round(size * 10) / 10
    runs = sql_runs(code, T["code"]) if lang == "sql" else py_runs(code, T["code"])
    text(sl, x + 0.3, top, w - 0.5, h - (top - y) - 0.1, runs, size, T["code"]["fg"], spacing=spacing)
    return c


def result_table(sl, x, y, w, cols, rows, widths=None, size=11.5, row_h=0.36, label=None, num_cols=()):
    """A query result rendered like psql output, but readable."""
    widths = widths or [w / len(cols)] * len(cols)
    top = y
    h = (len(rows) + 1) * row_h + (0.42 if label else 0) + 0.12
    card(sl, x, y, w, h, shadow_=False)
    if label:
        text(sl, x + 0.2, y + 0.08, w - 0.4, 0.3, label, 10, T["muted"], True)
        top += 0.42
    rbox(sl, x + 0.06, top, w - 0.12, row_h, r=0.06, fill="F3F4F6")
    cx = x + 0.2
    for c, cw in zip(cols, widths):
        text(sl, cx, top, cw - 0.1, row_h, c, 9.5, T["muted"], True, anchor="m",
             align="r" if c in num_cols else "l")
        cx += cw
    for i, r in enumerate(rows):
        ry = top + (i + 1) * row_h
        if i:
            line(sl, x + 0.15, ry, x + w - 0.15, ry, T["line"], 0.5)
        cx = x + 0.2
        for j, (v, cw) in enumerate(zip(r, widths)):
            text(sl, cx, ry, cw - 0.1, row_h, str(v), size, T["fg"], font=MONO, anchor="m",
                 align="r" if cols[j] in num_cols else "l")
            cx += cw
    return h


def callout(sl, x, y, w, n, title, desc, color, h=0.9):
    """Numbered explanation next to code."""
    number_badge(sl, x + 0.2, y + 0.22, n, color, d=0.36, size=11)
    text(sl, x + 0.5, y + 0.02, w - 0.5, 0.36, title, 13.5, T["fg"], True)
    long_ = len(desc) * 0.083 > (w - 0.5)  # would wrap at 11.5 pt
    text(sl, x + 0.5, y + 0.36, w - 0.5, h - 0.36, desc, 10.5 if long_ and h < 0.9 else 11.5, T["muted"],
         spacing=1.0 if long_ else 1.05)
