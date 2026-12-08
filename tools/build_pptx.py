# Builds the 10-slide English deck for the clinic project.
# Run from the repository root:  python tools/build_pptx.py
# Output: docs/presentation/ClinicApp.pptx and %USERPROFILE%\Desktop\ClinicApp.pptx

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

from pptx_diagrams import (use_case_slide, class_slide, activity_slide,
                           sequence_slide, agile_evidence_slide)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ------------------------------------------------------------------ palette
NAVY  = RGBColor(0x0F, 0x1F, 0x33)
BLUE  = RGBColor(0x1F, 0x6F, 0xD1)
SKY   = RGBColor(0x9C, 0xC4, 0xF5)
TEAL  = RGBColor(0x0E, 0x8C, 0x7D)
TEAL_BG = RGBColor(0xE8, 0xF6, 0xF3)
AMBER = RGBColor(0xD9, 0x84, 0x00)
AMBER_BG = RGBColor(0xFD, 0xF4, 0xE6)
RED   = RGBColor(0xC0, 0x39, 0x2B)
RED_BG = RGBColor(0xFC, 0xEC, 0xEA)
INK   = RGBColor(0x1B, 0x1F, 0x24)
GREY  = RGBColor(0x5A, 0x65, 0x70)
RULE  = RGBColor(0xD9, 0xDF, 0xE7)
LIGHT = RGBColor(0xF5, 0xF7, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Segoe UI"

prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]

MARGIN = Inches(0.75)


def para(tf, first=False):
    return tf.paragraphs[0] if first else tf.add_paragraph()


def put(slide, x, y, w, h, lines, *, size=16, color=INK, bold=False,
        align=PP_ALIGN.LEFT, spacing=1.1, after=4, anchor=MSO_ANCHOR.TOP,
        font=FONT, box=None):
    """lines: str or list of str or list of (text, overrides)."""
    shp = box or slide.shapes.add_textbox(x, y, w, h)
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0

    if isinstance(lines, str):
        lines = [lines]

    for i, item in enumerate(lines):
        text, opt = (item, {}) if isinstance(item, str) else item
        p = para(tf, i == 0)
        p.alignment = opt.get("align", align)
        p.line_spacing = opt.get("spacing", spacing)
        p.space_after = Pt(opt.get("after", after))
        r = p.add_run()
        r.text = text
        f = r.font
        f.name = opt.get("font", font)
        f.size = Pt(opt.get("size", size))
        f.bold = opt.get("bold", bold)
        f.color.rgb = opt.get("color", color)
    return shp


def box(slide, x, y, w, h, fill=None, line=None, radius=None):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    s = slide.shapes.add_shape(kind, x, y, w, h)
    if radius:
        s.adjustments[0] = radius
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(0.9)
    s.shadow.inherit = False
    s.text_frame.word_wrap = True
    return s


def header(slide, kicker, title):
    put(slide, MARGIN, Inches(0.42), SW - 2 * MARGIN, Inches(0.3),
        kicker.upper(), size=10.5, color=BLUE, bold=True, after=0)
    put(slide, MARGIN, Inches(0.72), SW - 2 * MARGIN, Inches(0.66),
        title, size=29, color=INK, bold=True, after=0)
    box(slide, MARGIN, Inches(1.44), Inches(0.82), Inches(0.045), fill=BLUE)


def footer(slide, number, note="Clinic Management System"):
    put(slide, MARGIN, SH - Inches(0.5), Inches(8), Inches(0.26),
        note, size=9, color=GREY, after=0)
    put(slide, SW - Inches(1.35), SH - Inches(0.5), Inches(0.6), Inches(0.26),
        str(number), size=9, color=GREY, align=PP_ALIGN.RIGHT, after=0)


def bullets(slide, x, y, w, items, *, size=14, color=INK, gap=0.46,
            dot=BLUE, dot_size=8):
    cy = y
    for item in items:
        d = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, cy + Inches(0.075),
                                   Inches(0.075), Inches(0.075))
        d.fill.solid(); d.fill.fore_color.rgb = dot
        d.line.fill.background(); d.shadow.inherit = False
        put(slide, x + Inches(0.22), cy, w - Inches(0.22), Inches(0.38),
            item, size=size, color=color, after=0)
        cy += Inches(gap)


