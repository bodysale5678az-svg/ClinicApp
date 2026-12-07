# Builds the 10-slide presentation for the clinic project.
# Output: docs/presentation/ClinicApp.pptx  (also on the Desktop)
#
# Arabic text is written right-to-left: python-pptx has no bidi support, so every
# Arabic paragraph gets <a:pPr rtl="1" algn="r"> and the text box is right-aligned.
# Latin runs (code, numbers, file names) stay LTR inside the Arabic line.

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree
import copy

# ---------------------------------------------------------------- palette
NAVY   = RGBColor(0x11, 0x2A, 0x45)
BLUE   = RGBColor(0x1F, 0x6F, 0xD1)
TEAL   = RGBColor(0x0E, 0x8C, 0x7D)
AMBER  = RGBColor(0xE0, 0x8A, 0x00)
RED    = RGBColor(0xC0, 0x39, 0x2B)
INK    = RGBColor(0x1B, 0x1F, 0x24)
GREY   = RGBColor(0x5B, 0x66, 0x72)
LIGHT  = RGBColor(0xF4, 0xF6, 0xF9)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
LINE   = RGBColor(0xD8, 0xDE, 0xE6)

FONT = "Segoe UI"

prs = Presentation()
prs.slide_width  = Inches(13.333)   # 16:9
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]


def _rtl(paragraph):
    """Mark a paragraph as right-to-left, right aligned."""
    pPr = paragraph._p.get_or_add_pPr()
    pPr.set("rtl", "1")
    pPr.set("algn", "r")


def textbox(slide, x, y, w, h, lines, *, size=18, color=INK, bold=False,
            align=PP_ALIGN.RIGHT, rtl=True, spacing=1.15, space_after=6,
            font=FONT):
    """lines: list of str, or (str, dict) tuples for per-line overrides."""
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP

    for i, item in enumerate(lines):
        text, opt = (item, {}) if isinstance(item, str) else item
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = opt.get("align", align)
        if rtl and opt.get("rtl", True):
            _rtl(p)
            p.alignment = opt.get("align", PP_ALIGN.RIGHT)
        p.line_spacing = opt.get("spacing", spacing)
        p.space_after = Pt(opt.get("space_after", space_after))

        run = p.add_run()
        run.text = text
        f = run.font
        f.name = opt.get("font", font)
        f.size = Pt(opt.get("size", size))
        f.bold = opt.get("bold", bold)
        f.color.rgb = opt.get("color", color)
    return box


def rect(slide, x, y, w, h, fill=None, line=None, radius=None, shadow=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, x, y, w, h)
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
        shp.line.width = Pt(1)
    if not shadow:
        shp.shadow.inherit = False
    shp.text_frame.word_wrap = True
    return shp


def chip(slide, x, y, text, color=BLUE, size=13, pad=0.18):
    """Small rounded pill with a label."""
    w = Inches(pad * 2 + len(text) * 0.105 * (size / 13))
    h = Inches(0.34)
    shp = rect(slide, x, y, w, h, fill=color, radius=0.5)
    tf = shp.text_frame
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = WHITE
    return w


def slide_header(slide, kicker, title, *, dark=False):
    """Top band with a small kicker and the slide title, right aligned."""
    y = Inches(0.42)
    textbox(slide, Inches(0.6), y, SW - Inches(1.2), Inches(0.34),
            [kicker], size=12, color=BLUE if not dark else RGBColor(0x9C, 0xC4, 0xF5),
            bold=True, space_after=0)
    textbox(slide, Inches(0.6), y + Inches(0.33), SW - Inches(1.2), Inches(0.62),
            [title], size=30, color=INK if not dark else WHITE, bold=True, space_after=0)


def footer(slide, text, number):
    textbox(slide, Inches(0.6), SH - Inches(0.55), Inches(9), Inches(0.3),
            [text], size=10, color=GREY, space_after=0)
    textbox(slide, SW - Inches(1.5), SH - Inches(0.55), Inches(0.9), Inches(0.3),
            [str(number)], size=10, color=GREY, align=PP_ALIGN.LEFT, rtl=False,
            space_after=0)


