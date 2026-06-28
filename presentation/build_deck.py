"""
Build a professional 4-hour training deck:

    "The Convergence of AI, Telecom & IoT in Education Systems"

Source: PPT_document_final (2-hour seminar report), expanded with research-level
facts, figures and case studies and re-paced for a full 4-hour lecture/training.

Generates:  AI_Telecom_IoT_Education_4hr.pptx   (with speaker notes on every slide)
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from PIL import Image

HERE = os.path.dirname(__file__)
CHARTS = os.path.join(HERE, "charts")

# ---------------------------------------------------------------------------
# Brand system
# ---------------------------------------------------------------------------
NAVY   = RGBColor(0x0F, 0x2A, 0x43)
TEAL   = RGBColor(0x00, 0xA6, 0xA6)
AMBER  = RGBColor(0xF2, 0xA9, 0x00)
CORAL  = RGBColor(0xE8, 0x61, 0x5A)
SLATE  = RGBColor(0x5A, 0x6B, 0x7B)
LIGHT  = RGBColor(0xEE, 0xF3, 0xF6)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
GREEN  = RGBColor(0x2E, 0x9E, 0x6B)
DARKP  = RGBColor(0x0A, 0x1E, 0x30)   # darker panel
INK    = RGBColor(0x22, 0x2B, 0x33)

TITLE_FONT = "Segoe UI Semibold"
HEAD_FONT  = "Segoe UI"
BODY_FONT  = "Calibri"

EMU_W = Inches(13.333)
EMU_H = Inches(7.5)

prs = Presentation()
prs.slide_width = EMU_W
prs.slide_height = EMU_H
BLANK = prs.slide_layouts[6]

# module accent colors (for footer + dividers)
MODULE_COLORS = {
    "OPENING": TEAL,
    "MODULE 1": TEAL,
    "MODULE 2": AMBER,
    "MODULE 3": GREEN,
    "MODULE 4": CORAL,
    "MODULE 5": TEAL,
    "MODULE 6": GREEN,
    "MODULE 7": AMBER,
    "CLOSE": NAVY,
}

# running state for footer labels
_current_module = "OPENING"


# ---------------------------------------------------------------------------
# Low-level helpers
# ---------------------------------------------------------------------------
def _set_fill(shape, color):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def add_slide():
    return prs.slides.add_slide(BLANK)


def set_bg(slide, color):
    rect = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, EMU_W, EMU_H)
    _set_fill(rect, color)
    rect.shadow.inherit = False
    # send to back
    sp = rect._element
    sp.getparent().remove(sp)
    slide.shapes._spTree.insert(2, sp)
    return rect


def rect(slide, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE, line=None, line_w=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    _set_fill(s, color)
    if line is not None:
        s.line.color.rgb = line
        s.line.width = Pt(line_w or 1)
    s.shadow.inherit = False
    return s


def textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    return tb, tf


def set_run(run, text, font=BODY_FONT, size=18, color=INK, bold=False, italic=False):
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic
    return run


def para(tf, text, font=BODY_FONT, size=18, color=INK, bold=False, italic=False,
         align=PP_ALIGN.LEFT, space_after=8, space_before=0, level=0, first=False,
         line_spacing=1.06):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after)
    p.space_before = Pt(space_before)
    p.level = level
    if line_spacing:
        p.line_spacing = line_spacing
    set_run(p.add_run(), text, font, size, color, bold, italic)
    return p


def bullet(tf, text, size=18, color=INK, bold=False, first=False, level=0,
           marker="•", marker_color=None, space_after=9):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = PP_ALIGN.LEFT
    p.space_after = Pt(space_after)
    p.level = level
    p.line_spacing = 1.04
    indent = "    " * level
    if marker:
        set_run(p.add_run(), f"{indent}{marker}  ", BODY_FONT, size,
                marker_color or TEAL, True)
    set_run(p.add_run(), text, BODY_FONT, size, color, bold)
    return p


def fit_picture(slide, path, box_x, box_y, box_w, box_h):
    """Add a picture scaled to fit inside the given box (inches), centered."""
    if not os.path.exists(path):
        return None
    with Image.open(path) as im:
        iw, ih = im.size
    ar = iw / ih
    box_ar = box_w / box_h
    if ar >= box_ar:
        w = box_w
        h = box_w / ar
    else:
        h = box_h
        w = box_h * ar
    x = box_x + (box_w - w) / 2
    y = box_y + (box_h - h) / 2
    return slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))


def notes(slide, text):
    tf = slide.notes_slide.notes_text_frame
    tf.text = text.strip()
    for p in tf.paragraphs:
        for r in p.runs:
            r.font.size = Pt(12)
            r.font.name = BODY_FONT
    return slide


def footer(slide, label=None, dark=False):
    """Module label (left) + page number (right) + thin accent line."""
    global _page
    label = label or _current_module
    acc = MODULE_COLORS.get(_current_module, TEAL)
    fg = WHITE if dark else SLATE
    # thin baseline
    rect(slide, 0.0, 7.18, 13.333, 0.02, acc)
    tb, tf = textbox(slide, 0.55, 7.08, 7.0, 0.35)
    para(tf, label.upper() + "   |   AI · TELECOM · IoT IN EDUCATION",
         HEAD_FONT, 10, fg, True, first=True, space_after=0)
    tb2, tf2 = textbox(slide, 11.6, 7.08, 1.2, 0.35)
    para(tf2, f"{_page:02d}", HEAD_FONT, 10, fg, True, align=PP_ALIGN.RIGHT,
         first=True, space_after=0)


# page counter
_page = 0


def header(slide, kicker, title, accent=None):
    """Standard content-slide header: kicker + title + accent rule."""
    accent = accent or MODULE_COLORS.get(_current_module, TEAL)
    rect(slide, 0.0, 0.0, 13.333, 1.42, NAVY)
    rect(slide, 0.0, 1.42, 13.333, 0.07, accent)
    # accent tab
    rect(slide, 0.55, 0.42, 0.12, 0.62, accent)
    tb, tf = textbox(slide, 0.85, 0.30, 11.8, 0.95, MSO_ANCHOR.MIDDLE)
    para(tf, kicker.upper(), HEAD_FONT, 12, accent, True, first=True, space_after=2)
    para(tf, title, TITLE_FONT, 26, WHITE, True, space_after=0, line_spacing=1.0)


# ---------------------------------------------------------------------------
# Slide templates
# ---------------------------------------------------------------------------
def slide_basic(kicker, title, builder, note, accent=None, dark_footer=False):
    """Create a standard content slide with header+footer; builder fills body."""
    global _page
    _page += 1
    s = add_slide()
    set_bg(s, WHITE)
    header(s, kicker, title, accent)
    builder(s)
    footer(s)
    notes(s, note)
    return s


def title_slide(title, subtitle, presenter, note):
    global _page
    _page += 1
    s = add_slide()
    set_bg(s, NAVY)
    # decorative band
    rect(s, 0, 0, 13.333, 0.55, TEAL)
    rect(s, 0, 6.95, 13.333, 0.55, AMBER)
    rect(s, 0.9, 2.0, 0.16, 3.1, TEAL)
    tb, tf = textbox(s, 1.25, 1.55, 11.0, 0.6)
    para(tf, "PROFESSIONAL TRAINING  ·  4-HOUR MASTERCLASS", HEAD_FONT, 14, AMBER, True,
         first=True)
    tb, tf = textbox(s, 1.25, 2.05, 11.2, 3.1, MSO_ANCHOR.TOP)
    para(tf, title, TITLE_FONT, 44, WHITE, True, first=True, line_spacing=1.02, space_after=14)
    para(tf, subtitle, HEAD_FONT, 21, LIGHT, False, line_spacing=1.1)
    tb, tf = textbox(s, 1.25, 5.55, 11.0, 1.1)
    para(tf, presenter, HEAD_FONT, 15, WHITE, True, first=True, space_after=2)
    para(tf, "A comprehensive analysis for academic & industry stakeholders",
         BODY_FONT, 13, LIGHT, italic=True)
    notes(s, note)
    return s


def divider_slide(number, title, summary, agenda_items, note, accent):
    global _page, _current_module
    _page += 1
    s = add_slide()
    set_bg(s, NAVY)
    rect(s, 0, 0, 4.6, 7.5, DARKP)
    rect(s, 4.6, 0, 0.08, 7.5, accent)
    # big number
    tb, tf = textbox(s, 0.6, 2.1, 3.6, 2.4)
    para(tf, number, TITLE_FONT, 120, accent, True, first=True, line_spacing=0.9)
    tb, tf = textbox(s, 0.6, 5.0, 3.6, 1.3)
    para(tf, "MODULE", HEAD_FONT, 18, LIGHT, True, first=True, space_after=0)
    # right content
    tb, tf = textbox(s, 5.2, 1.7, 7.4, 1.7)
    para(tf, title, TITLE_FONT, 34, WHITE, True, first=True, line_spacing=1.02, space_after=10)
    para(tf, summary, HEAD_FONT, 16, LIGHT, italic=True, line_spacing=1.12)
    tb, tf = textbox(s, 5.2, 4.25, 7.4, 2.7)
    para(tf, "IN THIS MODULE", HEAD_FONT, 12, accent, True, first=True, space_after=8)
    for it in agenda_items:
        bullet(tf, it, 15, LIGHT, marker="▸", marker_color=accent, space_after=7)
    notes(s, note)
    return s


def agenda_slide(rows, note):
    """rows: list of (time, module, topic, accent)"""
    global _page
    _page += 1
    s = add_slide()
    set_bg(s, WHITE)
    header(s, "Session Roadmap", "Agenda — A 4-Hour Journey (with 2 breaks)")
    y = 1.75
    col_x = [0.55, 6.95]
    half = (len(rows) + 1) // 2
    for i, (time, mod, topic, acc) in enumerate(rows):
        col = 0 if i < half else 1
        row = i if i < half else i - half
        x = col_x[col]
        yy = y + row * 0.92
        rect(s, x, yy, 5.95, 0.78, LIGHT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        rect(s, x, yy, 0.14, 0.78, acc, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        tb, tf = textbox(s, x + 0.32, yy + 0.07, 1.7, 0.64, MSO_ANCHOR.MIDDLE)
        para(tf, time, TITLE_FONT, 13, NAVY, True, first=True, space_after=0)
        tb, tf = textbox(s, x + 1.85, yy + 0.06, 4.0, 0.66, MSO_ANCHOR.MIDDLE)
        para(tf, mod, HEAD_FONT, 9, acc, True, first=True, space_after=1)
        para(tf, topic, BODY_FONT, 12.5, INK, True, space_after=0, line_spacing=0.98)
    footer(s)
    notes(s, note)
    return s


def content_slide(kicker, title, intro, blocks, note, accent=None, two_col=True):
    """blocks: list of (heading, [bullets]) ; rendered in two columns by default."""
    def build(s):
        top = 1.72
        if intro:
            tb, tf = textbox(s, 0.55, top, 12.2, 0.7)
            para(tf, intro, HEAD_FONT, 15, SLATE, italic=True, first=True, line_spacing=1.05)
            top += 0.72
        if two_col and len(blocks) > 1:
            mid = (len(blocks) + 1) // 2
            cols = [(0.55, blocks[:mid]), (6.95, blocks[mid:])]
        else:
            cols = [(0.55, blocks)]
        for x, blk in cols:
            tb, tf = textbox(s, x, top, 5.95 if two_col else 12.2, 5.2)
            firstp = True
            for heading, items in blk:
                if heading:
                    para(tf, heading, TITLE_FONT, 16.5, NAVY, True,
                         first=firstp, space_after=5, space_before=0 if firstp else 8)
                    firstp = False
                for it in items:
                    lvl = 0
                    txt = it
                    if isinstance(it, tuple):
                        lvl, txt = it
                    bullet(tf, txt, 14 if lvl else 14.5, INK,
                           first=firstp, level=lvl,
                           marker="–" if lvl else "•",
                           marker_color=accent or TEAL, space_after=6)
                    firstp = False
    slide_basic(kicker, title, build, note, accent)


def chart_slide(kicker, title, image, bullets, note, accent=None, caption=None):
    def build(s):
        # left text, right chart
        tb, tf = textbox(s, 0.55, 1.85, 5.5, 5.0)
        firstp = True
        for b in bullets:
            if isinstance(b, tuple) and b[0] == "h":
                para(tf, b[1], TITLE_FONT, 16.5, NAVY, True, first=firstp,
                     space_after=6, space_before=0 if firstp else 10)
            else:
                bullet(tf, b, 14.5, INK, first=firstp, marker_color=accent or TEAL,
                       space_after=8)
            firstp = False
        img = os.path.join(CHARTS, image)
        fit_picture(s, img, 6.35, 1.7, 6.6, 4.75)
        if caption:
            tb, tf = textbox(s, 6.35, 6.6, 6.6, 0.4)
            para(tf, caption, BODY_FONT, 10.5, SLATE, italic=True, first=True,
                 align=PP_ALIGN.CENTER, space_after=0)
    slide_basic(kicker, title, build, note, accent)


def big_chart_slide(kicker, title, image, note, accent=None, caption=None):
    def build(s):
        img = os.path.join(CHARTS, image)
        cap_h = 0.45 if caption else 0.0
        fit_picture(s, img, 1.0, 1.65, 11.33, 4.95 - cap_h)
        if caption:
            tb, tf = textbox(s, 1.0, 6.68, 11.33, 0.4)
            para(tf, caption, BODY_FONT, 11, SLATE, italic=True, first=True,
                 align=PP_ALIGN.CENTER, space_after=0)
    slide_basic(kicker, title, build, note, accent)


def table_slide(kicker, title, headers, data, note, accent=None, intro=None,
                col_widths=None):
    def build(s):
        top = 1.75
        if intro:
            tb, tf = textbox(s, 0.55, top, 12.2, 0.65)
            para(tf, intro, HEAD_FONT, 14.5, SLATE, italic=True, first=True, line_spacing=1.05)
            top += 0.62
        rows = len(data) + 1
        cols = len(headers)
        gtbl = s.shapes.add_table(rows, cols, Inches(0.55), Inches(top),
                                  Inches(12.23), Inches(0.5 + 0.52 * len(data)))
        tbl = gtbl.table
        if col_widths:
            for i, w in enumerate(col_widths):
                tbl.columns[i].width = Inches(w)
        # disable banding style by setting first row only
        for j, h in enumerate(headers):
            c = tbl.cell(0, j)
            c.fill.solid(); c.fill.fore_color.rgb = NAVY
            tfh = c.text_frame; tfh.word_wrap = True
            p = tfh.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
            set_run(p.add_run(), h, TITLE_FONT, 13, WHITE, True)
            c.margin_left = Inches(0.1); c.margin_top = Inches(0.04); c.margin_bottom = Inches(0.04)
        for i, row in enumerate(data, start=1):
            for j, val in enumerate(row):
                c = tbl.cell(i, j)
                c.fill.solid()
                c.fill.fore_color.rgb = LIGHT if i % 2 else WHITE
                tfh = c.text_frame; tfh.word_wrap = True
                p = tfh.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
                bold = (j == 0)
                set_run(p.add_run(), val, BODY_FONT, 12.5,
                        NAVY if bold else INK, bold)
                c.margin_left = Inches(0.1); c.margin_top = Inches(0.03); c.margin_bottom = Inches(0.03)
    slide_basic(kicker, title, build, note, accent)


def stat_slide(kicker, title, stats, note, accent=None, source=None):
    """stats: list of (big, label). Up to 4 across."""
    def build(s):
        n = len(stats)
        gap = 0.4
        total_w = 12.23
        card_w = (total_w - gap * (n - 1)) / n
        x = 0.55
        y = 2.5
        for big, label in stats:
            rect(s, x, y, card_w, 2.2, LIGHT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
            rect(s, x, y, card_w, 0.16, accent or TEAL, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
            tb, tf = textbox(s, x + 0.15, y + 0.42, card_w - 0.3, 1.0, MSO_ANCHOR.MIDDLE)
            para(tf, big, TITLE_FONT, 40, NAVY, True, first=True, align=PP_ALIGN.CENTER,
                 space_after=0, line_spacing=0.95)
            tb, tf = textbox(s, x + 0.15, y + 1.45, card_w - 0.3, 0.7, MSO_ANCHOR.TOP)
            para(tf, label, BODY_FONT, 13, SLATE, True, first=True, align=PP_ALIGN.CENTER,
                 line_spacing=1.0, space_after=0)
            x += card_w + gap
        if source:
            tb, tf = textbox(s, 0.55, 5.1, 12.2, 0.4)
            para(tf, source, BODY_FONT, 11, SLATE, italic=True, first=True, space_after=0)
    slide_basic(kicker, title, build, note, accent)


def quote_slide(text, attribution, note, accent=TEAL):
    global _page
    _page += 1
    s = add_slide()
    set_bg(s, NAVY)
    rect(s, 0.9, 1.6, 0.18, 4.0, accent)
    tb, tf = textbox(s, 1.4, 1.9, 10.6, 3.6, MSO_ANCHOR.MIDDLE)
    para(tf, "\u201C", TITLE_FONT, 64, accent, True, first=True, space_after=0)
    para(tf, text, TITLE_FONT, 28, WHITE, True, line_spacing=1.12, space_after=14)
    para(tf, attribution, HEAD_FONT, 16, AMBER, italic=True)
    footer(s, dark=True)
    notes(s, note)
    return s


def interactive_slide(kind, title, prompt, items, note, accent=AMBER):
    def build(s):
        rect(s, 0.55, 1.75, 12.23, 0.9, accent, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        tb, tf = textbox(s, 0.85, 1.85, 11.6, 0.72, MSO_ANCHOR.MIDDLE)
        para(tf, prompt, TITLE_FONT, 18, NAVY, True, first=True, line_spacing=1.0)
        tb, tf = textbox(s, 0.7, 3.0, 12.0, 3.6)
        firstp = True
        for it in items:
            bullet(tf, it, 16, INK, first=firstp, marker="▶", marker_color=accent,
                   space_after=12)
            firstp = False
    icon = {"POLL": "Live Poll", "DISCUSS": "Pair & Share", "ACTIVITY": "Hands-On Activity",
            "REFLECT": "Reflection", "BREAKOUT": "Breakout Groups"}.get(kind, "Interactive")
    slide_basic(f"Interactive · {icon}", title, build, note, accent)


def break_slide(title, subtitle, note):
    global _page
    _page += 1
    s = add_slide()
    set_bg(s, TEAL)
    rect(s, 0, 3.1, 13.333, 1.4, NAVY)
    tb, tf = textbox(s, 0.8, 3.2, 11.7, 1.2, MSO_ANCHOR.MIDDLE)
    para(tf, title, TITLE_FONT, 46, WHITE, True, first=True, align=PP_ALIGN.CENTER,
         space_after=0)
    tb, tf = textbox(s, 0.8, 4.7, 11.7, 0.8)
    para(tf, subtitle, HEAD_FONT, 20, WHITE, italic=True, first=True, align=PP_ALIGN.CENTER)
    notes(s, note)
    return s


def summary_slide(kicker, title, takeaways, note, accent=None):
    def build(s):
        tb, tf = textbox(s, 0.55, 1.8, 12.2, 0.6)
        para(tf, "Key takeaways before we move on:", HEAD_FONT, 15, SLATE, italic=True,
             first=True)
        y = 2.45
        for i, t in enumerate(takeaways, 1):
            rect(s, 0.55, y, 12.23, 0.82, LIGHT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
            rect(s, 0.55, y, 0.7, 0.82, accent or TEAL, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
            tb, tf = textbox(s, 0.55, y, 0.7, 0.82, MSO_ANCHOR.MIDDLE)
            para(tf, str(i), TITLE_FONT, 22, WHITE, True, first=True, align=PP_ALIGN.CENTER,
                 space_after=0)
            tb, tf = textbox(s, 1.45, y + 0.06, 11.2, 0.72, MSO_ANCHOR.MIDDLE)
            para(tf, t, BODY_FONT, 14.5, INK, first=True, line_spacing=1.0, space_after=0)
            y += 0.94
    slide_basic(kicker, title, build, note, accent)


def closing_slide(title, lines, note):
    global _page
    _page += 1
    s = add_slide()
    set_bg(s, NAVY)
    rect(s, 0, 0, 13.333, 0.55, TEAL)
    rect(s, 0, 6.95, 13.333, 0.55, AMBER)
    tb, tf = textbox(s, 1.0, 2.4, 11.3, 3.0, MSO_ANCHOR.TOP)
    para(tf, title, TITLE_FONT, 48, WHITE, True, first=True, space_after=18)
    for ln in lines:
        para(tf, ln, HEAD_FONT, 18, LIGHT, line_spacing=1.2, space_after=6)
    notes(s, note)
    return s


def set_module(m):
    global _current_module
    _current_module = m


# ===========================================================================
#  CONTENT
# ===========================================================================

# ---- 0. OPENING ----------------------------------------------------------
set_module("OPENING")

title_slide(
    "The Convergence of AI, Telecom & IoT in Education Systems",
    "From Industry 4.0 to 5.0 — building personalized, inclusive and sustainable learning ecosystems",
    "A 4-Hour Professional Training & Lecture  ·  Academic & Industry Stakeholders",
    """WELCOME (slide 1 of the day). Open with energy. 