# ============================================================ 1 — title
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, SW, SH, fill=NAVY)

put(s, MARGIN, Inches(0.78), Inches(7.4), Inches(0.3),
    "SOFTWARE ENGINEERING  ·  FINAL PROJECT", size=11.5, color=SKY, bold=True, after=0)
put(s, MARGIN, Inches(1.18), Inches(7.9), Inches(0.72),
    "Clinic Management System", size=44, color=WHITE, bold=True, after=0)
put(s, MARGIN, Inches(2.0), Inches(7.4), Inches(0.4),
    "Al Saleh Specialist Clinics", size=20, color=SKY, after=0)
box(s, MARGIN, Inches(2.62), Inches(1.15), Inches(0.05), fill=AMBER)

stack = ["ASP.NET Core MVC", "EF Core + SQL Server", "30 automated tests"]
cy = Inches(2.95)
for t in stack:
    put(s, MARGIN, cy, Inches(4.6), Inches(0.3), t, size=13.5, color=WHITE, after=0)
    cy += Inches(0.38)

put(s, MARGIN, Inches(4.55), Inches(7.3), Inches(1.0), [
    ("The problem", {"size": 12, "color": AMBER, "bold": True, "after": 6}),
    ("A clinic books by phone in a paper diary. The same slot gets booked twice, "
     "and patients are seen after closing because nobody checks the hours.",
     {"size": 13.5, "color": SKY}),
])

put(s, MARGIN, Inches(6.5), Inches(6), Inches(0.3),
    "Mahmoud Saleh  ·  2026", size=12, color=RGBColor(0x7C, 0x93, 0xAD), after=0)

# right panel: the three numbers that describe the deliverable
px, py, pw = Inches(9.05), Inches(1.18), Inches(3.5)
box(s, px, py, pw, Inches(3.55), fill=RGBColor(0x16, 0x2D, 0x47), radius=0.07)
stats = [("39", "functional requirements"), ("12", "non-functional"), ("30", "automated tests")]
sy = py + Inches(0.35)
for num, label in stats:
    put(s, px + Inches(0.35), sy, Inches(1.1), Inches(0.62), num, size=30, color=WHITE, bold=True, after=0)
    put(s, px + Inches(0.35), sy + Inches(0.52), Inches(2.8), Inches(0.3), label, size=10.5, color=SKY, after=0)
    sy += Inches(1.05)

# ============================================================ 2 — problem
s = prs.slides.add_slide(BLANK)
header(s, "The problem", "The paper diary has no rules")

colw = Inches(5.85)
left_x, right_x = MARGIN, MARGIN + colw + Inches(0.28)
top = Inches(1.72)

box(s, left_x, top, colw, Inches(0.52), fill=NAVY)
put(s, left_x + Inches(0.28), top + Inches(0.13), colw - Inches(0.5), Inches(0.3),
    "What happens at the desk", size=12.5, color=WHITE, bold=True, after=0)
box(s, right_x, top, colw, Inches(0.52), fill=RED)
put(s, right_x + Inches(0.28), top + Inches(0.13), colw - Inches(0.5), Inches(0.3),
    "What it costs the clinic", size=12.5, color=WHITE, bold=True, after=0)

rows = [
    ("The phone rings twice for one slot", "Two patients, one chair, one doctor"),
    ("The desk does not know the hours", "Consultations after closing or on Friday"),
    ("Patient details retyped every visit", "One file, four copies, two phone numbers"),
    ("No record of who changed what", "Mistakes travel without a trace"),
]
ry = top + Inches(0.56)
for i, (a, b) in enumerate(rows):
    bg = LIGHT if i % 2 == 0 else WHITE
    box(s, left_x, ry, colw, Inches(0.72), fill=bg, line=RULE)
    put(s, left_x + Inches(0.28), ry + Inches(0.2), colw - Inches(0.5), Inches(0.4),
        a, size=12.5, color=INK, after=0)
    box(s, right_x, ry, colw, Inches(0.72), fill=bg, line=RULE)
    put(s, right_x + Inches(0.28), ry + Inches(0.2), colw - Inches(0.5), Inches(0.4),
        b, size=12.5, color=GREY, after=0)
    ry += Inches(0.76)