def bullets(slide, x, y, w, items, *, size=16, gap=10, color=INK, marker="●",
            marker_color=BLUE):
    """A list of bulleted lines with a coloured marker."""
    cy = y
    for item in items:
        text, opt = (item, {}) if isinstance(item, str) else item
        dot = slide.shapes.add_textbox(x + w - Inches(0.26), cy, Inches(0.26), Inches(0.3))
        tf = dot.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = marker
        r.font.name = FONT
        r.font.size = Pt(opt.get("size", size) - 4)
        r.font.color.rgb = opt.get("marker_color", marker_color)

        box = textbox(slide, x, cy - Inches(0.04), w - Inches(0.34), Inches(0.5),
                      [(text, opt)], size=opt.get("size", size),
                      color=opt.get("color", color), space_after=0,
                      bold=opt.get("bold", False))
        cy += Inches(0.30) + Pt(opt.get("gap", gap)) + Emu(int(box.height * 0)) 
        cy += Emu(int(0))  # height is auto; advance by measured line count below
        cy += Inches(0.06) * max(1, len(text) // 62)
    return cy


# ================================================================ 1. title
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, SW, SH, fill=NAVY)
# decorative metro-style rails
for i, (col, dy) in enumerate([(BLUE, 0), (TEAL, 0), (AMBER, 0)]):
    pass
rect(s, 0, Inches(2.55), SW, Inches(0.06), fill=BLUE)
rect(s, Inches(9.4), Inches(0.9), Inches(3.4), Inches(3.4),
     fill=RGBColor(0x18, 0x38, 0x59), radius=0.08)

textbox(s, Inches(0.9), Inches(0.85), Inches(8.2), Inches(0.4),
        ["SOFTWARE ENGINEERING · FINAL PROJECT"], size=13,
        color=RGBColor(0x9C, 0xC4, 0xF5), bold=True, rtl=False, align=PP_ALIGN.LEFT,
        space_after=0)

textbox(s, Inches(0.9), Inches(1.35), Inches(8.2), Inches(1.1),
        ["نظام إدارة عيادة"], size=54, color=WHITE, bold=True, space_after=0)
textbox(s, Inches(0.9), Inches(2.8), Inches(8.2), Inches(0.5),
        ["عيادات آل صالح التخصصي"], size=22, color=RGBColor(0xC7, 0xD9, 0xEE))

for i, (label, color, off) in enumerate([
        ("ASP.NET Core MVC", BLUE, 0),
        ("EF Core + SQL Server", TEAL, 1),
        ("30 اختبار آلي", AMBER, 2)]):
    textbox(s, Inches(0.95 + off * 3.15), Inches(3.6), Inches(3.0), Inches(0.4),
            [label], size=14, color=color, bold=True, space_after=0)

textbox(s, Inches(0.9), Inches(4.55), Inches(7.6), Inches(1.6), [
    ("المشكلة: العيادة بتحجز بالتليفون في دفتر ورقي — نفس الموعد بيتحجز مرتين،", {"size": 17, "color": RGBColor(0xC7, 0xD9, 0xEE)}),
    ("والمريض بيوصل يكشف بعد ما العيادة تقفل.", {"size": 17, "color": RGBColor(0xC7, 0xD9, 0xEE)}),
])

rect(s, Inches(0.9), Inches(6.35), Inches(1.6), Inches(0.05), fill=AMBER)
textbox(s, Inches(0.9), Inches(6.55), Inches(6), Inches(0.4),
        ["Mahmoud Saleh · 2026"], size=13, color=RGBColor(0x8F, 0xA9, 0xC4),
        rtl=False, align=PP_ALIGN.LEFT, space_after=0)

# ================================================================ 2. problem
s = prs.slides.add_slide(BLANK)
slide_header(s, "المشكلة", "الدفتر الورقي مالوش قواعد")

rows = [
    ("المشكلة", "النتيجة على العيادة", BLUE),
    ("التليفون يرن مرتين لنفس الموعد", "مريضين في نفس الكرسي في نفس الوقت", RED),
    ("الاستقبال مش حافظ ساعات العمل", "كشف بعد مواعيد الإغلاق أو في يوم الإجازة", RED),
    ("بيانات المريض مكتوبة باليد كل مرة", "ملف واحد بأربع نسخ ورقمين مختلفين", RED),
    ("مفيش سجل مين عدّل إيه", "الغلط بيمشي من غير ما حد يعرف", RED),
]
x0, y0 = Inches(0.7), Inches(1.55)
wcol = Inches(5.9)
rect(s, x0, y0, wcol, Inches(0.5), fill=NAVY)
textbox(s, x0 + Inches(0.2), y0 + Inches(0.1), wcol - Inches(0.4), Inches(0.3),
        ["المشكلة"], size=15, color=WHITE, bold=True, space_after=0)