Greet the room: educators, technologists, policymakers, industry leaders — all united by the digital transformation of education.
Storytelling hook: 'Fifteen years ago a classroom had a projector. Today the building itself can sense, think, and adapt. By the end of today you'll understand the three forces making that possible — and how to lead them responsibly.'
Set expectations: 4 hours, 7 modules, 2 breaks, lots of interaction. Tell them this is a 'no wrong questions' room.
Logistics: Wi-Fi, restrooms, materials/handouts, where to find the slide deck afterwards.
Timing: ~2 minutes here. Don't rush — first impressions set the tone for 4 hours.""")

slide_basic("About this session", "Why we are here today",
    lambda s: (
        (lambda tf: [
            para(tf, "Education is being reshaped by three converging forces working as one system:", HEAD_FONT, 17, SLATE, italic=True, first=True, space_after=14),
            bullet(tf, "Artificial Intelligence — adaptive learning, automation and data-driven insight.", 16, INK, marker_color=TEAL),
            bullet(tf, "Telecommunications — the high-speed, low-latency 5G/6G backbone that makes real-time, scalable applications possible.", 16, INK, marker_color=AMBER),
            bullet(tf, "Internet of Things — sensors and devices that turn campuses into intelligent, responsive environments.", 16, INK, marker_color=GREEN),
            para(tf, "This is not a technology upgrade. It is a paradigm shift toward Education 5.0 — human-centric, inclusive and sustainable.", HEAD_FONT, 16, NAVY, True, space_before=14, line_spacing=1.1),
        ])(textbox(s, 0.7, 1.95, 12.0, 4.8)[1])
    ),
    """Frame the day in plain language. Emphasize the word CONVERGENCE: the magic is not any single technology, it is the three working together.
Analogy: AI is the brain, Telecom is the nervous system, IoT is the senses. Remove any one and the 'organism' fails.
Reassure mixed-skill audiences: 'We will go deep, but we always come back to the human purpose — better learning for more people.'
~2 minutes.""")