put(s, MARGIN, Inches(5.5), SW - 2 * MARGIN, Inches(0.9), [
    ("The fix is not a better diary.", {"size": 20, "color": BLUE, "bold": True, "after": 4}),
    ("It is a diary that refuses the wrong entry.", {"size": 20, "color": BLUE, "bold": True}),
])
footer(s, 2)

# ============================================================ 3 — scope
s = prs.slides.add_slide(BLANK)
header(s, "Scope", "What we built, and what we refused on purpose")

half = Inches(5.75)
box(s, MARGIN, Inches(1.72), half, Inches(4.4), fill=TEAL_BG, line=RGBColor(0xC6, 0xE4, 0xDC), radius=0.05)
put(s, MARGIN + Inches(0.32), Inches(1.92), half - Inches(0.6), Inches(0.34),
    "In scope", size=16, color=TEAL, bold=True, after=0)
bullets(s, MARGIN + Inches(0.32), Inches(2.45), half - Inches(0.6), [
    "Booking, cancelling and rescheduling",
    "Three roles: admin, doctor, patient",
    "Opening hours, break and days off as data",
    "Reception dashboard: today's list, counters",
    "Arabic RTL interface, works offline",
], size=12.5, dot=TEAL)

x2 = MARGIN + half + Inches(0.4)
box(s, x2, Inches(1.72), half, Inches(4.4), fill=AMBER_BG, line=RGBColor(0xF0, 0xDB, 0xBB), radius=0.05)
put(s, x2 + Inches(0.32), Inches(1.92), half - Inches(0.6), Inches(0.34),
    "Out of scope, deliberately", size=16, color=AMBER, bold=True, after=0)
bullets(s, x2 + Inches(0.32), Inches(2.45), half - Inches(0.6), [
    "Invoices and online payment",
    "Laboratory, radiology, pharmacy stock",
    "SMS and WhatsApp reminders",
    "Mobile app and a public API",
    "Cloud hosting",
], size=12.5, dot=AMBER)

put(s, MARGIN, Inches(6.35), SW - 2 * MARGIN, Inches(0.4),
    "Every one of those is a real feature. None of them makes the booking rule correct.",
    size=13, color=GREY)
footer(s, 3)

# ============================================================ 4 — requirements
s = prs.slides.add_slide(BLANK)
header(s, "Analysis", "39 functional, 12 non-functional, all traceable")

cards = [
    ("39", "Functional requirements", "FR-01 to FR-39, each with\na priority and a way to verify it", BLUE),
    ("12", "Non-functional", "NFR-01 to NFR-12, each with\na measurement, not an adjective", TEAL),
    ("37", "Views, 9 controllers", "7 tables in one SQL Server\ndatabase", NAVY),
]
cx = MARGIN
cw = Inches(3.75)
for num, label, sub, color in cards:
    box(s, cx, Inches(1.7), cw, Inches(1.95), fill=LIGHT, line=RULE, radius=0.05)
    put(s, cx + Inches(0.28), Inches(1.82), Inches(1.4), Inches(0.6), num, size=34, color=color, bold=True, after=0)
    put(s, cx + Inches(0.28), Inches(2.48), cw - Inches(0.5), Inches(0.3), label, size=12.5, color=INK, bold=True, after=0)
    put(s, cx + Inches(0.28), Inches(2.82), cw - Inches(0.5), Inches(0.7), sub.split("\n"), size=10, color=GREY, after=1)
    cx += cw + Inches(0.19)

put(s, MARGIN, Inches(3.85), Inches(8), Inches(0.34),
    "The two requirements the whole project stands on", size=15, color=INK, bold=True)

hw = Inches(5.75)
for i, (code, name, body, color) in enumerate([
    ("FR-09", "Slot rules",
     "Rejected if the slot is in the past, outside opening hours, inside the break, or on a day off. "
     "Every broken rule is reported at once, not one at a time.", BLUE),
    ("FR-10", "No double booking",
     "Same doctor and same slot is refused. A cancelled appointment frees the slot; "
     "a completed one keeps it.", TEAL),
]):
    x = MARGIN + i * (hw + Inches(0.4))
    box(s, x, Inches(4.3), hw, Inches(1.28), fill=WHITE, line=color, radius=0.04)
    put(s, x + Inches(0.3), Inches(4.45), hw - Inches(0.6), Inches(0.28),
        f"{code}  ·  {name}", size=12.5, color=color, bold=True, after=0)
    put(s, x + Inches(0.3), Inches(4.78), hw - Inches(0.6), Inches(0.7),
        body, size=10.5, color=GREY, after=0)
