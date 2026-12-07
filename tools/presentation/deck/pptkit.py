"""Small helper layer over python-pptx for native, editable, designed slides."""
import random
import re

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

FONT = "Aptos"
MONO = "Consolas"
W, H = 13.333, 7.5


def rgb(h):
    return RGBColor.from_string(h.lstrip("#"))


def new_deck():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    return prs


def blank(prs, bg=None, gradient=None, angle=90):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    if gradient:
        f = s.background.fill
        f.gradient()
        f.gradient_angle = angle
        st = f.gradient_stops
        st[0].color.rgb, st[0].position = rgb(gradient[0]), 0
        st[1].color.rgb, st[1].position = rgb(gradient[1]), 1.0
    elif bg:
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = rgb(bg)
    return s


def _alpha(shape, alpha):
    for clr in shape._element.spPr.iter(qn("a:srgbClr")):
        for old in clr.findall(qn("a:alpha")):
            clr.remove(old)
        a = etree.SubElement(clr, qn("a:alpha"))
        a.set("val", str(int(alpha * 100000)))


def shadow(shape, blur=18, dist=4, alpha=0.22, color="000000"):
    spPr = shape._element.spPr
    eff = spPr.find(qn("a:effectLst"))
    if eff is None:
        eff = etree.SubElement(spPr, qn("a:effectLst"))
    sh = etree.SubElement(eff, qn("a:outerShdw"), blurRad=str(Pt(blur)), dist=str(Pt(dist)),
                          dir="5400000", algn="t", rotWithShape="0")
    c = etree.SubElement(sh, qn("a:srgbClr"), val=color)
    etree.SubElement(c, qn("a:alpha"), val=str(int(alpha * 100000)))


def box(sl, x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.RECTANGLE,
        radius=None, alpha=None, gradient=None, angle=0, line_alpha=None, dash=False):
    s = sl.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if gradient:
        s.fill.gradient()
        s.fill.gradient_angle = angle
        st = s.fill.gradient_stops
        st[0].color.rgb, st[0].position = rgb(gradient[0]), 0
        st[1].color.rgb, st[1].position = rgb(gradient[1]), 1.0
    elif fill:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
        if alpha is not None:
            _alpha(s, alpha)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(lw)
        if dash:
            from pptx.enum.dml import MSO_LINE
            s.line.dash_style = MSO_LINE.DASH
        if line_alpha is not None:
            ln = s._element.spPr.find(qn("a:ln"))
            for clr in ln.iter(qn("a:srgbClr")):
                etree.SubElement(clr, qn("a:alpha"), val=str(int(line_alpha * 100000)))
    else:
        s.line.fill.background()
    if radius is not None:
        s.adjustments[0] = radius
    s.text_frame.text = ""
    s.shadow.inherit = False  # no theme shadow
    return s


def rbox(sl, x, y, w, h, r=0.12, **kw):
    # r is given in inches; convert to the relative adjustment
    adj = min(0.5, r / min(w, h))
    return box(sl, x, y, w, h, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=adj, **kw)


def circle(sl, cx, cy, d, **kw):
    return box(sl, cx - d / 2, cy - d / 2, d, d, shape=MSO_SHAPE.OVAL, **kw)


def text(sl, x, y, w, h, paras, size=18, color="000000", bold=False, font=FONT,
         align="l", anchor="t", spacing=None, after=0, margin=0.0, wrap=True):
    """paras: str | list of paragraphs; a paragraph is str or list of runs
    (text, dict(color=, bold=, size=, font=, italic=))."""
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(paras, str):
        paras = [paras]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        if spacing:
            p.line_spacing = spacing
        p.space_after = Pt(after)
        runs = [(para, {})] if isinstance(para, str) else para
        for t, st in runs:
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = st.get("font", font)
            f.size = Pt(st.get("size", size))
            f.bold = st.get("bold", bold)
            f.italic = st.get("italic", False)
            f.color.rgb = rgb(st.get("color", color))
    return tb