slide_basic("Learning outcomes", "What you will be able to do by 12:00",
    lambda s: (
        (lambda tf: [
            bullet(tf, "Explain the AI–Telecom–IoT convergence and the Industry 4.0 → 5.0 shift to any stakeholder.", 15.5, INK, first=True, marker_color=TEAL),
            bullet(tf, "Evaluate enabling infrastructure: 5G, private 5G/Open RAN, edge/MEC and cloud.", 15.5, INK, marker_color=TEAL),
            bullet(tf, "Identify high-value IoT and learning-analytics use cases for smart campuses.", 15.5, INK, marker_color=TEAL),
            bullet(tf, "Map the future-ready skills agenda and the academia–industry bridge.", 15.5, INK, marker_color=TEAL),
            bullet(tf, "Apply human-centric and ethical AI principles to protect well-being and equity.", 15.5, INK, marker_color=TEAL),
            bullet(tf, "Align programs with sustainability goals (SDGs) and data-protection law (DPDPA, GDPR, FERPA).", 15.5, INK, marker_color=TEAL),
            bullet(tf, "Leave with a draft action plan and KPIs you can take back to your institution.", 15.5, NAVY, bold=True, marker_color=AMBER),
        ])(textbox(s, 0.7, 1.95, 12.0, 4.9)[1])
    ),
    """Read outcomes as promises, not a list. Tell participants to pick the 2-3 outcomes that matter most to them and hold you accountable.
Tie to roles: a policymaker cares about #6, a CTO about #2, a dean about #4 and #7.
Mention the take-home action plan early — it motivates engagement throughout.
~2 minutes.""")

agenda_slide([
    ("0:00–0:20", "OPENING", "Welcome, objectives & icebreaker", TEAL),
    ("0:20–0:55", "MODULE 1", "Foundations & the 4.0 → 5.0 shift", TEAL),
    ("0:55–1:35", "MODULE 2", "AI-driven telecom ecosystems", AMBER),
    ("1:35–1:45", "BREAK", "Coffee & networking", SLATE),
    ("1:45–2:25", "MODULE 3", "IoT & smart education systems", GREEN),
    ("2:25–3:00", "MODULE 4", "Workforce transformation & skills", CORAL),
    ("3:00–3:10", "BREAK", "Stretch & reflect", SLATE),
    ("3:10–3:35", "MODULE 5", "Well-being & human-centric AI", TEAL),
    ("3:35–3:55", "MODULE 6", "Sustainability & digital inclusion", GREEN),
    ("3:55–4:00", "MODULE 7", "Future trends + Q&A & action plan", AMBER),
],
    """Walk the map left-to-right, top-to-bottom. Point out the two breaks so people can plan.
Note the rhythm: ~35–40 min teaching blocks, each closing with a summary and an interactive moment. This pacing prevents cognitive overload across 4 hours.
Tell them modules build on each other: infrastructure (1-2) → applications (3) → people (4-5) → responsibility & future (6-7).
~2 minutes.""")

slide_basic("How we'll work together", "Engagement ground rules for the next 4 hours",
    lambda s: (
        (lambda tf: [
            para(tf, "A 4-hour session only works if it's a conversation, not a monologue.", HEAD_FONT, 16, SLATE, italic=True, first=True, space_after=14),
            bullet(tf, "Live polls — quick pulse checks; answer honestly, there are no wrong answers.", 15.5, INK, marker="▶", marker_color=AMBER),
            bullet(tf, "Pair & share — turn to a neighbour for 60–90 seconds to compare experiences.", 15.5, INK, marker="▶", marker_color=AMBER),
            bullet(tf, "Breakout groups — deeper dives on XR, AI literacy, green campus and governance.", 15.5, INK, marker="▶", marker_color=AMBER),
            bullet(tf, "Parking lot — we capture off-topic questions and return to them in the Q&A.", 15.5, INK, marker="▶", marker_color=AMBER),
            bullet(tf, "Action plan — keep a running note of ideas you can use on Monday morning.", 15.5, NAVY, bold=True, marker="▶", marker_color=TEAL),
        ])(textbox(s, 0.7, 1.95, 12.0, 4.8)[1])
    ),
    """Set the interaction contract. Tell them participation is expected and safe.
Point at a physical or virtual 'parking lot' (flip chart / shared doc) where stray questions go.
If virtual/hybrid: explain breakout rooms and the shared whiteboard now, not later.
~1.5 minutes.""")

interactive_slide("POLL", "Icebreaker: Where is your institution today?",
    "Raise your hand / vote in the poll — which best describes your organisation's use of AI, IoT or smart-campus tech?",
    [
        "Exploring — curious, mostly manual, a few pilots being discussed.",
        "Piloting — one or two live projects, not yet integrated.",
        "Scaling — embedded in several workflows, measuring outcomes.",
        "Leading — institution-wide strategy with governance and KPIs.",
    ],
    """Run the live poll (Mentimeter/Slido/show of hands). Capture the rough distribution out loud.
Storytelling: most rooms cluster in 'Exploring/Piloting'. Reassure them — globally, ~88% of organizations use AI somewhere but only ~33% have scaled and ~39% report bottom-line impact (McKinsey 2025). So the room is normal; the opportunity is in crossing that gap.
Promise: 'By module 8 you'll know what separates the scalers from the explorers.'
~3 minutes including discussion.""")


# ---- MODULE 1: Foundations ------------------------------------------------
set_module("MODULE 1")

divider_slide("1", "Foundations & Context Setting",
    "Why education systems must evolve — and what 'convergence' really means.",
    ["The AI + Telecom + IoT convergence defined",
     "Industry 4.0 → Education 5.0 shift",
     "Global & Indian policy context",
     "Market momentum and the adoption-value gap"],
    """This is the conceptual anchor for the whole day. Keep it inspiring and big-picture; resist diving into tech detail (that's modules 2-3).
Timebox ~30-35 minutes for the module. ~30 seconds on this divider.""",
    TEAL)

big_chart_slide("The big idea", "Convergence is more than the sum of its parts",
    "convergence.png",
    """Use the Venn diagram to make convergence tangible. Walk each circle:
AI = adaptive learning, automation, data-driven insight. Telecom = the low-latency backbone (5G/6G). IoT = sensors/devices turning campuses into responsive ecosystems.
The intersection = Education 5.0: real-time analytics, immersive XR learning, distributed AI at the campus edge.
Key line: 'Any one alone is incremental. Together they are transformational.'
~2 minutes.""",
    accent=TEAL,
    caption="AI (brain) + Telecom (nervous system) + IoT (senses) = an intelligent, responsive learning ecosystem.")