footer(s, 4)

# ============================================================ 5 — architecture
s = prs.slides.add_slide(BLANK)
header(s, "Design", "Layers, and exactly where the rules live")

bw = Inches(2.75)
box(s, MARGIN, Inches(1.75), bw, Inches(0.95), fill=LIGHT, line=RULE, radius=0.08)
put(s, MARGIN + Inches(0.22), Inches(1.88), bw - Inches(0.44), Inches(0.3), "Browser", size=13, color=INK, bold=True, after=0)
put(s, MARGIN + Inches(0.22), Inches(2.2), bw - Inches(0.44), Inches(0.4), "Arabic RTL\nBootstrap 5", size=9.5, color=GREY, after=0)

sx, sy, sw_ = MARGIN + bw + Inches(0.3), Inches(1.75), Inches(5.15)
box(s, sx, sy, sw_, Inches(2.75), fill=RGBColor(0xEC, 0xF3, 0xFD), line=BLUE, radius=0.04)
put(s, sx + Inches(0.22), sy + Inches(0.12), sw_ - Inches(0.44), Inches(0.28),
    "ASP.NET Core MVC  ·  Kestrel :5177", size=11, color=BLUE, bold=True, after=0)
layers = [
    ("Controllers", "read data, map errors, return the view", WHITE, RULE),
    ("Services · BookingRules", "the rules — a pure function", RGBColor(0xFF, 0xF4, 0xD6), AMBER),
    ("Data · ApplicationDbContext", "EF Core", WHITE, RULE),
]
ly = sy + Inches(0.55)
for name, sub, fill, line in layers:
    box(s, sx + Inches(0.22), ly, sw_ - Inches(0.44), Inches(0.58), fill=fill, line=line, radius=0.06)
    put(s, sx + Inches(0.38), ly + Inches(0.07), sw_ - Inches(0.9), Inches(0.26), name, size=10.5, color=INK, bold=True, after=0)
    put(s, sx + Inches(0.38), ly + Inches(0.32), sw_ - Inches(0.9), Inches(0.24), sub, size=8.5, color=GREY, after=0)
    ly += Inches(0.68)

dx = sx + sw_ + Inches(0.3)
box(s, dx, Inches(1.75), Inches(2.55), Inches(0.95), fill=LIGHT, line=RULE, radius=0.08)
put(s, dx + Inches(0.2), Inches(1.88), Inches(2.15), Inches(0.3), "SQL Server", size=13, color=INK, bold=True, after=0)
put(s, dx + Inches(0.2), Inches(2.2), Inches(2.15), Inches(0.4), "AlSalehClinicsDb\n7 tables", size=9.5, color=GREY, after=0)

for ax in (MARGIN + bw + Inches(0.02), sx + sw_ + Inches(0.02)):
    a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, ax, Inches(2.12), Inches(0.24), Inches(0.18))
    a.fill.solid(); a.fill.fore_color.rgb = RGBColor(0x9A, 0xA5, 0xB1)
    a.line.fill.background(); a.shadow.inherit = False

put(s, MARGIN, Inches(4.78), SW - 2 * MARGIN, Inches(0.3),
    "Why the rules sit in Services and not in a controller", size=15.5, color=INK, bold=True)

cw3 = Inches(3.78)
for i, (t, d) in enumerate([
    ("Pure", "Takes \"now\" as a parameter, never reads the clock"),
    ("Testable", "30 tests in 100 ms with no database, no server"),
    ("Complete", "Returns every broken rule, not the first one"),
]):
    x = MARGIN + i * (cw3 + Inches(0.2))
    box(s, x, Inches(5.22), cw3, Inches(1.15), fill=WHITE, line=RULE, radius=0.05)
    put(s, x + Inches(0.26), Inches(5.38), cw3 - Inches(0.5), Inches(0.28), t, size=12.5, color=BLUE, bold=True, after=0)
    put(s, x + Inches(0.26), Inches(5.7), cw3 - Inches(0.5), Inches(0.6), d, size=9.5, color=GREY, after=0)
footer(s, 5)

# ============================================== 6-9 — the four UML views
use_case_slide(prs, 6)
class_slide(prs, 7)
activity_slide(prs, 8)
sequence_slide(prs, 9)