rect(s, x0 + wcol + Inches(0.1), y0, wcol, Inches(0.5), fill=RED)
textbox(s, x0 + wcol + Inches(0.3), y0 + Inches(0.1), wcol - Inches(0.4), Inches(0.3),
        ["النتيجة على العيادة"], size=15, color=WHITE, bold=True, space_after=0)

ry = y0 + Inches(0.55)
for i, (a, b, c) in enumerate(rows[1:]):
    bg = LIGHT if i % 2 == 0 else WHITE
    rect(s, x0, ry, wcol, Inches(0.78), fill=bg, line=LINE)
    textbox(s, x0 + Inches(0.2), ry + Inches(0.1), wcol - Inches(0.4), Inches(0.6),
            [a], size=14, color=INK, space_after=0)
    rect(s, x0 + wcol + Inches(0.1), ry, wcol, Inches(0.78), fill=bg, line=LINE)
    textbox(s, x0 + wcol + Inches(0.3), ry + Inches(0.1), wcol - Inches(0.4), Inches(0.6),
            [b], size=14, color=GREY, space_after=0)
    ry += Inches(0.83)

textbox(s, Inches(0.7), Inches(6.2), SW - Inches(1.4), Inches(0.8), [
    ("الحل مش «دفتر أحسن» — الحل إن الدفتر نفسه يرفض الموعد الغلط.", {"size": 20, "color": BLUE, "bold": True}),
], space_after=0)
footer(s, "نظام إدارة عيادة", 2)

# ================================================================ 3. scope
s = prs.slides.add_slide(BLANK)
slide_header(s, "النطاق", "اللي عملناه واللي رفضناه عن قصد")

rect(s, Inches(0.7), Inches(1.6), Inches(5.95), Inches(4.45), fill=RGBColor(0xEC, 0xF7, 0xF4),
     line=RGBColor(0xC3, 0xE4, 0xDC), radius=0.06)
textbox(s, Inches(1.0), Inches(1.8), Inches(5.3), Inches(0.4),
        ["داخل النطاق"], size=18, color=TEAL, bold=True, space_after=0)
bullets(s, Inches(1.0), Inches(2.35), Inches(5.3), [
    "حجز وإلغاء وإعادة جدولة المواعيد",
    "ثلاثة أدوار: مدير، طبيب، مريض",
    "ساعات العمل والراحة وأيام الإجازة كبيانات",
    "لوحة استقبال: مواعيد اليوم والعدّادات",
    "واجهة عربية RTL تعمل بدون إنترنت",
], size=14, gap=12)

rect(s, Inches(6.85), Inches(1.6), Inches(5.8), Inches(4.45), fill=RGBColor(0xFD, 0xF3, 0xE7),
     line=RGBColor(0xF2, 0xDC, 0xBC), radius=0.06)
textbox(s, Inches(7.15), Inches(1.8), Inches(5.2), Inches(0.4),
        ["مرفوض عن قصد"], size=18, color=AMBER, bold=True, space_after=0)
bullets(s, Inches(7.15), Inches(2.35), Inches(5.2), [
    "الفواتير والدفع الإلكتروني",
    "المعمل والأشعة والمخزون",
    "رسائل SMS وواتساب",
    "تطبيق موبايل و API خارجي",
    "الاستضافة السحابية",
], size=14, gap=12, marker_color=AMBER)

textbox(s, Inches(0.7), Inches(6.3), SW - Inches(1.4), Inches(0.6), [
    ("كل بند منهم ميزة حقيقية — بس مفيش واحد منهم بيخلّي قاعدة الحجز صح.", {"size": 16, "color": GREY}),
], space_after=0)
footer(s, "نظام إدارة عيادة", 3)

# ================================================================ 4. requirements
s = prs.slides.add_slide(BLANK)
slide_header(s, "التحليل", "39 متطلب وظيفي · 12 غير وظيفي")