content_slide("Executive summary", "Seven findings that frame today",
    "The source analysis distilled the convergence into seven evidence-based findings.",
    [
        ("Infrastructure & operations", [
            "Telecom is evolving from connectivity to intelligent, self-healing networks.",
            "IoT smart campuses become data-rich, adaptive environments.",
            "Cloud + 5G + edge enable real-time, scalable, secure services.",
        ]),
        ("People, ethics & sustainability", [
            "Workforce shift: rote learning → skills, AI literacy, digital thinking.",
            "Human-centric AI protects well-being and augments (not replaces) people.",
            "Green telecom + inclusive platforms align with the SDGs.",
            "Policy & security (DPDPA, GDPR, FERPA) are evolving fast.",
        ]),
    ],
    """This is the 'menu' for the day — each finding becomes a module. Read them quickly; tell the audience which module covers each.
Emphasize the dual nature: the left column is technology, the right column is humanity & governance. The thesis of the whole report is that you must do BOTH.
~2.5 minutes.""",
    accent=TEAL)

content_slide("Why now", "Four macro-forces making this urgent", None,
    [
        ("Demand-side pressure", [
            "Skills half-life is shrinking; employers need adaptable, AI-literate graduates.",
            "Learners expect personalized, on-demand, mobile-first experiences.",
            "Post-pandemic normalization of hybrid and remote learning.",
        ]),
        ("Supply-side enablers", [
            "5G/6G, edge computing and cheap sensors are now mainstream.",
            "Generative & agentic AI crossed into everyday usability after 2023.",
            "National policies (e.g., India's NEP 2020) actively fund digital inclusion.",
        ]),
    ],
    """Explain WHY this convergence is happening now and not five years ago. Two sides of a scissors: demand (learners & employers) and supply (mature, affordable tech).
Concrete figure: enterprise generative-AI spend hit ~$37B in 2025, up 3.2x year-on-year — the fastest-penetrating enterprise software category on record. Education is riding that same wave.
~2.5 minutes.""",
    accent=TEAL)

content_slide("The paradigm shift", "Industry 4.0 → Education 5.0",
    "Education 5.0 moves the goal from automation & efficiency to human-centric, inclusive, sustainable learning.",
    [
        ("Industry / Education 4.0", [
            "Automation, efficiency, standardization.",
            "Technology-centered; one-size-fits-many.",
            "Output: throughput and scale.",
        ]),
        ("Education 5.0", [
            "Personalized, flexible learning to individual needs.",
            "Holistic — cognitive, emotional & social growth.",
            "Agility & adaptability for an interconnected world.",
            "Output: human flourishing + resilience.",
        ]),
    ],
    """This is the philosophical heart of Module 1. Draw the contrast clearly: 4.0 asked 'how do we automate?'; 5.0 asks 'how do we help humans thrive alongside automation?'
Storytelling cue: factory metaphor → 4.0 made the factory faster; 5.0 puts the craftsperson back at the centre with smart tools.
Stress: technology is a MEANS, not the end. This theme returns in Module 5.
~3 minutes.""",
    accent=TEAL)

content_slide("Global context", "Who is pioneering — and what we can learn",
    "Several systems show what 'good' looks like; the patterns are transferable.",
    [
        ("Global pioneers", [
            "Singapore — national EdTech masterplan, AI-enabled adaptive learning.",
            "Finland — teacher autonomy + phenomenon-based, tech-supported learning.",
            "South Korea — AI digital textbooks and high-bandwidth classrooms.",
        ]),
        ("India at scale", [
            "NEP 2020 — holistic, multidisciplinary, skill-based reform.",
            "PM e-VIDYA — multi-mode digital education (TV, radio, DIKSHA).",
            "DIKSHA — national platform; multilingual, accessible content.",
        ]),
    ],
    """Use this to show the convergence is global but locally shaped. Pioneers prove feasibility; India proves scale (hundreds of millions of learners).
Caution against copy-paste: Finland's model relies on highly trained, trusted teachers; transplanting tools without that context fails. Context matters.
Invite the room: 'Which of these resonates with your context?' (quick hands).
~3 minutes.""",
    accent=TEAL)

big_chart_slide("Market momentum", "AI in education is compounding fast",
    "market_growth.png",
    """Use the chart to convey momentum without over-claiming. AI-in-education is growing at roughly 40% CAGR (illustrative, multiple analyst ranges).
Context figure: total global AI spending is projected at ~$2.59 trillion in 2026 (Gartner), growing ~47% YoY; education captures a small but fast-growing slice.
Caution: big numbers create FOMO; remind them spend ≠ value (next slide).
~2 minutes.""",
    accent=TEAL,
    caption="Illustrative trajectory; analyst CAGR estimates for AI-in-education cluster around 30–45%.")

chart_slide("Reality check", "Adoption is easy; value is hard",
    "adoption_gap.png",
    [
        ("h", "The adoption–value gap"),
        "88% of organizations now use AI in at least one function (up from 55% in 2023).",
        "Yet only ~33% have scaled it organization-wide…",
        "…and only ~39% report any measurable bottom-line (EBIT) impact.",
        "Winners redesign workflows; laggards bolt AI onto old processes.",
    ],
    """This is the most important slide in Module 1 for credibility. It inoculates against hype.
Tell the story: technology access is now commoditized — everyone has the same models and tools. The differentiator is STRATEGY and workflow redesign, not the tech itself.
For education: the institutions that win won't be those that buy the most tools, but those that re-think pedagogy, governance and incentives around them.
Source: McKinsey State of AI 2025 (n≈1,993, 105 countries).
~3 minutes.""",
    accent=TEAL,
    caption="Source: McKinsey, The State of AI 2025.")

interactive_slide("DISCUSS", "Pair & share (90 seconds)",
    "Turn to a neighbour: what is ONE process at your institution that feels stuck in 'Education 4.0' thinking?",
    [
        "Describe the process in one sentence.",
        "Why does it persist — habit, policy, budget, or fear?",
        "We'll take 3–4 examples from the room.",
    ],
    """Run a tight 90-second pair-share, then harvest 3-4 answers. Common ones: manual attendance, paper exams, fixed timetables, one-size-fits-all lectures.
Write the answers on the parking lot; you'll callback to several of these in Modules 3-5.
Keep energy high; cut it off cleanly at time.
~3 minutes.""")

summary_slide("Module 1 recap", "Foundations — what to remember",
    [
        "Convergence (AI+Telecom+IoT) is a paradigm shift, not a tech upgrade.",
        "Education 5.0 re-centres technology on human flourishing, inclusion and sustainability.",
        "The shift is global but must be adapted to local context and policy.",
        "Adoption is near-universal; value comes from workflow redesign, not tools alone.",
    ],
    """Recap crisply, then transition: 'We've made the case for WHY. Modules 2 and 3 cover the HOW — the infrastructure and the applications. Let's start with the nervous system: the network.'
~1.5 minutes.""",
    accent=TEAL)


# ---- MODULE 2: AI-driven Telecom -----------------------------------------
set_module("MODULE 2")

divider_slide("2", "AI-Driven Telecom Ecosystems",
    "The network is the nervous system of smart education — and it has become intelligent.",
    ["Connectivity → intelligence (AI-native networks)",
     "AI in operations: automation, prediction, OSS/BSS",
     "Real-world telco transformations",
     "Cloud, 5G slicing & edge (MEC)"],
    """Module 2 (~40 min). This is the most technical module — keep anchoring back to education outcomes so non-technical folks stay engaged.
~30 seconds here.""",
    AMBER)

content_slide("Evolution", "From basic connectivity to the digital nervous system",
    "Telecom has moved from 'pipes' to an intelligent, programmable platform.",
    [
        ("Three defining shifts", [
            "AI-native networks — self-optimizing, intent-driven, predictive maintenance.",
            "Multicloud agility — rapid deployment, scaling and monetization.",
            "Open architectures — Open RAN (O-RAN) & software-defined orchestration.",
        ]),
        ("Why it matters for education", [
            "Real-time, scalable, secure delivery of learning services.",
            "Campus autonomy and tailored applications via private networks.",
            "Foundation for XR labs, IoT density and edge AI inference.",
        ]),
    ],
    """Define 'AI-native' simply: the network configures, heals and optimizes itself, guided by high-level intent ('keep the XR lab under 10ms') rather than manual config.
Open RAN analogy: like moving from a single locked vendor 'appliance' to interchangeable, software-defined building blocks — more innovation, better economics.
Always bring it back: why should a dean care? Because reliability and latency directly affect whether an immersive lecture works or buffers.
~3 minutes.""",
    accent=AMBER)

table_slide("Comparison", "Telecom technologies at a glance",
    ["Feature", "4G LTE", "5G", "Wi-Fi 6/6E", "Private 5G / O-RAN"],
    [
        ["Latency", "~55 ms", "<10 ms", "Variable (high)", "<10 ms (tunable)"],
        ["Bandwidth", "Up to 20 MHz", "Up to 400 MHz", "High (local)", "Dedicated slices"],
        ["Mobility", "High", "Very high", "Low (fixed)", "High (campus)"],
        ["Coverage", "Wide", "Wide/variable", "Local (10–30 m)", "Customizable"],
        ["Security", "Strong", "Enhanced", "WPA3 (variable)", "Enterprise-grade"],
        ["Best for", "Mobile data", "XR, IoT, AI", "Classrooms, labs", "Smart campuses"],
    ],
    """Don't read every cell. Highlight the two rows that matter for education: LATENCY and SECURITY.
Key insight: private 5G/Open RAN combines 5G performance with campus-grade control, data residency and customizable 'slices' — ideal for universities that need both performance and privacy.
Tee up the next slide: 'Latency isn't an abstract number — watch what it unlocks.'
~3 minutes.""",
    accent=AMBER,
    intro="5G and private 5G/Open RAN are uniquely suited to modern campuses: ultra-low latency, high device density, secure & customizable.",
    col_widths=[1.9, 2.0, 2.0, 2.3, 2.6])

