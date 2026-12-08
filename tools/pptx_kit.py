# Shared drawing helpers for the deck: shapes, arrows, text.
# Kept separate so build_pptx.py reads as content, not geometry.

from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
from lxml import etree

FONT = "Segoe UI"
MONO = "Consolas"


def _arrow_head(connector, size="med"):
    ln = connector.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn('a:tailEnd'))
    tail.set('type', 'triangle')
    tail.set('w', size)
    tail.set('len', size)


def connect(slide, x1, y1, x2, y2, *, color=None, width=1.25, arrow=True,
            dash=None, size="med"):
    """Straight connector. Draw these BEFORE the nodes so the nodes cover the ends."""
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    c.line.color.rgb = color or RGBColor(0x8A, 0x95, 0xA3)
    c.line.width = Pt(width)
    if dash:
        dash_el = etree.SubElement(c.line._get_or_add_ln(), qn('a:prstDash'))
        dash_el.set('val', dash)
    if arrow:
        _arrow_head(c, size)
    c.shadow.inherit = False
    return c


def put(slide, x, y, w, h, lines, *, size=16, color=None, bold=False,
        align=PP_ALIGN.LEFT, spacing=1.1, after=4, anchor=MSO_ANCHOR.TOP,
        font=FONT, box=None, fill=None, line=None, radius=None, margins=0.0):
    """Text box (or text inside an existing shape)."""
    from pptx.enum.shapes import MSO_SHAPE as S
    INK = color if color is not None else RGBColor(0x1B, 0x1F, 0x24)

    if box is None:
        if fill is not None or line is not None or radius:
            shp = slide.shapes.add_shape(
                S.ROUNDED_RECTANGLE if radius else S.RECTANGLE, x, y, w, h)
            if radius:
                shp.adjustments[0] = radius
            if fill is None:
                shp.fill.background()
            else:
                shp.fill.solid()
                shp.fill.fore_color.rgb = fill
            if line is None:
                shp.line.fill.background()
            else:
                shp.line.color.rgb = line
                shp.line.width = Pt(0.9)
            shp.shadow.inherit = False
        else:
            shp = slide.shapes.add_textbox(x, y, w, h)
    else:
        shp = box

    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    m = Inches(margins)
    tf.margin_left = tf.margin_right = m
    tf.margin_top = tf.margin_bottom = Inches(0.03) if margins == 0 else m

    if isinstance(lines, str):
        lines = [lines]

    for i, item in enumerate(lines):
        text, opt = (item, {}) if isinstance(item, str) else item
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = opt.get("align", align)
        p.line_spacing = opt.get("spacing", spacing)
        p.space_after = Pt(opt.get("after", after))
        r = p.add_run()
        r.text = text
        f = r.font
        f.name = opt.get("font", font)
        f.size = Pt(opt.get("size", size))
        f.bold = opt.get("bold", bold)
        f.color.rgb = opt.get("color", INK)
    return shp


def node(slide, x, y, w, h, text, *, fill=None, line=None, size=10,
         color=None, bold=False, radius=0.12, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
         margins=0.06, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER,
         line_w=1.0):
    """A labelled box used as a diagram node."""
    shp = slide.shapes.add_shape(shape, x, y, w, h)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        shp.adjustments[0] = radius
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill or RGBColor(0xFF, 0xFF, 0xFF)
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    shp.shadow.inherit = False
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(margins)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = 1.0
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color or RGBColor(0x1B, 0x1F, 0x24)
    return shp


def diamond(slide, x, y, w, h, text, *, fill=None, line=None, size=8.5):
    return node(slide, x, y, w, h, text, fill=fill, line=line, size=size,
                shape=MSO_SHAPE.DIAMOND, margins=0.02,
                color=RGBColor(0x1B, 0x1F, 0x24))


def actor(slide, x, y, label, *, color=None, size=9):
    """A stick figure + label, centred on x."""
    c = color or RGBColor(0x1F, 0x6F, 0xD1)
    head = slide.shapes.add_shape(MSO_SHAPE.OVAL, x - Inches(0.11), y, Inches(0.22), Inches(0.22))
    head.fill.solid(); head.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    head.line.color.rgb = c; head.line.width = Pt(1.1); head.shadow.inherit = False

    body = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x, y + Inches(0.22), x, y + Inches(0.5))
    body.line.color.rgb = c; body.line.width = Pt(1.1); body.shadow.inherit = False

    arms = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x - Inches(0.15), y + Inches(0.31), x + Inches(0.15), y + Inches(0.31))
    arms.line.color.rgb = c; arms.line.width = Pt(1.1); arms.shadow.inherit = False

    legs_span = 0.64
    for dx in (-0.15, 0.15):
        l = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x, y + Inches(0.48),
                                       x + Inches(dx), y + Inches(legs_span))
        l.line.color.rgb = c; l.line.width = Pt(1.1); l.shadow.inherit = False

    put(slide, x - Inches(0.8), y + Inches(legs_span + 0.04), Inches(1.6), Inches(0.32),
        label, size=size, bold=True, align=PP_ALIGN.CENTER, after=0,
        color=RGBColor(0x1B, 0x1F, 0x24))


def grid(slide, x, y, w, h, *, rows=4, cols=1, color=None):
    c = color or RGBColor(0xE3, 0xE8, 0xEE)
    for i in range(rows + 1):
        yy = y + int(h * i / rows)
        connect(slide, x, yy, x + w, yy, color=c, width=0.6, arrow=False)
    for i in range(cols + 1):
        xx = x + int(w * i / cols)
        connect(slide, xx, y, xx, y + h, color=c, width=0.6, arrow=False)


def polyline(slide, points, *, color=None, width=2.0):
    """Open polyline through (x, y) EMU tuples."""
    if len(points) < 2:
        return None
    fb = slide.shapes.build_freeform(points[0][0], points[0][1], scale=1)
    fb.add_line_segments(points[1:], close=False)
    shp = fb.convert_to_shape()
    shp.fill.background()
    shp.line.color.rgb = color or RGBColor(0x1F, 0x6F, 0xD1)
    shp.line.width = Pt(width)
    shp.shadow.inherit = False
    return shp