cards = [
    ("39", "متطلب وظيفي", "كل واحد بمعرّف FR-01 … FR-39\nمستخدم في التستات والكوميتات", BLUE),
    ("12", "متطلب غير وظيفي", "كل واحد بطريقة تحقق\nمش صفة على ورق", TEAL),
    ("9", "كنترولر · 37 صفحة", "7 جداول في قاعدة البيانات", NAVY),
]
cx = Inches(0.7)
for num, label, sub, color in cards:
    rect(s, cx, Inches(1.6), Inches(3.75), Inches(2.1), fill=LIGHT, line=LINE, radius=0.06)
    textbox(s, cx + Inches(0.3), Inches(1.75), Inches(3.15), Inches(0.8),
            [num], size=44, color=color, bold=True, space_after=0)
    textbox(s, cx + Inches(0.3), Inches(2.6), Inches(3.15), Inches(0.35),
            [label], size=15, color=INK, bold=True, space_after=0)
    textbox(s, cx + Inches(0.3), Inches(3.0), Inches(3.15), Inches(0.7),
            sub.split("\n"), size=11, color=GREY, space_after=2)
    cx += Inches(3.95)

textbox(s, Inches(0.7), Inches(4.05), Inches(6), Inches(0.4),
        ["المتطلبين اللي المشروع كله واقف عليهم"], size=17, color=INK, bold=True, space_after=0)

rect(s, Inches(0.7), Inches(4.55), Inches(5.95), Inches(1.5), fill=WHITE, line=BLUE, radius=0.05)
textbox(s, Inches(1.0), Inches(4.72), Inches(5.35), Inches(0.35),
        ["FR-09 · قواعد الوقت"], size=15, color=BLUE, bold=True, space_after=0)
textbox(s, Inches(1.0), Inches(5.12), Inches(5.35), Inches(0.85), [
    "الموعد مرفوض لو: في الماضي، خارج ساعات العمل، في وقت الراحة، يوم إجازة.",
    "وكل الأخطاء بتظهر مرة واحدة — مش واحد ورا التاني.",
], size=12, color=GREY, space_after=3)

rect(s, Inches(6.85), Inches(4.55), Inches(5.8), Inches(1.5), fill=WHITE, line=TEAL, radius=0.05)
textbox(s, Inches(7.15), Inches(4.72), Inches(5.2), Inches(0.35),
        ["FR-10 · منع التعارض"], size=15, color=TEAL, bold=True, space_after=0)
textbox(s, Inches(7.15), Inches(5.12), Inches(5.2), Inches(0.85), [
    "نفس الطبيب + نفس الموعد = مرفوض.",
    "الموعد الملغي مبيحجبش المكان، والمكتمل بيحجبه.",
], size=12, color=GREY, space_after=3)
footer(s, "نظام إدارة عيادة", 4)

# ================================================================ 5. architecture
s = prs.slides.add_slide(BLANK)
slide_header(s, "التصميم", "الطبقات — ومكان القواعد بالظبط")

# browser
rect(s, Inches(0.7), Inches(1.55), Inches(3.1), Inches(1.0), fill=LIGHT, line=LINE, radius=0.08)
textbox(s, Inches(0.85), Inches(1.7), Inches(2.8), Inches(0.7), [
    ("المتصفح", {"size": 15, "bold": True}),
    ("Arabic RTL · Bootstrap 5", {"size": 10, "color": GREY}),
])
# server box
rect(s, Inches(4.25), Inches(1.55), Inches(5.0), Inches(2.9), fill=RGBColor(0xEE, 0xF4, 0xFD),
     line=BLUE, radius=0.05)
textbox(s, Inches(4.45), Inches(1.7), Inches(4.6), Inches(0.35),
        ["ASP.NET Core MVC · Kestrel :5177"], size=13, color=BLUE, bold=True, space_after=0)