big_chart_slide("Why latency matters", "Lower latency unlocks real-time & immersive learning",
    "latency.png",
    """Make latency visceral. Below ~20ms, interaction feels instant; above ~50ms, VR causes motion sickness and remote labs feel laggy.
Examples: a surgical-training VR module, a robotics tele-lab, or a real-time language tutor all collapse without sub-10ms.
Tie to the table: this is why 5G/private 5G is the enabler, not just 'faster internet.'
~2 minutes.""",
    accent=AMBER,
    caption="Private 5G/Open RAN delivers tunable sub-10ms latency for campus XR, robotics and AI inference.")

content_slide("AI in operations", "How AI runs the modern network",
    "AI is transforming both the network (OSS) and the business (BSS) sides of telecom.",
    [
        ("Operational (OSS)", [
            "Network optimization — real-time bandwidth, routing & resource allocation.",
            "Predictive maintenance — forecast failures, act before downtime.",
            "Anomaly & fraud detection — protect data and revenue.",
        ]),
        ("Business (BSS)", [
            "Automated billing & customer service (chatbots, self-service).",
            "Churn prediction & personalized service plans.",
            "Faster issue resolution → higher satisfaction & retention.",
        ]),
    ],
    """Define OSS vs BSS in one breath: OSS = running the network; BSS = running the business (billing, customers).
The education link: reliable OSS/BSS is what lets a telco or campus offer dependable, scalable 'education-as-a-service.'
Concrete: predictive maintenance shifts ops from reactive firefighting to proactive prevention — the same principle you'll see in IoT campus management in Module 3.
~3 minutes.""",
    accent=AMBER)

chart_slide("Proof points", "AI in telecom delivers measurable ROI",
    "telecom_roi.png",
    [
        ("h", "Real operators, real savings"),
        "AT&T — 15–20% reduction in network operating costs via real-time AI optimization.",
        "Vodafone Germany — 25–40% fewer manual operational tasks through AI planning.",
        "TELUS (Canada) — ~$15M opex saved via AI-powered predictive maintenance.",
        "Lesson: ROI is concrete and repeatable — not science fiction.",
    ],
    """These three data points are your credibility anchors for the module. Say them slowly; they're memorable.
Frame: 'If a global telco saves 15-20% on opex with AI, what could a university save on its network, energy and admin?' — foreshadows the 40% campus energy and 62% admin-time figures coming later.
~2.5 minutes.""",
    accent=AMBER,
    caption="Figures from operator case studies cited in the source analysis.")

content_slide("Case studies", "Transformation in the wild",
    "From telco reinvention to campus-scale testbeds.",
    [
        ("Operators & R&D", [
            "SK Telecom — repositioned as an 'AI-first' company across network, service & new revenue.",
            "India 5G Lab — IITs + industry + startups; AI/ML, IoT, robotics, AR/VR.",
        ]),
        ("Campus innovation", [
            "Campus5G (Univ. of Edinburgh) — campus-wide, O-RAN-compliant private 5G testbed.",
            "Enables live research & innovation in smart education.",
            "Drivers: partnerships among telcos, universities, hyperscalers & edtech.",
        ]),
    ],
    """Tell each as a mini-story. SK Telecom = a telco becoming a tech company. Campus5G = a university becoming its own network operator (autonomy + privacy). India 5G Lab = the academia-industry bridge in action (callback in Module 4).
Key takeaway: progress comes from PARTNERSHIPS, not solo heroics — telco + university + cloud + edtech.
~3 minutes.""",
    accent=AMBER)

content_slide("Cloud + edge", "AWS/OCI + 5G: the backbone of smart ecosystems",
    "Cloud and edge bring compute to where learning happens.",
    [
        ("Edge & cloud building blocks", [
            "AWS Wavelength / OCI MEC — compute & storage at the network edge.",
            "Ultra-low latency for XR labs, real-time analytics, AI inference.",
            "5G network slicing — dedicated resources guaranteeing QoS & security.",
        ]),
        ("Why edge over pure cloud", [
            "Faster response (data doesn't round-trip to a distant data centre).",
            "Sensitive student data can stay on-premises (privacy & compliance).",
            "Resilience — local services survive WAN outages.",
        ]),
    ],
    """Explain MEC (Multi-access Edge Computing) simply: 'a mini data-centre at the edge of the campus network.' Latency + privacy are the twin wins.
Slicing analogy: one physical network carved into virtual 'lanes' — a guaranteed lane for the exam platform, another for the XR lab, isolated and secure.
Compliance hook: keeping data local helps satisfy DPDPA/GDPR/FERPA (Module 6 callback).
~3 minutes.""",
    accent=AMBER)

summary_slide("Module 2 recap", "AI-driven telecom — what to remember",
    [
        "Networks are now intelligent, self-optimizing and programmable (AI-native, Open RAN).",
        "AI in OSS/BSS delivers proven ROI: 15–40% efficiency gains, multi-million opex savings.",
        "Private 5G + edge/MEC give campuses performance, autonomy and data privacy.",
        "The pattern that works: cross-sector partnerships, not solo deployments.",
    ],
    """Recap, then transition to Module 3 after the break: 'We've built the nervous system. After coffee, we wire up the senses — IoT and the smart campus.'
~1.5 minutes, then go to the break slide.""",
    accent=AMBER)

break_slide("Break  ·  10 minutes",
    "Grab a coffee, network — back at the top of the hour for Smart Education Systems.",
    """BREAK 1. Be explicit about return time (point at the clock). 
If hybrid, keep the room open and post the return time in chat. Use the break to check polls/tech for Module 3.
Optional: leave the icebreaker poll results on screen as people return.""")


# ---- MODULE 3: IoT & Smart Education -------------------------------------
set_module("MODULE 3")

divider_slide("3", "IoT & Smart Education Systems",
    "Turning campuses and classrooms into data-rich, adaptive, responsive environments.",
    ["Smart campuses & connected classrooms",
     "Use cases: attendance, smart labs, remote learning",
     "Learning-analytics dashboards",
     "Telecom + IoT integration & security"],
    """Module 3 (~40 min). This is the most tangible module — lots of relatable examples. Great place to re-energize after the break with concrete demos/photos.
~30 seconds.""",
    GREEN)

content_slide("Smart campuses", "IoT turns buildings into intelligent partners",
    "Sensors + connectivity + analytics make the campus itself adaptive.",
    [
        ("Where IoT shows up", [
            "Smart classrooms — interactive boards, environmental sensors, auto-attendance.",
            "Smart labs — remote experiment access, real-time data, collaboration.",
            "Campus management — lighting, HVAC, security & energy optimization.",
        ]),
        ("The payoff", [
            "Better learning environments (air quality, acoustics, comfort).",
            "Operational efficiency & lower costs.",
            "Sustainability — measurable energy reduction.",
        ]),
    ],
    """Make it relatable: 'A room that knows it's stuffy and adjusts ventilation; a lab a student can run from home at 11pm; lights that switch off in an empty wing.'
Set up the energy stat on the next slide. Note the requirement for device management, interoperability and security — the unglamorous foundation.
~3 minutes.""",
    accent=GREEN)

chart_slide("The sustainability dividend", "IoT campuses cut energy & cost",
    "energy_donut.png",
    [
        ("h", "Smart = lean & green"),
        "IoT-optimized campus management can cut operational costs and energy use by up to 40%.",
        "Sensors continuously tune HVAC, lighting and security to actual occupancy.",
        "Savings fund the very digital programs that drive learning outcomes.",
        "Direct line to SDG 13 (Climate Action) — revisited in Module 6.",
    ],
    """The 40% figure is a headline number — let it land. Reframe it: savings aren't just 'green virtue', they create budget to reinvest in pedagogy.
Caveat for credibility: 40% is a top-end figure from optimized deployments; typical results vary with building age and baseline.
~2 minutes.""",
    accent=GREEN,
    caption="Top-end results from optimized IoT campus deployments; actual savings vary.")

content_slide("Case study", "University of Oulu smart campus",
    "A flagship example of converged infrastructure in practice.",
    [
        ("What they built", [
            "5G test networks across campus.",
            "Dense IoT sensor deployment.",
            "Edge computing for low-latency processing.",
        ]),
        ("What it enabled", [
            "Interdisciplinary research on real infrastructure.",
            "Smart property & facilities management.",
            "Digital-twin applications of the campus itself.",
        ]),
    ],
    """Tell the Oulu story as 'the campus as a living lab.' The digital twin is the wow factor — a real-time virtual replica used to simulate, predict and optimize.
Connect the dots: this is Modules 2+3 fused — 5G + IoT + edge working as one. It's also the academia-industry bridge (Module 4) because research happens on production infrastructure.
~2.5 minutes.""",
    accent=GREEN)

table_slide("Use case", "Attendance automation: RFID vs biometric",
    ["Feature", "RFID (card)", "Biometric (fingerprint)"],
    [
        ["Speed", "0.1 sec / student", "3–5 sec / student"],
        ["Hygiene", "Contactless", "Touch required"],
        ["Age suitability", "3+ years", ">6 years"],
        ["Proxy prevention", "Card sharing possible", "100% proxy-proof"],
        ["Relative cost", "Moderate", "Lower"],
    ],
    """Use this concrete, low-controversy example to show IoT value: automated attendance cuts errors, saves teacher time, and can alert parents in real time.
Trade-off framing: RFID = fast & contactless but spoofable; biometric = proxy-proof but slower & raises privacy concerns (great segue to governance in Module 6).
Invite a quick room reaction: 'Which would you choose for a primary school vs a university?'
~3 minutes.""",
    accent=GREEN,
    intro="Automated attendance reduces manual error and gives real-time visibility — but each method has trade-offs.",
    col_widths=[3.0, 4.6, 4.63])

content_slide("Use cases", "Smart labs, remote & immersive learning",
    "IoT + 5G + edge make experiential learning location-independent.",
    [
        ("Remote & smart labs", [
            "Run real experiments remotely; collect live data.",
            "Collaborate across campuses and institutions.",
            "Resilient to disruption (e.g., pandemics).",
        ]),
        ("Immersive XR", [
            "VR/AR modules for engineering, medicine, the arts.",
            "Powered by 5G + edge for sub-10ms responsiveness.",
            "Safe practice of high-risk or high-cost procedures.",
        ]),
    ],
    """Bring examples: medical students practising procedures in VR; engineering students operating a real robotic arm from home; chemistry done safely in simulation.
Equity angle: remote labs democratize access to expensive equipment — a rural college can share a flagship university's instruments.
Callback: this is exactly why latency (Module 2) mattered.
~3 minutes.""",
    accent=GREEN)

