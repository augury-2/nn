"""Layout helpers for the inventory lecture deck (python-pptx)."""
import os
import re

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = os.path.join(os.path.dirname(__file__), "..")
IMG = os.path.join(ROOT, "build", "img")
ASSETS = os.path.join(ROOT, "assets")

FONT = "Calibri"


def rgb(h):
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


NAVY = "0B2545"; INK = "1E293B"; SLATE = "475569"; MUTED = "94A3B8"; LINE = "E2E8F0"
BG = "F8FAFC"; WHITE = "FFFFFF"; TEAL = "0E7C86"; TEAL_L = "E0F2F1"; TEAL_M = "9FD3D6"
AMBER = "D97706"; AMBER_L = "FEF3C7"; RED = "B91C1C"; RED_L = "FEE2E2"; GREEN = "15803D"
NAVY_L = "E8EEF6"

SW, SH = Inches(13.333), Inches(7.5)


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = SW, SH
        self.blank = self.prs.slide_layouts[6]
        self.links = []      # (shape, key)
        self.anchors = {}    # key -> slide
        self.n = 0

    def new(self, notes="", key=None, bg=WHITE):
        s = self.prs.slides.add_slide(self.blank)
        self.n += 1
        fill = s.background.fill
        fill.solid(); fill.fore_color.rgb = rgb(bg)
        if notes:
            s.notes_slide.notes_text_frame.text = notes.strip()
        if key:
            self.anchors[key] = s
        return s

    def link(self, shape, key):
        self.links.append((shape, key))

    def resolve_links(self):
        for shape, key in self.links:
            shape.click_action.target_slide = self.anchors[key]

    def save(self, path):
        self.resolve_links()
        self.prs.save(path)


# ------------------------------------------------------------------ text
_BOLD = re.compile(r"(\*\*.+?\*\*)")


def _runs(p, text, size, color, bold=False, italic=False, font=FONT):
    parts = _BOLD.split(text)
    for part in parts:
        if not part:
            continue
        b = bold
        if part.startswith("**") and part.endswith("**"):
            part = part[2:-2]; b = True
        r = p.add_run(); r.text = part
        f = r.font; f.size = Pt(size); f.bold = b; f.italic = italic; f.name = font
        f.color.rgb = rgb(color)


def _bullet(p, char="•", indent=0.22, color=TEAL, level_indent=0.0):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(indent + level_indent))))
    pPr.set("indent", str(int(-Inches(indent))))
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum"):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    buClr = etree.SubElement(pPr, qn("a:buClr"))
    srgb = etree.SubElement(buClr, qn("a:srgbClr")); srgb.set("val", color)
    bu = etree.SubElement(pPr, qn("a:buChar")); bu.set("char", char)