for i, (t, sub) in enumerate([
        ("Controllers", "تقرأ البيانات وترجع الـ View"),
        ("Services · BookingRules", "القواعد — دالة نقية"),
        ("Data · ApplicationDbContext", "EF Core"),
]):
    fill = RGBColor(0xFF, 0xF4, 0xD6) if "Rules" in t else WHITE
    ln = AMBER if "Rules" in t else LINE
    rect(s, Inches(4.5), Inches(2.2 + i * 0.72), Inches(4.5), Inches(0.6), fill=fill, line=ln, radius=0.08)
    textbox(s, Inches(4.7), Inches(2.3 + i * 0.72), Inches(4.1), Inches(0.45), [
        (t, {"size": 12, "bold": True}),
    ], space_after=0)
    textbox(s, Inches(6.1), Inches(2.32 + i * 0.72), Inches(2.8), Inches(0.4), [
        (sub, {"size": 9, "color": GREY}),
    ], space_after=0)
# db
rect(s, Inches(9.55), Inches(1.55), Inches(3.1), Inches(1.0), fill=LIGHT, line=LINE, radius=0.08)
textbox(s, Inches(9.7), Inches(1.7), Inches(2.8), Inches(0.7), [
    ("SQL Server", {"size": 15, "bold": True}),
    ("AlSalehClinicsDb · 7 tables", {"size": 10, "color": GREY}),
])
# arrows
for x in (Inches(3.85), Inches(9.3)):
    a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x, Inches(1.93), Inches(0.36), Inches(0.24))
    a.fill.solid(); a.fill.fore_color.rgb = GREY; a.line.fill.background()
    a.shadow.inherit = False

textbox(s, Inches(0.7), Inches(4.7), SW - Inches(1.4), Inches(0.4),
        ["ليه القواعد في Services ومش في الكنترولر؟"], size=18, color=INK, bold=True, space_after=0)
for i, (t, sub) in enumerate([
    ("دالة نقية", "بتاخد «دلوقتي» كباراميتر — مش DateTime.Now"),
    ("بتتختبر", "30 تست في 100 مللي ثانية بدون SQL Server"),
    ("بتترجع كل", "قائمة أخطاء مش أول خطأ بس"),
]):
    x = Inches(0.7) + i * Inches(4.0)
    rect(s, x, Inches(5.2), Inches(3.8), Inches(1.15), fill=WHITE, line=LINE, radius=0.05)
    textbox(s, x + Inches(0.2), Inches(5.32), Inches(3.4), Inches(0.35),
            [t], size=14, color=BLUE, bold=True, space_after=0)
    textbox(s, x + Inches(0.2), Inches(5.68), Inches(3.4), Inches(0.6),
            [sub], size=11, color=GREY, space_after=0)
footer(s, "نظام إدارة عيادة", 5)

# ================================================================ 6. screens
s = prs.slides.add_slide(BLANK)
slide_header(s, "الشاشات", "اللي المستخدم بيشوفه فعلاً")
foot = "لقطات حقيقية من التطبيق شغّال — مش موك أب"
textbox(s, Inches(0.7), Inches(1.45), SW - Inches(1.4), Inches(0.35),
        [foot], size=12, color=GREY, space_after=0)

shots = [
    ("docs/agile/screenshots/s1-dashboard-1366.png", "لوحة الاستقبال", "مواعيد اليوم + عدّادات + حالة فاضية واضحة"),
    ("docs/agile/screenshots/s1-booking-form-1366.png", "حجز كشف", "ساعات العمل بتظهر قبل الحفظ"),
    ("docs/agile/screenshots/s2-doctors-1366.png", "الأطباء", "سعر الكشف والتخصص والبحث"),
]
x = Inches(0.7)
for path, title, sub in shots:
    rect(s, x, Inches(1.95), Inches(3.8), Inches(3.55), fill=WHITE, line=LINE, radius=0.04)
    try:
        pic = s.shapes.add_picture(path, x + Inches(0.12), Inches(2.07),
                                   width=Inches(3.56))
        # crop the tall full-page capture to a card
        max_h = Inches(2.45)
        if pic.height > max_h:
            pic.crop_bottom = 1 - (max_h / pic.height)
            pic.height = max_h
    except Exception as e:
        textbox(s, x + Inches(0.2), Inches(2.4), Inches(3.4), Inches(0.5),
                ["(screenshot)"], size=12, color=GREY)
    textbox(s, x + Inches(0.15), Inches(4.62), Inches(3.5), Inches(0.35),
            [title], size=14, color=INK, bold=True, space_after=0)
    textbox(s, x + Inches(0.15), Inches(4.98), Inches(3.5), Inches(0.45),
            [sub], size=10, color=GREY, space_after=0)
    x += Inches(3.95)