content_slide("Learning analytics", "From data to decisions (LADs)",
    "Learning-analytics dashboards collect, analyze and visualize data to improve outcomes.",
    [
        ("What LADs enable", [
            "Monitor engagement, progress and dropout risk.",
            "Support self-regulated learning & timely teacher intervention.",
            "Inform institutional planning & resource allocation.",
        ]),
        ("Cautions", [
            "Data ownership, transparency & consent.",
            "Algorithmic bias and over-surveillance risks.",
            "Requires governance + staff professional development.",
        ]),
    ],
    """Explain the promise and the peril together. Promise: early-warning systems can flag an at-risk student weeks before they fail. Peril: surveillance, bias, and 'dashboard theatre' where data is collected but never acted on.
Real example to cite: Georgia State University's predictive analytics + AI chatbot ('Pounce') helped reduce summer melt and improved graduation rates — while raising fair questions about nudging and privacy.
~3 minutes.""",
    accent=GREEN)

content_slide("Integration & security", "Telecom + IoT for seamless, safe learning",
    "Synergy of 5G + IoT + AI — built on standards and zero-trust security.",
    [
        ("What the synergy unlocks", [
            "Real-time engagement analytics (attention, well-being, trajectory).",
            "Adaptive systems that personalize and flag at-risk students.",
            "Scalable, resilient infrastructure across the campus.",
        ]),
        ("How it stays secure & interoperable", [
            "Zero-trust architecture, encryption, edge data residency.",
            "Standards: LwM2M, CoAP, MQTT for diverse device fleets.",
            "Compliance-by-design (DPDPA/GDPR/FERPA).",
        ]),
    ],
    """Define zero-trust in one line: 'never trust, always verify' — every device and request is authenticated, even inside the network.
Why standards matter: a campus may run tens of thousands of heterogeneous devices; without common protocols (LwM2M/MQTT) it becomes unmanageable and insecure.
Stress 'compliance-by-design': bake privacy in from day one, don't bolt it on (heavy callback to Module 6).
~3 minutes.""",
    accent=GREEN)

interactive_slide("BREAKOUT", "Breakout (4 minutes): design a smart-campus pilot",
    "In small groups, sketch ONE high-value IoT pilot for your institution.",
    [
        "What problem does it solve, and for whom?",
        "What sensors / connectivity does it need?",
        "What's the #1 risk (privacy, cost, adoption) and your mitigation?",
        "Be ready to pitch it in 30 seconds.",
    ],
    """Form groups of 3-4. Give a crisp 4 minutes, then take 2-3 lightning pitches.
Coach them toward a narrow, measurable pilot (e.g., 'energy in one building', 'attendance for one cohort') — the adoption-value gap lesson from Module 1: start small, measure, scale.
Capture good ideas on the parking lot for the action-plan section.
~6 minutes total.""")

summary_slide("Module 3 recap", "Smart education systems — what to remember",
    [
        "IoT makes campuses adaptive: better environments, ~40% efficiency gains.",
        "Tangible wins exist today: attendance, smart/remote labs, immersive XR.",
        "Learning analytics turn data into intervention — but demand governance.",
        "Standards + zero-trust + compliance-by-design make it safe and scalable.",
    ],
    """Recap, then pivot to people: 'We've built the nervous system and the senses. But none of it matters without people who can use it. Module 4 is about the workforce.'
~1.5 minutes.""",
    accent=GREEN)


# ---- MODULE 4: Workforce & Skills ----------------------------------------
set_module("MODULE 4")

divider_slide("4", "Workforce Transformation & Future-Ready Skills",
    "Technology changes what we teach, how we teach, and how we connect learning to work.",
    ["The future-ready skills taxonomy",
     "Rote learning → skill-based pedagogy",
     "Assessment transformation",
     "Bridging the academia–industry gap"],
    """Module 4 (~35 min). The audience often feels this module most personally (their own roles are changing). Acknowledge that emotion.
~30 seconds.""",
    CORAL)

content_slide("Skills taxonomy", "What the AI-driven economy demands",
    "A blend of technical, cognitive and socio-emotional skills — not just coding.",
    [
        ("Technical & cognitive", [
            "AI literacy — understand, use and critique AI systems.",
            "Digital & data thinking — analyze, interpret, communicate.",
            "Problem-solving, creativity and adaptability.",
        ]),
        ("Human & ethical", [
            "Collaboration and emotional intelligence.",
            "Empathy, teamwork and resilience.",
            "Responsible AI use — bias, privacy, fairness.",
        ]),
    ],
    """Bust the myth that 'future skills = everyone learns to code.' The durable, high-value skills are increasingly HUMAN: judgment, creativity, collaboration, ethics — precisely what AI can't replicate.
AI literacy ≠ AI engineering: it's the ability to use AI critically and responsibly, like 'digital literacy' a generation ago.
~3 minutes.""",
    accent=CORAL)

table_slide("Competency map", "Key competencies for future-ready learners",
    ["Domain", "Competency", "Description"],
    [
        ["Technical", "AI literacy", "Understand, use & critique AI systems"],
        ["Cognitive", "Problem-solving", "Analyze, synthesize and innovate"],
        ["Digital", "Data & digital literacy", "Manage, interpret & communicate data"],
        ["Socio-emotional", "Collaboration & empathy", "Work in teams; understand diverse views"],
        ["Ethical", "Responsible AI use", "Recognize bias, privacy & fairness"],
    ],
    """Walk the five domains; ask the room to self-rate where their graduates (or staff) are weakest. Usually 'AI literacy' and 'responsible AI use' score lowest — which sets up the radar chart.
Key message: these are TEACHABLE and ASSESSABLE; the rest of the module shows how.
~2.5 minutes.""",
    accent=CORAL,
    intro="Five domains define the future-ready learner — and they map directly to curriculum and assessment design.",
    col_widths=[2.6, 3.6, 6.03])

big_chart_slide("The gap, visualized", "Where learners are today vs the Education 5.0 target",
    "skills_radar.png",
    """Use the radar to make the skills gap visible. The biggest gaps are typically AI literacy and responsible AI use.
This is a diagnostic tool: invite institutions to plot their own profile. The shape of the gap dictates where to invest first.
Optimistic close: gaps are addressable with deliberate curriculum + faculty development.
~2 minutes.""",
    accent=CORAL,
    caption="Illustrative profile — encourage participants to plot their own institution.")

content_slide("Pedagogy shift", "From rote learning to skill-based education",
    "Content memorization gives way to applied, personalized, competency-based learning.",
    [
        ("New pedagogy", [
            "Skill-based curricula — critical thinking & project-based learning.",
            "Personalized pathways — adaptive platforms tailor to each learner.",
            "Real-world problem-solving over recall.",
        ]),
        ("New assessment", [
            "From standardized tests → competency-based & formative.",
            "Portfolios, projects and authentic performance tasks.",
            "AI-assisted feedback at scale (with human oversight).",
        ]),
    ],
    """Contrast the old factory model (sit, absorb, regurgitate) with the new model (do, reflect, demonstrate competence).
Assessment is the lever: 'assessment drives behaviour.' If we keep testing recall, we keep teaching recall. GenAI also forces this — when AI can write the essay, we must assess process and thinking, not just product (academic-integrity callback to Q&A).
Example: Khan Academy's 'Khanmigo' and adaptive platforms tailoring practice in real time.
~3 minutes.""",
    accent=CORAL)

content_slide("Case study", "India's NEP 2020 in action",
    "A national-scale blueprint for the Education 5.0 shift.",
    [
        ("What it prioritizes", [
            "Holistic, multidisciplinary education.",
            "Digital literacy embedded across subjects.",
            "Experiential and skill-based learning.",
        ]),
        ("Why it matters", [
            "Reform at the scale of hundreds of millions of learners.",
            "Backed by platforms (DIKSHA) and access programs (PM e-VIDYA).",
            "A test-bed for inclusive, multilingual digital education.",
        ]),
    ],
    """Use NEP 2020 to show this is policy, not just theory. The scale is staggering — reforming a system this large is like turning an ocean liner.
Honest nuance: implementation is uneven across states; the lesson is that policy + platforms + teacher capacity must move together (callback to Finland's teacher-trust model).
~2.5 minutes.""",
    accent=CORAL)

content_slide("Closing the gap", "Bridging academia and industry",
    "Employability and innovation depend on tight academia–industry loops.",
    [
        ("Mechanisms that work", [
            "Joint curriculum design & co-taught courses.",
            "Internships, apprenticeships & industry mentorship.",
            "Innovation labs & testbeds (Campus5G, India 5G Lab).",
        ]),
        ("Funding & scale", [
            "Public–private partnerships (PPP) for funding & scaling.",
            "Shared infrastructure reduces cost and risk.",
            "Technology transfer accelerates real-world impact.",
        ]),
    ],
    """Bring back Campus5G and India 5G Lab as living proof of the academia-industry bridge — students learn on production-grade infrastructure, industry gets talent and research.
PPP framing: the WEF smart-city PPP playbook applies directly to smart campuses — align incentives, share risk, define clear KPIs.
Ask: 'What industry partnership could you start this quarter?' (parking lot for action plan).
~3 minutes.""",
    accent=CORAL)

summary_slide("Module 4 recap", "Workforce & skills — what to remember",
    [
        "Durable high-value skills are increasingly human: creativity, judgment, ethics.",
        "Pedagogy must shift from recall to applied, personalized, competency-based learning.",
        "Assessment is the lever — and GenAI makes the shift urgent.",
        "Academia–industry partnerships (and PPPs) turn skills strategy into reality.",
    ],
    """Recap, then transition to the human core: 'We've talked about skills. But transformation can burn people out if we're careless. After a short break, Module 5 is about well-being and keeping AI human-centric.'
~1.5 minutes, then break.""",
    accent=CORAL)