# ============================================================ 10 — screens
s = prs.slides.add_slide(BLANK)
header(s, "The product", "Real screenshots from the running app")

shots = [
    ("docs/agile/screenshots/s1-dashboard-1366.png", "Reception dashboard",
     "Today's list, counters, and an honest empty state"),
    ("docs/agile/screenshots/s1-booking-form-1366.png", "Book an appointment",
     "The clinic hours are visible before submitting"),
    ("docs/agile/screenshots/s2-doctors-1366.png", "Doctors",
     "Fee, phone, specialization, live search"),
]
cx = MARGIN
cwid = Inches(3.78)
for path, title, sub in shots:
    full = os.path.join(ROOT, path)
    box(s, cx, Inches(1.72), cwid, Inches(3.5), fill=WHITE, line=RULE, radius=0.03)
    if os.path.exists(full):
        pic = s.shapes.add_picture(full, cx + Inches(0.1), Inches(1.82), width=cwid - Inches(0.2))
        cap = Inches(2.45)
        if pic.height > cap:
            pic.crop_bottom = 1 - (cap / pic.height)
            pic.height = cap
    put(s, cx + Inches(0.18), Inches(4.42), cwid - Inches(0.36), Inches(0.28),
        title, size=12.5, color=INK, bold=True, after=0)
    put(s, cx + Inches(0.18), Inches(4.72), cwid - Inches(0.36), Inches(0.6),
        sub, size=9.5, color=GREY, after=0)
    cx += cwid + Inches(0.19)

put(s, MARGIN, Inches(5.72), SW - 2 * MARGIN, Inches(0.7), [
    ("Captured from the running application, not a mock-up — and at two widths:",
     {"size": 12, "color": INK, "after": 3}),
    ("1366 px for the reception desk, 360 px for a phone, with no horizontal scrolling.",
     {"size": 12, "color": GREY}),
])
footer(s, 10)

# ============================================================ 11 — security
s = prs.slides.add_slide(BLANK)
header(s, "Security", "What is protected, and what is still open")

halfw = Inches(5.7)
box(s, MARGIN, Inches(1.7), halfw, Inches(3.35), fill=TEAL_BG, line=RGBColor(0xC6, 0xE4, 0xDC), radius=0.05)
put(s, MARGIN + Inches(0.3), Inches(1.86), halfw - Inches(0.6), Inches(0.32),
    "Protected", size=15, color=TEAL, bold=True, after=0)
bullets(s, MARGIN + Inches(0.3), Inches(2.35), halfw - Inches(0.6), [
    "37 [Authorize] attributes — decided on the server",
    "[Bind] on every POST stops over-posting",
    "Anti-forgery token on every POST",
    "Row ownership: a patient sees only their own",
    "Strangers get 404, not 403 — ids cannot be probed",
], size=11, dot=TEAL, gap=0.5)

x2 = MARGIN + halfw + Inches(0.35)
box(s, x2, Inches(1.7), halfw, Inches(3.35), fill=RED_BG, line=RGBColor(0xF0, 0xD4, 0xD0), radius=0.05)
put(s, x2 + Inches(0.3), Inches(1.86), halfw - Inches(0.6), Inches(0.32),
    "Open, and written down", size=15, color=RED, bold=True, after=0)

gaps = [
    ("Password only needs 6 characters", "S-1"),
    ("No lockout on repeated failures", "S-2"),
    ("No unique index on the slot", "S-3"),
    ("A GET that writes (CreateRoles)", "S-4"),
]
gy = Inches(2.38)
for text, tag in gaps:
    put(s, x2 + Inches(0.3), gy, halfw - Inches(1.15), Inches(0.3), text, size=11, color=INK, after=0)
    tb = put(s, x2 + halfw - Inches(0.95), gy, Inches(0.62), Inches(0.26),
             tag, size=9, color=RED, bold=True, align=PP_ALIGN.RIGHT, after=0)
    gy += Inches(0.52)

put(s, MARGIN, Inches(5.3), SW - 2 * MARGIN, Inches(1.1), [
    ("The largest risk is not in the code.", {"size": 16, "color": INK, "bold": True, "after": 4}),
    ("There is no scheduled backup of the clinic database yet. That is more dangerous "
     "than every item on the right.", {"size": 12.5, "color": GREY}),
])
footer(s, 11)