textbox(s, Inches(0.7), Inches(5.85), SW - Inches(1.4), Inches(1.0), [
    ("وبُعدين على نفس الشاشة: 1366 بكسل لجهاز الاستقبال · 360 بكسل للموبايل — بدون سكرول أفقي.", {"size": 14, "color": GREY}),
], space_after=0)
footer(s, "نظام إدارة عيادة", 6)

# ================================================================ 7. security
s = prs.slides.add_slide(BLANK)
slide_header(s, "الأمان", "اللي محمي — واللي لسه مكشوف")

textbox(s, Inches(0.7), Inches(1.55), Inches(5.9), Inches(0.4),
        ["محمي فعلاً"], size=17, color=TEAL, bold=True, space_after=0)
for i, t in enumerate([
    "37 خاصية [Authorize] — الأذونات على السيرفر مش مخفية بالـ CSS",
    "[Bind] على كل POST — مفيش over-posting",
    "Anti-forgery token على كل POST",
    "فحص ملكية الصف: المريض يشوف مواعيده بس",
    "الغريب ياخد 404 مش 403 — مفيش استكشاف للـ ids",
]):
    y = Inches(2.05) + i * Inches(0.62)
    rect(s, Inches(0.7), y, Inches(5.9), Inches(0.52), fill=RGBColor(0xEC, 0xF7, 0xF4), line=None, radius=0.3)
    textbox(s, Inches(1.0), y + Inches(0.12), Inches(5.4), Inches(0.35), [t], size=12, color=INK, space_after=0)

textbox(s, Inches(6.85), Inches(1.55), Inches(5.8), Inches(0.4),
        ["مكشوف — ومكتوب في المستندات"], size=17, color=RED, bold=True, space_after=0)
for i, (t, tag) in enumerate([
    ("كلمة المرور 6 حروف بدون أرقام", "S-1"),
    ("مفيش lockout على المحاولات", "S-2"),
    ("مفيش unique index على الموعد", "S-3"),
    ("CreateRoles بيكتب في GET", "S-4"),
]):
    y = Inches(2.05) + i * Inches(0.62)
    rect(s, Inches(6.85), y, Inches(5.8), Inches(0.52), fill=RGBColor(0xFD, 0xEC, 0xEA), line=None, radius=0.3)
    textbox(s, Inches(7.15), y + Inches(0.12), Inches(4.6), Inches(0.35), [t], size=12, color=INK, space_after=0)
    chip(s, Inches(11.5), y + Inches(0.09), tag, RED, size=10)

textbox(s, Inches(0.7), Inches(5.55), SW - Inches(1.4), Inches(1.2), [
    ("المهم في المناقشة: الفجوة الأكبر مش في الكود — هي إن مفيش نسخة احتياطية مجدولة", {"size": 16, "color": INK, "bold": True}),
    ("لداتابيز العيادة. ده أخطر من كل الثغرات اللي فوق.", {"size": 16, "color": INK, "bold": True}),
], space_after=2)
footer(s, "نظام إدارة عيادة", 7)

# ================================================================ 8. testing
s = prs.slides.add_slide(BLANK)
slide_header(s, "الاختبار", "30 اختبار بدون داتابيز")

rect(s, Inches(0.7), Inches(1.6), Inches(4.3), Inches(3.2), fill=NAVY, radius=0.05)
textbox(s, Inches(1.0), Inches(1.75), Inches(3.7), Inches(0.4),
        ["dotnet test"], size=13, color=RGBColor(0x9C, 0xC4, 0xF5), bold=True,
        rtl=False, align=PP_ALIGN.LEFT, space_after=0)