break_slide("Break  ·  10 minutes",
    "Stretch, reflect, refill — we resume with Well-being & Human-Centric AI.",
    """BREAK 2. State the return time clearly. This is the energy dip point in a 4-hour session — encourage people to physically move.
Use the time to switch to a warmer, more reflective tone for Module 5.""")


# ---- MODULE 5: Well-being & Human-Centric AI -----------------------------
set_module("MODULE 5")

divider_slide("5", "Workforce Well-being & Human-Centric AI",
    "Technology should augment people and protect their well-being — not quietly erode it.",
    ["AI's impact on productivity & mental well-being",
     "Reducing burnout through automation",
     "The eight principles of human-centred AI",
     "Balancing technology with human values"],
    """Module 5 (~25 min). Shift to a warmer, more human register. This is where you connect emotionally with the room.
~30 seconds.""",
    TEAL)

content_slide("Two sides", "AI's double-edged impact on people",
    "The same automation can liberate or overwhelm — design decides which.",
    [
        ("The upside", [
            "Frees staff from repetitive tasks for higher-value work.",
            "AI tools can monitor stress and offer personalized support.",
            "More time for teaching, mentoring and research.",
        ]),
        ("The risks", [
            "Job insecurity and fear of replacement.",
            "Technostress and 'always-on' overload.",
            "Over-reliance and skill atrophy.",
        ]),
    ],
    """Name the elephant in the room: people fear AI will replace them. Address it directly and honestly. Evidence shows well-managed AI augments roles; poorly managed AI breeds technostress.
Guiding principle (say it twice): human–AI COLLABORATION, not replacement.
Cite the research vibe: studies on employee well-being in the age of AI find perceptions hinge on autonomy, communication and involvement — not the tech itself.
~3 minutes.""",
    accent=TEAL)

chart_slide("Burnout & automation", "Automation can give teachers their time back",
    "admin_automation.png",
    [
        ("h", "Less admin, more teaching"),
        "AI workflow automation can cut administrative processing time by up to 62%.",
        "Automates admissions, attendance, grading and scheduling.",
        "Improves accuracy, compliance and transparency.",
        "Reinvest the reclaimed hours in students, not paperwork.",
    ],
    """The 62% figure is the emotional payoff of the whole day for many educators — less drudgery. Land it warmly.
Crucial caveat: automation must come WITH human oversight and change management, or it creates new anxieties. The goal is to remove drudgery, not jobs.
Story cue: 'Imagine giving every teacher back one day a week. What would they do with it?'
~2.5 minutes.""",
    accent=TEAL,
    caption="Reclaimed time should be reinvested in human-centred work, not eliminated.")

content_slide("The framework", "Eight principles of human-centred learning",
    "A practical compass for ethical AI in education.",
    [
        ("Purpose & people", [
            "1 · Aligned with human flourishing.",
            "2 · Grounded in human relationships (student–teacher bond).",
            "3 · Driven by human creativity & lived experience.",
            "4 · Designed for accessibility (universal design).",
        ]),
        ("Equity & openness", [
            "5 · Committed to equity (expand, don't compound, opportunity).",
            "6 · Affirming of inclusion (diverse identities & views).",
            "7 · Oriented toward openness (transparency & explainability).",
            "8 · Adaptable for universality (works across contexts).",
        ]),
    ],
    """These eight principles are the ethical backbone of the day — slow down here. Read each with a one-line gloss.
Pick two to dwell on: #2 (the student-teacher relationship is irreplaceable — AI is a co-pilot, never the pilot) and #5 (AI must NARROW gaps, not widen them — the digital divide is real).
Tell them to photograph this slide; it's a usable checklist for any AI procurement decision.
~3.5 minutes.""",
    accent=TEAL)

quote_slide(
    "AI should augment, not supplant, human judgment, empathy and creativity.",
    "— Core principle of human-centric AI in education",
    """Pause on this quote. Let silence do the work for 2-3 seconds.
This is the single sentence you want people to remember from the whole day. Repeat it.
Connect to continuous stakeholder dialogue: educators, technologists, students and communities must co-design — responsible innovation is a conversation, not a deployment.
~1.5 minutes.""",
    accent=TEAL)

summary_slide("Module 5 recap", "Well-being & human-centric AI — what to remember",
    [
        "AI is double-edged; design and management decide whether it helps or harms.",
        "Automation can cut admin time up to 62% — reinvest it in people.",
        "The eight principles are a practical checklist for ethical AI decisions.",
        "Augment, don't supplant: keep human judgment, empathy and creativity central.",
    ],
    """Recap warmly, then transition: 'Caring for people extends to caring for the planet and for the excluded. Module 6 is sustainability and inclusion.'
~1.5 minutes.""",
    accent=TEAL)


# ---- MODULE 6: Sustainability & Inclusion --------------------------------
set_module("MODULE 6")

divider_slide("6", "Sustainability & Digital Inclusion",
    "Aligning educational transformation with the planet and with every learner.",
    ["Sustainable education models",
     "Green telecom & energy-efficient systems",
     "Inclusive education & assistive tech",
     "SDG alignment + policy & regulation"],
    """Module 6 (~20 min). Two intertwined themes: planet (green) and people (inclusion). Keep it values-driven but evidence-backed.
~30 seconds.""",
    GREEN)

content_slide("Green by design", "Sustainable education models",
    "AI and IoT can shrink education's footprint while improving outcomes.",
    [
        ("How AI/IoT help", [
            "Optimize resource use — cut energy, waste & cost.",
            "Enable circular models — maintenance, reuse, recycling.",
            "Reduce travel via remote/blended learning.",
        ]),
        ("Network sustainability", [
            "Dynamic network sleeping — power down idle radios.",
            "Predictive GPU scaling — match AI compute to demand.",
            "Carbon-conscious, intent-driven orchestration.",
        ]),
    ],
    """Frame sustainability as both an ethical duty and an economic win (callback to the 40% campus savings).
Be honest about the tension: AI itself is energy-hungry (data centres, GPUs). The answer is energy-AWARE design — green SLAs, digital twins, intent-driven orchestration that optimizes for carbon, not just speed.
~2.5 minutes.""",
    accent=GREEN)

chart_slide("The data driver", "Why green networks are non-negotiable",
    "traffic_growth.png",
    [
        ("h", "Traffic is exploding"),
        "Mobile data traffic is projected to grow ~2.4x by 2031 (Ericsson Mobility Report).",
        "5G is set to carry 83%+ of that traffic.",
        "More traffic = more energy unless networks get radically efficient.",
        "Energy-aware 6G & AI-native RAN are essential, not optional.",
    ],
    """Use the chart to justify the green imperative with hard numbers. As traffic grows 2.4x, flat or rising energy is unacceptable — efficiency must outpace demand.
Link to education: every XR lecture and IoT sensor adds traffic; institutions share responsibility for choosing efficient infrastructure and green SLAs.
~2 minutes.""",
    accent=GREEN,
    caption="Source: Ericsson Mobility Report projections.")

content_slide("Leave no one behind", "Inclusive education through technology",
    "Digital inclusion is the moral test of the whole agenda.",
    [
        ("Inclusion enablers", [
            "Assistive tech — support for disabilities & language barriers.",
            "Universal design — works across devices, languages, contexts.",
            "Govt initiatives — PM e-VIDYA, DIKSHA, NEP 2020.",
        ]),
        ("The hard truths", [
            "The digital divide is real — access ≠ equity.",
            "Content must be culturally relevant, not just translated.",
            "Needs infrastructure + teacher training + policy together.",
        ]),
    ],
    """This is the conscience slide. Inclusion is the point of Education 5.0 (callback to principle #5).
Examples of assistive AI: real-time captioning, speech-to-text, text-to-speech, translation, screen readers — genuinely life-changing for many learners.
Warning: if we deploy carelessly, AI can WIDEN the divide (those with devices/bandwidth pull ahead). Equity must be designed in.
~2.5 minutes.""",
    accent=GREEN)

content_slide("Alignment", "SDGs + policy, regulation & security",
    "Tie transformation to global goals and to the law.",
    [
        ("Sustainable Development Goals", [
            "SDG 4 — quality education: access, equity, lifelong learning.",
            "SDG 9 — industry, innovation & infrastructure.",
            "SDG 13 — climate action via green telecom & efficiency.",
        ]),
        ("Policy & data protection", [
            "India DPDPA & DPDP Rules 2025 — student data protection.",
            "GDPR (EU) & FERPA (US) — privacy & student records.",
            "EU AI Act Art. 4 — AI-literacy obligations (since Feb 2025).",
        ]),
    ],
    """Two anchors: the SDGs give moral/strategic direction; the laws set the guardrails.
Compliance is now mandatory, not optional: India's DPDP Rules were notified in 2025; the EU AI Act requires staff AI literacy. This makes today's training itself a compliance asset.
Define KPIs that track BOTH learning outcomes AND sustainability/inclusion — what gets measured gets managed (callback in recommendations).
~3 minutes.""",
    accent=GREEN)

summary_slide("Module 6 recap", "Sustainability & inclusion — what to remember",
    [
        "AI/IoT can cut education's footprint — but AI is energy-hungry; design for carbon.",
        "Traffic grows ~2.4x by 2031; green, energy-aware networks are essential.",
        "Inclusion is the goal, not a feature — design equity in or risk widening the divide.",
        "Align to SDGs and comply with DPDPA/GDPR/FERPA and the EU AI Act.",
    ],
    """Recap, then transition to the horizon: 'We've covered today's reality. Module 7 looks just over the horizon — and then we build your action plan.'
~1.5 minutes.""",
    accent=GREEN)


# ---- MODULE 7: Future Trends ---------------------------------------------
set_module("MODULE 7")

divider_slide("7", "Future Trends & The Road Ahead",
    "GenAI, agentic AI, 6G and XR — and a clear-eyed view of the risks.",
    ["Generative & agentic AI in education",
     "6G and immersive XR",
     "Honest risks and how to govern them",
     "What to do Monday morning"],
    """Module 7 + close (~20 min). Inspire, but stay grounded — pair every 'wow' with a 'watch-out'.
~30 seconds.""",
    AMBER)

