# The five diagram slides: four UML views and the Agile evidence page.
# Native PowerPoint shapes, so they stay editable and export cleanly.

from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

from pptx_kit import put, node, diamond, actor, connect, grid, polyline, FONT

NAVY  = RGBColor(0x0F, 0x1F, 0x33)
BLUE  = RGBColor(0x1F, 0x6F, 0xD1)
BLUE_BG = RGBColor(0xEC, 0xF3, 0xFD)
TEAL  = RGBColor(0x0E, 0x8C, 0x7D)
TEAL_BG = RGBColor(0xE8, 0xF6, 0xF3)
AMBER = RGBColor(0xD9, 0x84, 0x00)
AMBER_BG = RGBColor(0xFD, 0xF4, 0xE6)
RED   = RGBColor(0xC0, 0x39, 0x2B)
RED_BG = RGBColor(0xFD, 0xEC, 0xEA)
INK   = RGBColor(0x1B, 0x1F, 0x24)
GREY  = RGBColor(0x5A, 0x65, 0x70)
RULE  = RGBColor(0xD9, 0xDF, 0xE7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

SW, SH = Inches(13.333), Inches(7.5)
MARGIN = Inches(0.75)


def header(slide, kicker, title):
    put(slide, MARGIN, Inches(0.42), SW - 2 * MARGIN, Inches(0.3),
        kicker.upper(), size=10.5, color=BLUE, bold=True, after=0)
    put(slide, MARGIN, Inches(0.72), SW - 2 * MARGIN, Inches(0.66),
        title, size=29, color=INK, bold=True, after=0)


def footer(slide, number):
    put(slide, MARGIN, SH - Inches(0.42), Inches(8), Inches(0.24),
        "Clinic Management System", size=9, color=GREY, after=0)
    put(slide, SW - Inches(1.35), SH - Inches(0.42), Inches(0.6), Inches(0.24),
        str(number), size=9, color=GREY, align=PP_ALIGN.RIGHT, after=0)


# ---------------------------------------------------------------- use case
def use_case_slide(prs, number):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    header(s, "UML · 1 of 4", "Use Case diagram")

    bx, by, bw, bh = Inches(2.35), Inches(1.55), Inches(8.6), Inches(3.85)
    node(s, bx, by, bw, bh, "", fill=RGBColor(0xF9, 0xFB, 0xFE), line=BLUE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.02, line_w=1.3)
    put(s, bx, by + Inches(0.1), bw, Inches(0.26), "Clinic Management System",
        size=10, color=BLUE, bold=True, align=PP_ALIGN.CENTER, after=0)

    uc_w, uc_h = Inches(3.5), Inches(0.42)
    lx, rx = Inches(2.62), Inches(6.55)

    left = [("Sign in / register", 1.98), ("Browse doctors", 2.58),
            ("View my appointments", 3.18), ("Cancel my appointment", 3.78)]
    right = [("Book an appointment", 1.98),
             ("Validate the slot rules  «include»", 2.58),
             ("Reception dashboard", 3.18),
             ("Manage doctors and specializations", 3.78),
             ("Manage users and roles", 4.38)]

    pos = {}
    for t, y in left:
        node(s, lx, Inches(y), uc_w, uc_h, t, fill=WHITE, line=BLUE, size=9.5)
        pos[t] = (lx, lx + uc_w, Inches(y) + uc_h // 2)
    for t, y in right:
        node(s, rx, Inches(y), uc_w, uc_h, t, fill=WHITE, line=TEAL, size=9.5)
        pos[t] = (rx, rx + uc_w, Inches(y) + uc_h // 2)

    # actors: two on the left, three on the right, each next to its own column
    act = {
        "Visitor":   (Inches(1.15), Inches(2.05)),
        "Patient":   (Inches(1.15), Inches(3.6)),
        "Reception": (Inches(12.15), Inches(2.05)),
        "Doctor":    (Inches(12.15), Inches(3.45)),
        "Admin":     (Inches(12.15), Inches(4.6)),
    }

    def link_left(actor_name, uc_name):
        ax, ay = act[actor_name]
        left_edge, _, cy = pos[uc_name]
        connect(s, ax + Inches(0.16), ay + Inches(0.3), left_edge, cy,
                color=RGBColor(0x9A, 0xA5, 0xB1), width=0.9, arrow=False)

    def link_right(actor_name, uc_name):
        ax, ay = act[actor_name]
        _, right_edge, cy = pos[uc_name]
        connect(s, ax - Inches(0.16), ay + Inches(0.3), right_edge, cy,
                color=RGBColor(0x9A, 0xA5, 0xB1), width=0.9, arrow=False)

    link_left("Visitor", "Sign in / register")
    link_left("Patient", "Browse doctors")
    link_left("Patient", "View my appointments")
    link_left("Patient", "Cancel my appointment")
    link_right("Reception", "Book an appointment")
    link_right("Reception", "Reception dashboard")
    link_right("Doctor", "Reception dashboard")
    link_right("Admin", "Manage doctors and specializations")
    link_right("Admin", "Manage users and roles")

    for name, (x, y) in act.items():
        actor(s, x, y, name)

    # «include»: booking always validates the slot rules
    _, _, book_y = pos["Book an appointment"]
    _, _, val_y = pos["Validate the slot rules  «include»"]
    cx = rx + uc_w // 2
    connect(s, cx, book_y + Inches(0.21), cx, val_y - Inches(0.21),
            color=AMBER, width=1.2, arrow=True, dash="dash", size="sm")
    put(s, cx + Inches(0.1), book_y + Inches(0.24), Inches(1.2), Inches(0.22),
        "«include»", size=7, color=AMBER, bold=True, after=0)

    put(s, MARGIN, Inches(6.72), SW - 2 * MARGIN, Inches(0.26),
        "Authorization is enforced on the server (37 [Authorize] attributes); "
        "the diagram shows who may start each use case.",
        size=9, color=GREY, after=0)
    footer(s, number)
    return s


# ---------------------------------------------------------------- class
def class_slide(prs, number):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    header(s, "UML · 2 of 4", "Class diagram")

    def cls(x, y, w, h, name, attrs, color):
        node(s, x, y, w, h, "", fill=WHITE, line=color, radius=0.02)
        node(s, x, y, w, Inches(0.3), name, fill=color, line=color,
             size=9.5, bold=True, color=WHITE, radius=0.08)
        put(s, x + Inches(0.1), y + Inches(0.35), w - Inches(0.2), h - Inches(0.38),
            attrs, size=7, color=GREY, after=0, spacing=1.0)

    spec = cls(Inches(0.6), Inches(1.78), Inches(2.2), Inches(0.72),
               "Specialization", ["Id  ·  Name", "Description"], BLUE)
    doc = cls(Inches(3.4), Inches(1.78), Inches(2.6), Inches(1.0),
              "Doctor", ["Id  ·  Name  ·  Phone", "ConsultationFee  decimal(18,2)",
                         "ImageUrl?  ·  SpecializationId"], TEAL)
    app = cls(Inches(6.55), Inches(1.78), Inches(2.95), Inches(1.14),
              "Appointment", ["Id  ·  AppointmentDate", "Status  ·  Notes?  ·  Diagnosis?",
                              "DoctorId  FK", "PatientId  FK"], AMBER)
    setg = cls(Inches(9.95), Inches(1.78), Inches(2.6), Inches(0.86),
               "ClinicSettings", ["OpenTime  ·  CloseTime", "BreakStart?  ·  BreakEnd?",
                                  "WorkingDays  ·  SlotMinutes"], RGBColor(0x6B, 0x7A, 0x8C))
    usr = cls(Inches(3.4), Inches(4.3), Inches(2.6), Inches(0.72),
              "ApplicationUser", ["FullName  ·  Address", "DoctorId?  ·  PatientId?"], NAVY)
    pat = cls(Inches(6.55), Inches(4.3), Inches(2.95), Inches(0.72),
              "Patient", ["Id  ·  Name  ·  Phone", "Age  ·  Gender"], RED)

    # relations
    connect(s, Inches(2.8), Inches(2.14), Inches(3.4), Inches(2.14), arrow=False)
    connect(s, Inches(6.0), Inches(2.28), Inches(6.55), Inches(2.28), arrow=False)
    connect(s, Inches(8.0), Inches(2.92), Inches(8.0), Inches(4.3), arrow=False)
    connect(s, Inches(4.7), Inches(4.3), Inches(4.7), Inches(2.78), arrow=False, dash="dash")
    connect(s, Inches(6.0), Inches(4.66), Inches(6.55), Inches(4.66), arrow=False, dash="dash")

    for x, y, t in [
        (Inches(2.84), Inches(1.88), "1"),
        (Inches(2.84), Inches(2.19), "0..*"),
        (Inches(6.06), Inches(2.0), "1"),
        (Inches(6.06), Inches(2.34), "0..*"),
        (Inches(8.06), Inches(2.96), "1"),
        (Inches(8.06), Inches(4.1), "0..*"),
        (Inches(4.8), Inches(3.45), "0..1  ↕  0..1"),
    ]:
        put(s, x, y, Inches(1.3), Inches(0.2), t, size=6.5, color=GREY, after=0)

    put(s, MARGIN, Inches(5.45), SW - 2 * MARGIN, Inches(1.1), [
        ("Delete rules that matter", {"size": 9.5, "color": INK, "bold": True, "after": 2}),
        ("Specialization → Doctor and Doctor → Appointment are Restrict; Patient → Appointment is Cascade; "
         "deleting an account keeps the master row (SetNull).", {"size": 9.5, "color": GREY}),
    ])
    footer(s, number)
    return s


# ---------------------------------------------------------------- activity
def activity_slide(prs, number):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    header(s, "UML · 3 of 4", "Activity diagram — booking an appointment")

    cx, w = Inches(3.9), Inches(4.5)

    def step(y, text, h=0.42, fill=WHITE, line=BLUE):
        node(s, cx, Inches(y), w, Inches(h), text, fill=fill, line=line, size=9, radius=0.15)

    start = s.shapes.add_shape(MSO_SHAPE.OVAL, cx + w // 2 - Inches(0.15),
                               Inches(1.62), Inches(0.3), Inches(0.3))
    start.fill.solid(); start.fill.fore_color.rgb = NAVY
    start.line.fill.background(); start.shadow.inherit = False

    step(2.0, "Reception opens the booking form")
    step(2.55, "Form loads doctor list + clinic hours")
    step(3.1, "Reception types the patient details")
    step(3.65, "Server: does the doctor exist?")

    diamond(s, cx + Inches(1.1), Inches(4.2), Inches(2.3), Inches(0.7),
            "valid doctor?", fill=AMBER_BG, line=AMBER)

    step(5.05, "Validate every slot rule", fill=BLUE_BG, line=BLUE)
    diamond(s, cx + Inches(1.1), Inches(5.6), Inches(2.3), Inches(0.7),
            "any rule broken?", fill=AMBER_BG, line=AMBER)
    step(6.45, "One transaction: patient + appointment", fill=TEAL_BG, line=TEAL)

    mid = cx + w // 2
    for a, b in [(1.92, 2.0), (2.42, 2.55), (2.97, 3.1), (3.52, 3.65), (4.07, 4.2)]:
        connect(s, mid, Inches(a), mid, Inches(b), arrow=True, width=1.1)
    connect(s, mid, Inches(4.9), mid, Inches(5.05), arrow=True, width=1.1)
    connect(s, mid, Inches(5.47), mid, Inches(5.6), arrow=True, width=1.1)
    connect(s, mid, Inches(6.3), mid, Inches(6.45), arrow=True, width=1.1)

    # the two error exits
    ex = Inches(8.75)
    ew = Inches(3.55)
    node(s, ex, Inches(4.2), ew, Inches(0.7), "Add error on the doctor field",
         fill=RED_BG, line=RED, size=9)
    node(s, ex, Inches(5.6), ew, Inches(0.7), "Collect every message, return the same view",
         fill=RED_BG, line=RED, size=9)
    connect(s, cx + w, Inches(4.55), ex, Inches(4.55), color=RED, width=1.1)
    connect(s, cx + w, Inches(5.95), ex, Inches(5.95), color=RED, width=1.1)

    put(s, ex - Inches(0.38), Inches(4.28), Inches(0.34), Inches(0.2),
        "no", size=7.5, color=RED, bold=True, after=0)
    put(s, ex - Inches(0.38), Inches(5.68), Inches(0.34), Inches(0.2),
        "yes", size=7.5, color=RED, bold=True, after=0)

    # dashed return path, routed to the right of the error boxes
    lane = Inches(12.7)
    connect(s, ex + ew, Inches(5.95), lane, Inches(5.95), color=RED, width=1.0, arrow=False)
    connect(s, lane, Inches(5.95), lane, Inches(2.0), color=RED, width=1.0, arrow=False)
    connect(s, lane, Inches(2.0), cx + w, Inches(2.21), color=RED, width=1.0, arrow=True)

    put(s, Inches(0.75), Inches(2.0), Inches(2.5), Inches(0.9), [
        ("Happy path", {"size": 9, "color": TEAL, "bold": True, "after": 2}),
        ("validation passes, one SaveChanges, redirect to the list",
         {"size": 8, "color": GREY}),
    ])
    footer(s, number)
    return s


# ---------------------------------------------------------------- sequence
def sequence_slide(prs, number):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    header(s, "UML · 4 of 4", "Sequence diagram — sign in and land on the right area")

    heads = [("Browser", Inches(1.5)), ("Account", Inches(4.75)),
             ("SignInManager", Inches(7.9)), ("Identity tables", Inches(11.1))]
    bw = Inches(1.85)
    for name, x in heads:
        node(s, x - bw // 2, Inches(1.55), bw, Inches(0.4), name,
             fill=NAVY, line=NAVY, size=9, bold=True, color=WHITE, radius=0.1)

    for _, x in heads:
        connect(s, x, Inches(1.98), x, Inches(6.25), color=RGBColor(0xB6, 0xBF, 0xCA),
                width=0.9, dash="dash", arrow=False)

    messages = [
        ("Browser", "Account", "POST /Account/Login + anti-forgery token"),
        ("Account", "SignInManager", "PasswordSignInAsync(email, password)"),
        ("SignInManager", "Identity tables", "find user, check hash"),
        ("Identity tables", "SignInManager", "user + roles"),
        ("SignInManager", "Account", "Succeeded, cookie issued"),
        ("Account", "Browser", "302 to /Admin, /DoctorArea or /PatientArea"),
    ]

    xs = {name: x for name, x in heads}
    y = Inches(2.4)
    for i, (a, b, text) in enumerate(messages, start=1):
        x1, x2 = xs[a], xs[b]
        forward = x2 > x1
        connect(s, x1, y, x2, y, color=BLUE if forward else TEAL, width=1.2, arrow=True)
        put(s, min(x1, x2) + Inches(0.06), y - Inches(0.25), abs(x2 - x1) - Inches(0.12),
            Inches(0.22), f"{i}. {text}", size=7.5, color=INK, after=0,
            align=PP_ALIGN.LEFT if forward else PP_ALIGN.RIGHT)
        y += Inches(0.62)

    node(s, Inches(8.4), Inches(5.55), Inches(4.4), Inches(0.55),
         "Later requests decrypt the cookie — no database call",
         fill=BLUE_BG, line=BLUE, size=8.5, radius=0.08)

    put(s, MARGIN, Inches(6.5), SW - 2 * MARGIN, Inches(0.3),
        "The same shape covers booking and cancellation (docs/uml/sequence.md).",
        size=9, color=GREY, after=0)
    footer(s, number)
    return s


# ---------------------------------------------------------------- agile
def agile_evidence_slide(prs, number):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    header(s, "Agile evidence", "What the sprint actually produced")

    # ---- burndown
    gx, gy, gw, gh = Inches(0.9), Inches(1.95), Inches(5.5), Inches(2.55)
    grid(s, gx, gy, gw, gh, rows=4, cols=4)
    put(s, gx, gy - Inches(0.32), gw, Inches(0.26),
        "Sprint 1 burndown — 22 points over 5 days", size=9, color=INK, bold=True, after=0)

    polyline(s, [(gx, gy), (gx + gw, gy + gh)], color=RGBColor(0xB6, 0xBF, 0xCA), width=1.4)
    actual = [(gx, gy)]
    for i, frac in enumerate([0.24, 0.42, 0.62, 0.84], start=1):
        actual.append((gx + int(gw * i / 5), gy + int(gh * frac)))
    actual.append((gx + gw, gy + gh))
    polyline(s, actual, color=BLUE, width=2.4)
    for px, py in actual:
        d = s.shapes.add_shape(MSO_SHAPE.OVAL, px - Inches(0.042), py - Inches(0.042),
                               Inches(0.084), Inches(0.084))
        d.fill.solid(); d.fill.fore_color.rgb = BLUE
        d.line.fill.background(); d.shadow.inherit = False

    ly = gy + gh + Inches(0.14)
    connect(s, gx, ly + Inches(0.1), gx + Inches(0.34), ly + Inches(0.1),
            color=RGBColor(0xB6, 0xBF, 0xCA), width=1.4, arrow=False)
    put(s, gx + Inches(0.42), ly, Inches(1.1), Inches(0.24), "planned", size=8, color=GREY, after=0)
    connect(s, gx + Inches(1.55), ly + Inches(0.1), gx + Inches(1.89), ly + Inches(0.1),
            color=BLUE, width=2.2, arrow=False)
    put(s, gx + Inches(1.97), ly, Inches(0.9), Inches(0.24), "actual", size=8, color=GREY, after=0)

    # ---- committed vs delivered
    tx, ty = Inches(7.0), Inches(1.95)
    node(s, tx, ty, Inches(5.5), Inches(0.34), "Sprint 1 — committed vs delivered",
         fill=NAVY, line=NAVY, size=9, bold=True, color=WHITE, radius=0.06)
    rows = [
        ("US-01 Book an appointment", "5"),
        ("US-02 Refuse impossible slots", "5"),
        ("US-03 Refuse a double booking", "3"),
        ("US-04 Sign in, land on my area", "3"),
        ("US-05 Stay out of other roles", "3"),
        ("US-10 Reception dashboard", "3"),
    ]
    ry = ty + Inches(0.34)
    for name, pts in rows:
        node(s, tx, ry, Inches(5.5), Inches(0.32), "", fill=WHITE, line=RULE, radius=0.04)
        put(s, tx + Inches(0.12), ry + Inches(0.05), Inches(3.6), Inches(0.22),
            name, size=8, color=INK, after=0)
        put(s, tx + Inches(3.85), ry + Inches(0.05), Inches(0.65), Inches(0.22),
            pts, size=8, color=GREY, align=PP_ALIGN.RIGHT, after=0)
        put(s, tx + Inches(4.6), ry + Inches(0.05), Inches(0.75), Inches(0.22),
            "Done", size=8, color=TEAL, bold=True, align=PP_ALIGN.RIGHT, after=0)
        ry += Inches(0.35)

    # ---- artefacts
    put(s, MARGIN, Inches(5.15), Inches(5.9), Inches(0.26),
        "Artefacts that back the claims", size=10, color=INK, bold=True, after=0)
    put(s, MARGIN, Inches(5.45), Inches(5.9), Inches(1.4), [
        "docs/agile/PLAN.md — backlog, tasks, estimates, retrospective",
        "docs/agile/SPRINT-1-REVIEW.md — committed vs delivered",
        "docs/agile/SPRINT-1-RETRO.md — what went well, what did not",
        "git log — one commit per task, tagged per sprint",
        "hospital.Tests — 30 tests, the executable definition of done",
    ], size=8.5, color=GREY, after=3)

    node(s, Inches(7.0), Inches(5.05), Inches(5.5), Inches(1.35),
         "Retrospective, Sprint 1\n"
         "\"The rules were written inside the controller before the tests existed.\"\n"
         "Action: any rule goes to Services first.",
         fill=AMBER_BG, line=AMBER, size=8.5, radius=0.05, align=PP_ALIGN.LEFT, margins=0.18)
    footer(s, number)
    return s