textbox(s, Inches(1.0), Inches(2.2), Inches(3.7), Inches(2.4), [
    ("Passed!", {"size": 22, "color": RGBColor(0x7E, 0xE0, 0x9A), "bold": True, "rtl": False, "align": PP_ALIGN.LEFT}),
    ("Failed: 0", {"size": 15, "color": WHITE, "rtl": False, "align": PP_ALIGN.LEFT}),
    ("Passed: 30", {"size": 15, "color": WHITE, "rtl": False, "align": PP_ALIGN.LEFT}),
    ("Skipped: 0", {"size": 15, "color": WHITE, "rtl": False, "align": PP_ALIGN.LEFT}),
    ("Total: 30", {"size": 15, "color": WHITE, "rtl": False, "align": PP_ALIGN.LEFT}),
    ("Duration: 102 ms", {"size": 12, "color": RGBColor(0x8F, 0xA9, 0xC4), "rtl": False, "align": PP_ALIGN.LEFT}),
], space_after=4)
textbox(s, Inches(1.0), Inches(4.25), Inches(3.7), Inches(0.4),
        ["بدون SQL Server · بدون متصفح"], size=11, color=RGBColor(0x8F, 0xA9, 0xC4), space_after=0)

for i, (n, t, sub) in enumerate([
    ("20", "BookingRulesTests", "الماضي · الساعات · الراحة · الجمعة · التعارض · التعديل"),
    ("6", "CancellationRulesTests", "الملكية · الحالة · 404 بدل 403"),
    ("4", "RoleNamesTests", "أسماء الأدوار والترجمة"),
]):
    y = Inches(1.6) + i * Inches(1.12)
    rect(s, Inches(5.3), y, Inches(7.35), Inches(1.0), fill=LIGHT, line=LINE, radius=0.05)
    textbox(s, Inches(5.5), y + Inches(0.2), Inches(1.0), Inches(0.6),
            [n], size=28, color=BLUE, bold=True, space_after=0)
    textbox(s, Inches(6.6), y + Inches(0.12), Inches(5.8), Inches(0.35),
            [t], size=13, color=INK, bold=True, rtl=False, align=PP_ALIGN.LEFT, space_after=0)
    textbox(s, Inches(6.6), y + Inches(0.5), Inches(5.8), Inches(0.35),
            [sub], size=10, color=GREY, space_after=0)

textbox(s, Inches(0.7), Inches(5.1), SW - Inches(1.4), Inches(1.4), [
    ("+ 40 حالة اختبار يدوية موثّقة في docs/testing/test-cases.md مع خانة توقيع وتاريخ.", {"size": 14, "color": GREY}),
    ("والفجوة معروفة: الكنترولرز والـ Views مش مغطاة — محتاجة WebApplicationFactory + LocalDB (سبرنت 4).", {"size": 14, "color": GREY}),
], space_after=4)
footer(s, "نظام إدارة عيادة", 8)

# ================================================================ 9. agile
s = prs.slides.add_slide(BLANK)
slide_header(s, "إدارة المشروع", "4 سبرنتات · 12 قصة · وقرار فاشل في الريترو")

sprints = [
    ("S1", "حجز مبيغلطش", "القواعد برّه الكنترولر + 30 تست", TEAL, "منجز"),
    ("S2", "كل حد يشوف حقه", "مناطق الطبيب والمريض + الأدوار", TEAL, "منجز"),
    ("S3", "مكتب مريح", "فلترة · حالات فاضية · RTL على الموبايل", AMBER, "جاري"),
    ("S4", "آمن للعيادة", "unique index · كلمة مرور · نسخ احتياطي", GREY, "مخطط"),
]
y = Inches(1.62)
for code, goal, delivers, color, status in sprints:
    rect(s, Inches(0.7), y, Inches(8.6), Inches(0.95), fill=WHITE, line=LINE, radius=0.05)
    rect(s, Inches(0.7), y, Inches(0.09), Inches(0.95), fill=color)
    textbox(s, Inches(1.0), y + Inches(0.1), Inches(0.8), Inches(0.5),
            [code], size=20, color=color, bold=True, rtl=False, align=PP_ALIGN.LEFT, space_after=0)
    textbox(s, Inches(1.9), y + Inches(0.12), Inches(4.2), Inches(0.35),
            [goal], size=14, color=INK, bold=True, space_after=0)
    textbox(s, Inches(1.9), y + Inches(0.5), Inches(5.0), Inches(0.35),
            [delivers], size=10, color=GREY, space_after=0)
    textbox(s, Inches(7.6), y + Inches(0.3), Inches(1.5), Inches(0.35),
            [status], size=11, color=color, bold=True, space_after=0)
    y += Inches(1.05)