def arrow(sl, x1, y1, x2, y2, color, width=1.75, elbow=False, dash=False, alpha=None):
    kind = MSO_CONNECTOR.ELBOW if elbow else MSO_CONNECTOR.STRAIGHT
    c = sl.shapes.add_connector(kind, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    if dash:
        etree.SubElement(ln, qn("a:prstDash"), val="dash")
    etree.SubElement(ln, qn("a:tailEnd"), type="triangle", w="med", len="med")
    if alpha is not None:
        for clr in ln.iter(qn("a:srgbClr")):
            etree.SubElement(clr, qn("a:alpha"), val=str(int(alpha * 100000)))
    return c


def line(sl, x1, y1, x2, y2, color, width=1.0, alpha=None):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(width)
    if alpha is not None:
        for clr in c.line._get_or_add_ln().iter(qn("a:srgbClr")):
            etree.SubElement(clr, qn("a:alpha"), val=str(int(alpha * 100000)))
    return c


def notes(sl, txt):
    sl.notes_slide.notes_text_frame.text = txt


def picture(sl, path, x, y, w=None, h=None):
    return sl.shapes.add_picture(path, Inches(x), Inches(y),
                                 Inches(w) if w else None, Inches(h) if h else None)


# ---------- SQL syntax highlighting ----------
SQL_KW = set("""SELECT FROM WHERE JOIN LEFT INNER ON AS ORDER BY LIMIT GROUP HAVING INSERT INTO
VALUES UPDATE SET DELETE CREATE TABLE INDEX USING PRIMARY KEY REFERENCES NOT NULL AND OR
BEGIN COMMIT ROLLBACK EXTENSION IF EXISTS WITH DESC ASC RESTRICT CASCADE UNIQUE CHECK DEFAULT
RETURNING OVER PARTITION GENERATED ALWAYS IDENTITY STORED TRIGGER EXPLAIN DISTINCT FILTER CASE WHEN
THEN ELSE END IS FULL OUTER BETWEEN IN LIKE ILIKE OFFSET FOR EACH ROW EXECUTE FUNCTION BEFORE
ANALYZE COALESCE COUNT SUM AVG MAX MIN""".split())
SQL_TYPES = set("SERIAL INT INTEGER TEXT VARCHAR VECTOR TIMESTAMPTZ BIGINT BOOLEAN TSVECTOR REAL".split())
TOKEN = re.compile(r"(--[^\n]*)|('[^']*')|(:\w+)|(<=>|<->|<#>)|(\w+)|(\s+)|(.)")


def sql_runs(code, theme):
    """Returns paragraphs (list of runs) for text(); theme keys: kw, type, str, param, op, cmt, fg, num"""
    paras = []
    for ln in code.split("\n"):
        runs = []
        for m in TOKEN.finditer(ln):
            cmt, s, prm, op, word, ws, other = m.groups()
            t = m.group(0)
            if cmt:
                st = {"color": theme["cmt"], "italic": True}
            elif s:
                st = {"color": theme["str"]}
            elif prm:
                st = {"color": theme["param"]}
            elif op:
                st = {"color": theme["op"], "bold": True}
            elif word and word.upper() in SQL_KW:
                st = {"color": theme["kw"], "bold": True}
            elif word and word.upper() in SQL_TYPES:
                st = {"color": theme["type"]}
            elif word and word.isdigit():
                st = {"color": theme["num"]}
            else:
                st = {"color": theme["fg"]}
            st["font"] = MONO
            runs.append((t, st))
        paras.append(runs or [(" ", {"font": MONO, "color": theme["fg"]})])
    return paras


def embedding_space(sl, x, y, w, h, colors, query_color, seed=3, n=110, line_color=None):
    """Abstract 'vector space' art: three clusters, a query point and its nearest neighbours."""
    rnd = random.Random(seed)
    centers = [(x + w * 0.28, y + h * 0.35), (x + w * 0.70, y + h * 0.30), (x + w * 0.52, y + h * 0.72)]
    pts = []
    for i in range(n):
        ci = i % 3
        cx, cy = centers[ci]
        px = min(x + w - 0.1, max(x + 0.1, rnd.gauss(cx, w * 0.11)))
        py = min(y + h - 0.1, max(y + 0.1, rnd.gauss(cy, h * 0.11)))
        d = rnd.uniform(0.05, 0.16)
        pts.append((px, py, d, ci))
    qx, qy = x + w * 0.60, y + h * 0.50
    near = sorted(pts, key=lambda p: (p[0] - qx) ** 2 + (p[1] - qy) ** 2)[:6]
    for px, py, d, ci in near:
        line(sl, qx, qy, px, py, line_color or query_color, 1.25, alpha=0.75)
    for px, py, d, ci in pts:
        circle(sl, px, py, d, fill=colors[ci], alpha=rnd.uniform(0.45, 0.95))
    for dd, a in ((1.3, 0.10), (0.85, 0.18), (0.5, 0.35)):
        circle(sl, qx, qy, dd, fill=query_color, alpha=a)
    circle(sl, qx, qy, 0.26, fill=query_color, line="FFFFFF", lw=2)