content_slide("The next wave", "GenAI and agentic AI in education",
    "From content generation to autonomous, goal-driven assistants.",
    [
        ("Generative AI", [
            "Personalized content, tutoring & feedback at scale.",
            "Tools: Khanmigo, adaptive tutors, AI co-pilots.",
            "Forces a rethink of assessment & academic integrity.",
        ]),
        ("Agentic AI", [
            "Autonomous agents that plan and execute multi-step tasks.",
            "Could handle scheduling, research support, advising workflows.",
            "Caution: Gartner expects 40%+ of agentic projects cancelled by 2027.",
        ]),
    ],
    """Define agentic AI: systems that don't just answer, they ACT — chaining steps to achieve a goal. Powerful, but immature.
Balance the hype with the Gartner warning (40%+ cancellations by 2027) due to cost, unclear ROI and governance gaps — the adoption-value gap (Module 1) all over again.
Academic-integrity hook: when AI can do the assignment, we assess thinking and process, not just output.
~3 minutes.""",
    accent=AMBER)

content_slide("Immersive & ubiquitous", "6G and XR on the horizon",
    "The infrastructure and interfaces of the next decade.",
    [
        ("6G (research horizon)", [
            "Sub-millisecond latency, massive device density.",
            "AI-native by design; integrated sensing & communication.",
            "Energy efficiency as a first-class requirement.",
        ]),
        ("XR everywhere", [
            "Persistent, collaborative virtual labs & campuses.",
            "Affordable headsets + edge rendering.",
            "Blended physical-digital ('phygital') learning spaces.",
        ]),
    ],
    """Keep 6G honest: it's a research horizon (~2030), not a product. The direction of travel matters more than dates: faster, denser, AI-native, greener.
XR is nearer-term and getting cheaper. Vision: a medical student in a rural town joins a shared cadaver-free anatomy lab with peers worldwide.
Tie back: all of this rides on Modules 2-3 infrastructure.
~2.5 minutes.""",
    accent=AMBER)

content_slide("Clear-eyed", "Risks, pitfalls & how to govern them",
    "The biggest risks are organizational, not technical.",
    [
        ("Top pitfalls", [
            "'Pilot purgatory' — endless pilots, no scaling.",
            "Bolting AI onto broken processes.",
            "Ignoring change management & staff buy-in.",
            "Privacy/bias incidents eroding trust.",
        ]),
        ("Governance moves", [
            "Start narrow, measure, then scale.",
            "Redesign workflows, don't just digitize them.",
            "Stand up an AI governance & ethics function.",
            "Track ROI and well-being together.",
        ]),
    ],
    """This slide protects the audience from expensive mistakes. The recurring lesson of the whole day: TECHNOLOGY is rarely the blocker — strategy, workflow redesign and change management are.
Reassure: a small, well-governed pilot that scales beats a flashy deployment that stalls.
~3 minutes.""",
    accent=AMBER)


# ---- CLOSE: Recommendations, action plan, Q&A ----------------------------
set_module("CLOSE")

divider_slide("✓", "Recommendations & Action Planning",
    "Turning four hours of insight into Monday-morning action.",
    ["Seven actionable recommendations",
     "Your personal action plan",
     "KPIs & measuring impact",
     "Q&A and resources"],
    """Home stretch. Energy back up — this is where insight becomes commitment. ~30 seconds.""",
    NAVY)

content_slide("Recommendations", "Seven moves for stakeholders",
    "A synthesis of everything we covered — your strategic checklist.",
    [
        ("Foundations", [
            "1 · Adopt a human-centric, ethical approach (transparent, accountable AI).",
            "2 · Invest in robust, scalable infrastructure (5G, private nets, edge).",
            "3 · Foster cross-sector collaboration (academia–industry–govt, PPPs).",
            "4 · Prioritize professional development & AI literacy.",
        ]),
        ("Execution", [
            "5 · Implement data-driven, inclusive & sustainable models.",
            "6 · Align with policy, regulation & the SDGs (DPDPA/GDPR/FERPA).",
            "7 · Monitor, evaluate & iterate — clear KPIs and feedback loops.",
        ]),
    ],
    """These seven are the report's conclusion — your single most 'screenshot-worthy' slide. Read them as imperatives.
For each, point back to the module it came from, reinforcing the day's arc.
Tell them: 'Pick the two where you have the most leverage. That's your starting point.'
~3 minutes.""",
    accent=NAVY)

content_slide("Measure what matters", "KPIs across three lenses",
    "What gets measured gets managed — track outcomes, not just activity.",
    [
        ("Academic & operational", [
            "Learning outcomes, engagement, retention/dropout.",
            "Process time saved; cost per service; uptime/latency.",
        ]),
        ("Financial, equity & green", [
            "ROI / EBIT impact; cost avoidance.",
            "Access & equity gaps closed; assistive-tech reach.",
            "Energy use, carbon, and sustainability metrics.",
        ]),
    ],
    """Counter the 'dashboard theatre' trap: measure OUTCOMES (did students learn / stay / thrive) not just OUTPUTS (logins, tools deployed).
Insist on triple-bottom-line KPIs: academic + financial + equity/green — mirroring the day's values.
Cite the spirit of the 'Measuring AI Impact & ROI in K-12 & Higher Ed' guidance.
~2.5 minutes.""",
    accent=NAVY)

interactive_slide("ACTIVITY", "Your action plan (5 minutes)",
    "Write it down now — commitment beats intention.",
    [
        "ONE process you'll redesign with AI/IoT in the next 90 days.",
        "ONE partnership or pilot you'll initiate.",
        "ONE governance/ethics safeguard you'll put in place.",
        "ONE metric you'll track to prove it worked.",
    ],
    """This is the deliverable for participants. Give a real, quiet 5 minutes — resist the urge to fill the silence.
Then invite 3-4 people to share one commitment aloud (public commitment increases follow-through).
Tell them to photograph their plan and put a calendar reminder for 90 days out.
~7 minutes total.""",
    accent=AMBER)

def _qa_build(s):
    tb, tf = textbox(s, 0.7, 1.95, 12.0, 4.7)
    para(tf, "Let's open the floor — and revisit the parking lot.", HEAD_FONT, 17, SLATE, italic=True, first=True, space_after=14)
    bullet(tf, "Implementation challenges — what's blocking you, and what's worked?", 15.5, INK, marker="?", marker_color=TEAL)
    bullet(tf, "Policy, funding & partnership models for your context.", 15.5, INK, marker="?", marker_color=TEAL)
    bullet(tf, "Ethical dilemmas: data privacy, bias and academic integrity in the GenAI era.", 15.5, INK, marker="?", marker_color=TEAL)
    bullet(tf, "Where to start if you have a small budget.", 15.5, INK, marker="?", marker_color=TEAL)
    para(tf, "No question is too basic. The best questions help the whole room.", HEAD_FONT, 15, NAVY, True, space_before=12)
slide_basic("Discussion", "Q&A and interactive discussion", _qa_build,
    """Open Q&A. Start by clearing the parking lot (the questions you deferred all day) — this rewards earlier participation.
If the room is quiet, seed with a provocative question of your own, or run a final poll.
Facilitation tips: repeat each question for the room, keep answers tight, and it's fine to say 'I don't know — let's find out.'
Watch the clock; reserve the last 2 minutes for the close.
~10+ minutes.""",
    accent=NAVY)

content_slide("Resources", "Take these with you",
    "Frameworks, platforms and standards referenced today.",
    [
        ("Frameworks & policy", [
            "AILit Framework (AI literacy).",
            "Human-Centred Learning — eight principles.",
            "NEP 2020 · PM e-VIDYA · DIKSHA · DPDP Rules 2025.",
        ]),
        ("Tech & standards", [
            "Open RAN / private 5G · AWS Wavelength · OCI MEC.",
            "IoT standards: LwM2M, CoAP, MQTT.",
            "Ericsson Mobility Report · McKinsey State of AI.",
        ]),
    ],
    """Point them to the handout/slide deck which contains live links. Encourage them to pick ONE resource to read this week.
Offer to share the reference list and the source analysis. Mention the parking-lot follow-ups will be circulated.
~1.5 minutes.""",
    accent=NAVY)

summary_slide("The big picture", "Five things to carry forward",
    [
        "Convergence (AI+Telecom+IoT) enables Education 5.0 — human, inclusive, sustainable.",
        "Infrastructure (5G, edge, IoT) is ready; the gap is strategy and workflow redesign.",
        "Keep humans central: augment, don't replace; protect well-being and equity.",
        "Build on partnerships, govern deliberately, and design for sustainability.",
        "Start small, measure outcomes, iterate — and act in the next 90 days.",
    ],
    """Final synthesis of the whole day. Slow, deliberate delivery. This is the 'if you remember nothing else' slide.
Mirror the opening hook: 'We started with a building that can sense, think and adapt. Now you know how to make it serve people — wisely.'
~2 minutes.""",
    accent=NAVY)

closing_slide("Thank you.",
    ["The convergence of AI, Telecom & IoT is a transformative force for education.",
     "Realizing it takes a human-centred approach: ethical design, robust infrastructure,",
     "cross-sector collaboration and continuous professional development.",
     "",
     "Let's build learning ecosystems where every learner — and educator — can thrive.",
     "",
     "Questions, slides & resources:  [your contact / institution here]"],
    """Close with warmth and a call to action. Thank them sincerely for four hours of attention.
Restate the one-sentence creed: 'AI should augment, not supplant, human judgment, empathy and creativity.'
Give clear next steps: where to get the deck, how to reach you, and an invitation to share their 90-day results.
End on time. Strong finish > rushed extra content.""")


# ---------------------------------------------------------------------------
out = os.path.join(HERE, "AI_Telecom_IoT_Education_4hr.pptx")
prs.save(out)
print(f"Saved {out} with {len(prs.slides.__iter__.__self__._sldIdLst)} slides.")