def text(slide, x, y, w, h, paras, size=16, color=INK, bold=False, align="l", anchor="t",
         bullets=False, spacing=4, italic=False, font=FONT, line=None, bullet_color=TEAL, margin=0.04):
    """paras: str or list of str / (str, dict) where dict can override size,color,bold,bullet,level."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(paras, str):
        paras = [paras]
    for i, item in enumerate(paras):
        opts = {}
        if isinstance(item, tuple):
            item, opts = item
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[opts.get("align", align)]
        p.space_after = Pt(opts.get("spacing", spacing))
        if line:
            p.line_spacing = line
        _runs(p, item, opts.get("size", size), opts.get("color", color), opts.get("bold", bold),
              opts.get("italic", italic), font)
        if opts.get("bullet", bullets):
            _bullet(p, opts.get("char", "•"), level_indent=0.25 * opts.get("level", 0),
                    color=opts.get("bcolor", bullet_color))
    return tb


def box(slide, x, y, w, h, fill=WHITE, line=None, radius=None, shape=None, lw=1.0, shadow=False):
    shp = shape or (MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE)
    s = slide.shapes.add_shape(shp, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius and shp == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    if line:
        s.line.color.rgb = rgb(line); s.line.width = Pt(lw)
    else:
        s.line.fill.background()
    if not shadow:
        sp = s._element.spPr
        ln = sp.find(qn("a:ln"))
        eff = etree.Element(qn("a:effectLst"))
        if ln is not None:
            ln.addnext(eff)
        else:
            sp.append(eff)
    st = s._element.find(qn("p:style"))
    if st is not None:
        s._element.remove(st)
    s.text_frame.text = ""
    return s


def shape_text(s, paras, size=14, color=INK, bold=False, align="c", anchor="m", margin=0.08, spacing=2):
    tf = s.text_frame
    tf.word_wrap = True
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(paras, str):
        paras = [paras]
    for i, item in enumerate(paras):
        opts = {}
        if isinstance(item, tuple):
            item, opts = item
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[opts.get("align", align)]
        p.space_after = Pt(opts.get("spacing", spacing))
        _runs(p, item, opts.get("size", size), opts.get("color", color), opts.get("bold", bold))
    return s


def line(slide, x1, y1, x2, y2, color=MUTED, width=1.25, arrow=False, dash=False):
    c = slide.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color); c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    if dash:
        d = etree.SubElement(ln, qn("a:prstDash")); d.set("val", "dash")
    if arrow:
        t = etree.SubElement(ln, qn("a:tailEnd")); t.set("type", "triangle"); t.set("w", "med"); t.set("len", "med")
    return c


def picture(slide, path, x, y, w=None, h=None, crop=None):
    kw = {}
    if w is not None: kw["width"] = Inches(w)
    if h is not None: kw["height"] = Inches(h)
    p = slide.shapes.add_picture(path, Inches(x), Inches(y), **kw)
    if crop:
        p.crop_left, p.crop_right, p.crop_top, p.crop_bottom = crop
    return p


def picture_fill(slide, path, x, y, w, h):
    """Place image filling the w x h frame (center crop)."""
    from PIL import Image
    iw, ih = Image.open(path).size
    fr, ir = w / h, iw / ih
    p = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    if ir > fr:  # too wide
        c = (1 - fr / ir) / 2; p.crop_left = c; p.crop_right = c
    else:
        c = (1 - ir / fr) / 2; p.crop_top = c; p.crop_bottom = c
    return p


def img(name):
    return os.path.join(IMG, name)


def asset(name):
    return os.path.join(ASSETS, name)


def formula(slide, name, x, y, h=None, w=None):
    return picture(slide, img(name), x, y, w=w, h=h)


# --------------------------------------------------------------- chrome
def pill(slide, x, y, label, fill=AMBER, color=WHITE, size=11, w=None, h=0.32):
    w = w or (0.105 * len(label) * size / 11 + 0.35)
    s = box(slide, x, y, w, h, fill=fill, radius=0.5)
    shape_text(s, label, size=size, color=color, bold=True, margin=0.04)
    return s


def header(slide, kicker, title, deck=None, subtitle=None):
    text(slide, 0.6, 0.38, 9.5, 0.3, kicker.upper(), size=12, color=TEAL, bold=True)
    text(slide, 0.6, 0.66, 12.1, 0.8, title, size=30, color=NAVY, bold=True, line=0.95)
    if subtitle:
        text(slide, 0.6, 1.38, 12.1, 0.4, subtitle, size=16, color=SLATE)


def footer(slide, deck, section=""):
    line(slide, 0.6, 7.03, 12.73, 7.03, color=LINE, width=0.75)
    text(slide, 0.6, 7.07, 8, 0.3, f"Inventory Planning & Control Models  ·  {section}" if section else
         "Inventory Planning & Control Models", size=10, color=MUTED)
    t = text(slide, 11.0, 7.07, 1.73, 0.3, f"{deck.n}", size=10, color=MUTED, align="r")
    a = text(slide, 9.9, 7.07, 1.2, 0.3, "◂ Agenda", size=10, color=TEAL, bold=True, align="r")
    deck.link(a, "agenda")


def takeaway(slide, msg, y=6.28, x=0.6, w=12.13, h=0.6, label="Managerial takeaway"):
    b = box(slide, x, y, w, h, fill=TEAL_L)
    box(slide, x, y, 0.09, h, fill=TEAL)
    text(slide, x + 0.25, y, w - 0.35, h, f"**{label}.**  {msg}", size=15, color=NAVY, anchor="m")
    return b


def badge_illustrative(slide, x=None, y=0.4, label="ILLUSTRATIVE DATA"):
    w = 0.09 * len(label) + 0.45
    x = x if x is not None else 12.73 - w
    return pill(slide, x, y, label, fill=LINE, color=SLATE, size=10, w=w)


def badge_activity(slide, label, x=None, y=0.38):
    w = 0.098 * len(label) + 0.5
    x = x if x is not None else 12.73 - w
    return pill(slide, x, y, label, fill=AMBER, color=WHITE, size=11, w=w)


def badge_reveal(slide, label="INSTRUCTOR REVEAL", x=None, y=0.38):
    w = 0.098 * len(label) + 0.5
    x = x if x is not None else 12.73 - w
    return pill(slide, x, y, label, fill=NAVY, color=WHITE, size=11, w=w)


def card(slide, x, y, w, h, title, body, accent=TEAL, fill=WHITE, title_size=17, body_size=14,
         border=LINE, bullets=True, tag=None):
    box(slide, x, y, w, h, fill=fill, line=border, lw=0.75)
    box(slide, x, y, w, 0.07, fill=accent)
    ty = y + 0.18
    if tag:
        pill(slide, x + 0.2, ty, tag, fill=accent, size=10, h=0.27)
        ty += 0.38
    text(slide, x + 0.2, ty, w - 0.4, 0.45, title, size=title_size, color=NAVY, bold=True)
    paras = [(b, {"bullet": bullets}) if isinstance(b, str) else b for b in body]
    text(slide, x + 0.2, ty + 0.46, w - 0.4, h - (ty - y) - 0.55, paras, size=body_size, color=INK, spacing=5)


def table(slide, x, y, w, data, col_w, row_h=0.4, header_fill=NAVY, header_color=WHITE, size=12,
          header_size=12.5, zebra=BG, fills=None, bold_first_col=True, colors=None, aligns=None, h=None):
    rows, cols = len(data), len(data[0])
    gs = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(h or row_h * rows))
    tbl = gs.table
    tblPr = tbl._tbl.tblPr
    # remove default style
    for k in ("bandRow", "firstRow"):
        tblPr.set(k, "0")
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i in range(rows):
        tbl.rows[i].height = Inches(row_h)
        for j in range(cols):
            c = tbl.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = Inches(0.04)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            val = data[i][j]
            tf = c.text_frame; tf.word_wrap = True
            lines = val.split("\n") if isinstance(val, str) else [str(val)]
            for k, ln in enumerate(lines):
                p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                if aligns:
                    p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[aligns[j]]
                if i == 0:
                    _runs(p, ln, header_size, header_color, bold=True)
                else:
                    col = (colors or {}).get((i, j), INK)
                    _runs(p, ln, size, col, bold=(bold_first_col and j == 0))
            c.fill.solid()
            if i == 0:
                c.fill.fore_color.rgb = rgb(header_fill)
            elif fills and (i, j) in fills:
                c.fill.fore_color.rgb = rgb(fills[(i, j)])
            elif fills and (i, None) in fills:
                c.fill.fore_color.rgb = rgb(fills[(i, None)])
            else:
                c.fill.fore_color.rgb = rgb(zebra if i % 2 == 0 else WHITE)
    return gs


def chevron(slide, x, y, w, h, fill, label, size=14, color=WHITE, first=False):
    s = box(slide, x, y, w, h, fill=fill, shape=MSO_SHAPE.PENTAGON if first else MSO_SHAPE.CHEVRON)
    shape_text(s, label, size=size, color=color, bold=True, margin=0.05)
    return s


def credit(slide, x, y, w, msg, color=MUTED, size=8.5, align="l"):
    return text(slide, x, y, w, 0.25, msg, size=size, color=color, align=align, italic=True)