rect(s, Inches(9.65), Inches(1.62), Inches(3.0), Inches(4.1), fill=RGBColor(0xFD, 0xF3, 0xE7),
     line=RGBColor(0xF2, 0xDC, 0xBC), radius=0.05)
textbox(s, Inches(9.85), Inches(1.78), Inches(2.6), Inches(0.4),
        ["من الريترو"], size=13, color=AMBER, bold=True, space_after=0)
textbox(s, Inches(9.85), Inches(2.2), Inches(2.6), Inches(3.3), [
    ("القواعد اتكتبت", {"size": 11, "color": INK}),
    ("جوه الكنترولر", {"size": 11, "color": INK}),
    ("قبل التستات.", {"size": 11, "color": INK}),
    ("", {"size": 8}),
    ("القرار:", {"size": 11, "color": BLUE, "bold": True}),
    ("أي if معناها", {"size": 11, "color": INK}),
    ("«ده ممكن يحصل؟»", {"size": 11, "color": INK}),
    ("تتكتب في Services", {"size": 11, "color": INK}),
    ("قبل الكنترولر.", {"size": 11, "color": INK}),
], space_after=1)

textbox(s, Inches(0.7), Inches(6.2), Inches(8.6), Inches(0.9), [
    ("سرعة ~20 نقطة/سبرنت · كل قصة لها معايير قبول قابلة للاختبار", {"size": 13, "color": GREY}),
], space_after=0)
footer(s, "نظام إدارة عيادة", 9)

# ================================================================ 10. demo / next
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, SW, SH, fill=NAVY)
textbox(s, Inches(0.9), Inches(0.7), SW - Inches(1.8), Inches(0.4),
        ["الديمو · 4 دقايق"], size=13, color=RGBColor(0x9C, 0xC4, 0xF5), bold=True, space_after=0)
textbox(s, Inches(0.9), Inches(1.15), SW - Inches(1.8), Inches(0.9),
        ["اللي هيحصل على الشاشة"], size=34, color=WHITE, bold=True, space_after=0)

demo = [
    ("1", "تسجيل دخول الاستقبال", "الصفحة بتفتح على مواعيد اليوم"),
    ("2", "حجز موعد صحيح", "بانر أخضر والصف يظهر"),
    ("3", "اضغط F5", "مفيش تكرار — POST ثم redirect ثم GET"),
    ("4", "نفس الموعد تاني", "«هذا الموعد محجوز بالفعل»"),
    ("5", "الجمعة 17:15", "تلات رسائل مرة واحدة"),
    ("6", "دخول كمريض على /Admin", "AccessDenied مش 404"),
]
cy = Inches(2.3)
for i, (n, action, expect) in enumerate(demo):
    col = i % 2
    row = i // 2
    x = Inches(0.9) + col * Inches(6.2)
    y = cy + row * Inches(1.05)
    rect(s, x, y, Inches(0.45), Inches(0.45), fill=BLUE, radius=0.5)
    textbox(s, x, y + Inches(0.06), Inches(0.45), Inches(0.35),
            [n], size=13, color=WHITE, bold=True, align=PP_ALIGN.CENTER, rtl=False, space_after=0)
    textbox(s, x + Inches(0.6), y - Inches(0.02), Inches(5.4), Inches(0.35),
            [action], size=14, color=WHITE, bold=True, space_after=0)
    textbox(s, x + Inches(0.6), y + Inches(0.36), Inches(5.4), Inches(0.35),
            [expect], size=11, color=RGBColor(0x9C, 0xC4, 0xF5), space_after=0)

rect(s, Inches(0.9), Inches(6.45), Inches(11.5), Inches(0.02), fill=RGBColor(0x2A, 0x4A, 0x6B))
textbox(s, Inches(0.9), Inches(6.6), Inches(11.5), Inches(0.5), [
    ("الشغل كله على سطح المكتب في مجلد ClinicApp — دوبل كليك على RUN.cmd ويشتغل.", {"size": 13, "color": RGBColor(0xC7, 0xD9, 0xEE)}),
], space_after=0)

prs.save("docs/presentation/ClinicApp.pptx")
prs.save(r"C:\Users\HP\Desktop\ClinicApp.pptx")
print("slides:", len(prs.slides.__iter__.__self__._sldIdLst))
print("saved: docs/presentation/ClinicApp.pptx and Desktop\\ClinicApp.pptx")