# ============================================================ 12 — testing
s = prs.slides.add_slide(BLANK)
header(s, "Testing", "30 tests that need no database")

box(s, MARGIN, Inches(1.7), Inches(4.15), Inches(3.0), fill=NAVY, radius=0.04)
put(s, MARGIN + Inches(0.3), Inches(1.86), Inches(3.5), Inches(0.28),
    "$ dotnet test", size=10, color=SKY, font="Consolas", after=0)
put(s, MARGIN + Inches(0.3), Inches(2.24), Inches(3.55), Inches(2.2), [
    ("Passed!", {"size": 19, "color": RGBColor(0x7B, 0xDE, 0x9B), "bold": True, "after": 6}),
    ("Failed:   0", {"size": 12, "color": WHITE}),
    ("Passed:  30", {"size": 12, "color": WHITE}),
    ("Skipped:  0", {"size": 12, "color": WHITE}),
    ("Total:   30", {"size": 12, "color": WHITE}),
    ("Duration: 102 ms", {"size": 10.5, "color": RGBColor(0x8F, 0xA9, 0xC4)}),
], font="Consolas", after=2)
put(s, MARGIN + Inches(0.3), Inches(4.28), Inches(3.6), Inches(0.3),
    "No SQL Server. No browser.", size=9.5, color=SKY, after=0)

rx = MARGIN + Inches(4.55)
for i, (n, name, what) in enumerate([
    ("20", "BookingRulesTests", "past, hours, break, Friday, conflict, self-edit"),
    ("6", "CancellationRulesTests", "ownership, status, 404 instead of 403"),
    ("4", "RoleNamesTests", "role names and their Arabic labels"),
]):
    y = Inches(1.7) + i * Inches(1.02)
    box(s, rx, y, Inches(7.15), Inches(0.9), fill=LIGHT, line=RULE, radius=0.04)
    put(s, rx + Inches(0.22), y + Inches(0.16), Inches(0.85), Inches(0.5), n, size=25, color=BLUE, bold=True, after=0)
    put(s, rx + Inches(1.15), y + Inches(0.1), Inches(5.7), Inches(0.28), name, size=11.5, color=INK, bold=True, after=0)
    put(s, rx + Inches(1.15), y + Inches(0.42), Inches(5.7), Inches(0.3), what, size=9.5, color=GREY, after=0)

put(s, MARGIN, Inches(5.05), SW - 2 * MARGIN, Inches(1.2), [
    ("Plus 40 manual test cases with a sign-off column, in docs/testing/test-cases.md.",
     {"size": 12, "color": INK, "after": 4}),
    ("Known gap: controllers and views are not covered. That needs "
     "WebApplicationFactory with LocalDB — scheduled for Sprint 4.", {"size": 12, "color": GREY}),
])
footer(s, 12)

# ============================================================ 13 — process
s = prs.slides.add_slide(BLANK)
header(s, "Process", "Four sprints, twelve stories, one failed decision")

sprints = [
    ("S1", "A booking that cannot be wrong", "Rules out of the controller + 30 tests", TEAL, "Done"),
    ("S2", "Everyone sees only their own", "Doctor and patient areas, roles", TEAL, "Done"),
    ("S3", "A desk that is pleasant to use", "Filters, empty states, phone layout", AMBER, "In progress"),
    ("S4", "Safe enough for a clinic network", "Unique index, password policy, backups", GREY, "Planned"),
]
y = Inches(1.72)
for code, goal, delivers, color, status in sprints:
    box(s, MARGIN, y, Inches(8.35), Inches(0.92), fill=WHITE, line=RULE, radius=0.04)
    box(s, MARGIN, y, Inches(0.08), Inches(0.92), fill=color)
    put(s, MARGIN + Inches(0.28), y + Inches(0.12), Inches(0.6), Inches(0.4),
        code, size=17, color=color, bold=True, after=0)
    put(s, MARGIN + Inches(1.0), y + Inches(0.1), Inches(5.6), Inches(0.3),
        goal, size=12, color=INK, bold=True, after=0)
    put(s, MARGIN + Inches(1.0), y + Inches(0.44), Inches(5.8), Inches(0.3),
        delivers, size=9.5, color=GREY, after=0)
    put(s, MARGIN + Inches(7.0), y + Inches(0.3), Inches(1.2), Inches(0.3),
        status, size=10, color=color, bold=True, align=PP_ALIGN.RIGHT, after=0)
    y += Inches(1.0)

rx = MARGIN + Inches(8.75)
box(s, rx, Inches(1.72), Inches(2.95), Inches(3.3), fill=AMBER_BG, line=RGBColor(0xF0, 0xDB, 0xBB), radius=0.05)
put(s, rx + Inches(0.26), Inches(1.88), Inches(2.45), Inches(0.3),
    "From the retrospective", size=11, color=AMBER, bold=True, after=0)
put(s, rx + Inches(0.26), Inches(2.3), Inches(2.45), Inches(3.0), [
    ("\"The rules were written", {"size": 10.5, "color": INK}),
    ("inside the controller", {"size": 10.5, "color": INK}),
    ("before the tests existed.\"", {"size": 10.5, "color": INK}),
    ("", {"size": 6}),
    ("Action we adopted:", {"size": 10.5, "color": BLUE, "bold": True}),
    ("any if that answers", {"size": 10.5, "color": INK}),
    ("\"can this happen?\"", {"size": 10.5, "color": INK}),
    ("goes to Services first.", {"size": 10.5, "color": INK}),
], after=1)

put(s, MARGIN, Inches(6.0), Inches(8.35), Inches(0.4),
    "Roughly 20 points per sprint · every story carries testable acceptance criteria",
    size=11, color=GREY)
footer(s, 13)

# ============================================================ 14 — agile evidence
agile_evidence_slide(prs, 14)

# ============================================================ 15 — demo
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, SW, SH, fill=NAVY)
put(s, MARGIN, Inches(0.72), Inches(8), Inches(0.3),
    "LIVE DEMO  ·  4 MINUTES", size=11, color=SKY, bold=True, after=0)
put(s, MARGIN, Inches(1.08), Inches(9), Inches(0.6),
    "What happens on the screen", size=30, color=WHITE, bold=True, after=0)

steps = [
    ("1", "Sign in as reception", "The dashboard opens on today's appointments"),
    ("2", "Book a valid slot", "Green banner, the row appears"),
    ("3", "Press F5", "No duplicate — POST, redirect, GET"),
    ("4", "Book the same slot again", "\"This slot is already booked for this doctor\""),
    ("5", "Friday at 17:15", "Three messages at once: day off, break, conflict"),
    ("6", "Open /Admin as a patient", "AccessDenied, not a 404"),
]
for i, (n, action, expect) in enumerate(steps):
    col, row = i % 2, i // 2
    x = MARGIN + col * Inches(6.1)
    y = Inches(2.05) + row * Inches(1.15)
    c = s.shapes.add_shape(MSO_SHAPE.OVAL, x, y, Inches(0.4), Inches(0.4))
    c.fill.solid(); c.fill.fore_color.rgb = BLUE
    c.line.fill.background(); c.shadow.inherit = False
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = n
    r.font.name = FONT; r.font.size = Pt(11); r.font.bold = True; r.font.color.rgb = WHITE
    put(s, x + Inches(0.55), y - Inches(0.03), Inches(5.3), Inches(0.3),
        action, size=13, color=WHITE, bold=True, after=0)
    put(s, x + Inches(0.55), y + Inches(0.33), Inches(5.3), Inches(0.34),
        expect, size=10.5, color=SKY, after=0)

box(s, MARGIN, Inches(5.95), SW - 2 * MARGIN, Inches(0.02), fill=RGBColor(0x27, 0x44, 0x63))
put(s, MARGIN, Inches(6.15), SW - 2 * MARGIN, Inches(0.4),
    "Everything runs from one folder: double-click RUN.cmd.",
    size=12, color=RGBColor(0xC7, 0xD9, 0xEE), after=0)

# ------------------------------------------------------------------ save
out_repo = os.path.join(ROOT, "docs", "presentation", "ClinicApp.pptx")
os.makedirs(os.path.dirname(out_repo), exist_ok=True)
prs.save(out_repo)

desktop = os.path.join(os.path.expanduser("~"), "Desktop", "ClinicApp.pptx")
prs.save(desktop)

print("slides:", len(prs.slides._sldIdLst))
print("saved:", out_repo)
print("saved:", desktop)
