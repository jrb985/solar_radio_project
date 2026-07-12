"""
Builds: DIY Portable Solar Antenna -- a build blueprint.

Geometry and detectability come from antenna_design.py / horn_design.py.
Prices marked VERIFIED were confirmed against a vendor page; those marked EST.
are estimates and are labelled as such in the deck itself.
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

HERE = Path(__file__).parent
ART = HERE / "charts" / "antenna"
OUTFILE = HERE / "Antenna-Build-Blueprint.pptx"

SURFACE  = RGBColor(0x1A, 0x1A, 0x19)
PLANE    = RGBColor(0x0D, 0x0D, 0x0D)
INK      = RGBColor(0xFF, 0xFF, 0xFF)
INK_2    = RGBColor(0xC3, 0xC2, 0xB7)
MUTED    = RGBColor(0x89, 0x87, 0x81)
RULE     = RGBColor(0x38, 0x38, 0x35)

BLUE     = RGBColor(0x39, 0x87, 0xE5)
AQUA     = RGBColor(0x19, 0x9E, 0x70)
YELLOW   = RGBColor(0xC9, 0x85, 0x00)
VIOLET   = RGBColor(0x90, 0x85, 0xE9)
RED      = RGBColor(0xE6, 0x67, 0x67)

GOOD     = RGBColor(0x0C, 0xA3, 0x0C)
WARNING  = RGBColor(0xFA, 0xB2, 0x19)
CRITICAL = RGBColor(0xD0, 0x3B, 0x3B)

FONT = "Segoe UI"
W, H = Inches(13.333), Inches(7.5)

prs = Presentation()
prs.slide_width, prs.slide_height = W, H
BLANK = prs.slide_layouts[6]


def slide(bg=SURFACE):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = bg
    return s


def box(s, x, y, w, h):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    return tf


def para(tf, text, size, color=INK, bold=False, italic=False, first=False,
         space_before=0, space_after=0, align=PP_ALIGN.LEFT, line=None):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    if line:
        p.line_spacing = line
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    r.font.name = FONT
    return p


def rect(s, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    sh.shadow.inherit = False
    sh.text_frame.word_wrap = True
    return sh


def header(s, kicker, title, sub=None, accent=BLUE):
    rect(s, 0.7, 0.62, 0.055, 0.42, accent)
    tf = box(s, 0.95, 0.58, 11.9, 0.5)
    para(tf, kicker.upper(), 11.5, accent, bold=True, first=True)
    tf2 = box(s, 0.95, 0.92, 11.9, 0.7)
    para(tf2, title, 30, INK, bold=True, first=True)
    if sub:
        tf3 = box(s, 0.95, 1.62, 11.7, 0.5)
        para(tf3, sub, 14, MUTED, first=True)


def footer(s, n, note=""):
    tf = box(s, 0.95, 6.95, 11.0, 0.3)
    para(tf, note, 9.5, MUTED, first=True)
    tf2 = box(s, 12.0, 6.95, 0.6, 0.3)
    para(tf2, str(n), 9.5, MUTED, first=True, align=PP_ALIGN.RIGHT)


def art_slide(kicker, title, sub, png, accent, n, note=""):
    s = slide()
    header(s, kicker, title, sub, accent)
    s.shapes.add_picture(str(ART / png), Inches(0.7), Inches(2.32),
                         width=Inches(11.93))
    footer(s, n, note)
    return s


def bullets(s, x, y, w, items, size=14, gap=9, dot=BLUE):
    tf = box(s, x, y, w, 4.0)
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = 1.22
        r = p.add_run(); r.text = "— "
        r.font.size = Pt(size); r.font.color.rgb = dot
        r.font.name = FONT; r.font.bold = True
        if isinstance(it, tuple):
            lead, rest = it
            r = p.add_run(); r.text = lead
            r.font.size = Pt(size); r.font.color.rgb = INK
            r.font.name = FONT; r.font.bold = True
            r = p.add_run(); r.text = rest
            r.font.size = Pt(size); r.font.color.rgb = INK_2; r.font.name = FONT
        else:
            r = p.add_run(); r.text = it
            r.font.size = Pt(size); r.font.color.rgb = INK_2; r.font.name = FONT
    return tf


def _borders(cell):
    from pptx.oxml.ns import qn
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        for old in tcPr.findall(qn(tag)):
            tcPr.remove(old)
        ln = tcPr.makeelement(qn(tag), {"w": "9525", "cap": "flat",
                                        "cmpd": "sng", "algn": "ctr"})
        fill = ln.makeelement(qn("a:solidFill"), {})
        clr = fill.makeelement(qn("a:srgbClr"), {"val": "383835"})
        fill.append(clr)
        ln.append(fill)
        tcPr.append(ln)


def table(s, x, y, w, rows, col_w, head_color=BLUE, size=11.5, rh=0.34):
    nr, nc = len(rows), len(rows[0])
    tbl = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w),
                             Inches(rh * nr)).table
    tbl.first_row = False
    tbl.horz_banding = False
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(rh)
        for j, val in enumerate(row):
            c = tbl.cell(i, j)
            c.text = ""
            c.margin_left = Inches(0.10)
            c.margin_right = Inches(0.06)
            c.margin_top = Inches(0.03)
            c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            c.fill.fore_color.rgb = SURFACE if i == 0 else (
                PLANE if i % 2 else SURFACE)
            _borders(c)
            p = c.text_frame.paragraphs[0]
            txt, col, bold = val, INK_2, False
            if isinstance(val, tuple):
                txt, col = val
            if i == 0:
                col, bold = head_color, True
            elif j == 0:
                col, bold = INK, True
            r = p.add_run()
            r.text = str(txt)
            r.font.size = Pt(size if i else size - 0.5)
            r.font.bold = bold
            r.font.color.rgb = col
            r.font.name = FONT
    return tbl


def statcard(s, x, y, w, h, value, label, note, color):
    rect(s, x, y, w, h, PLANE)
    rect(s, x, y, 0.045, h, color)
    tf = box(s, x + 0.28, y + 0.20, w - 0.45, h - 0.3)
    para(tf, value, 28, color, bold=True, first=True)
    para(tf, label, 12.5, INK, bold=True, space_before=3)
    para(tf, note, 10.5, MUTED, space_before=2, line=1.15)


N = 0
def nxt():
    global N
    N += 1
    return N


# ============================================================================
# 1. TITLE
# ============================================================================
s = slide(PLANE)
rect(s, 0, 0, 0.16, 7.5, AQUA)
tf = box(s, 1.1, 2.05, 11.0, 0.4)
para(tf, "BUILD BLUEPRINT  ·  JULY 2026", 13, AQUA, bold=True, first=True)
tf = box(s, 1.1, 2.55, 11.2, 1.8)
para(tf, "A solar antenna you can", 38, INK_2, first=True)
para(tf, "carry in a laptop bag", 50, INK, bold=True, line=0.95)
tf = box(s, 1.1, 4.5, 10.6, 1.1)
para(tf, "A flat-pack 1420 MHz horn: cut plan, feed design, bill of materials, "
         "and where to actually buy the parts.", 17, INK_2, first=True, line=1.3)
rect(s, 1.1, 5.9, 3.2, 0.035, RULE)
tf = box(s, 1.1, 6.2, 11.0, 0.4)
para(tf, "7 flat panels  ·  0.58 m² of metal  ·  $150 – $225  ·  no welding, "
         "no machining", 12, MUTED, first=True)


# ============================================================================
# 2. THE CORRECTION
# ============================================================================
s = slide()
header(s, "read this first", "A correction to the feasibility deck",
       "I specified a '20 dBi horn, ~40 cm'. Those are not the same antenna, and "
       "the difference matters.", CRITICAL)

rect(s, 0.7, 2.45, 5.85, 1.95, PLANE)
rect(s, 0.7, 2.45, 0.045, 1.95, CRITICAL)
tf = box(s, 1.0, 2.68, 5.3, 1.6)
para(tf, "WHAT WAS WRONG", 11, CRITICAL, bold=True, first=True)
para(tf, "20 dBi needs an 83 × 83 cm mouth.", 16, INK, bold=True,
     space_before=6, line=1.15)
para(tf, "Horn gain is set by aperture: G = 0.51 · 4πA/λ². To reach 20 dBi at "
         "λ=21 cm you need 0.70 m² of mouth. That is a car-boot antenna, not a "
         "backpack one. The 54% figure assumed it.", 12.5, INK_2,
     space_before=6, line=1.25)

rect(s, 6.78, 2.45, 5.87, 1.95, PLANE)
rect(s, 6.78, 2.45, 0.045, 1.95, GOOD)
tf = box(s, 7.08, 2.68, 5.3, 1.6)
para(tf, "WHAT IS ACTUALLY TRUE", 11, GOOD, bold=True, first=True)
para(tf, "A 50 × 40 cm horn gives 14.6 dBi — and 15.6%.", 16, INK, bold=True,
     space_before=6, line=1.15)
para(tf, "That is still 16× the gain-drift floor. The detection is completely "
         "safe. You lose margin, not the result — and you gain an antenna that "
         "genuinely packs flat.", 12.5, INK_2, space_before=6, line=1.25)

rect(s, 0.7, 4.65, 11.95, 1.75, PLANE)
rect(s, 0.7, 4.65, 0.045, 1.75, AQUA)
tf = box(s, 1.0, 4.88, 11.4, 1.4)
para(tf, "WHY THIS STILL COMFORTABLY WORKS", 11, AQUA, bold=True, first=True)
para(tf, "The Sun is not a hard target — it is the loudest thing in the radio sky.",
     16, INK, bold=True, space_before=6)
para(tf, "A published build (RTL-SDR + WiFi grid dish + SAWbird, $179) detects "
         "the galactic HYDROGEN LINE — a far weaker signal than the Sun. If that "
         "rig sees H-line, a solar detection is over-determined. We are not "
         "operating near any edge.", 12.5, INK_2, space_before=5, line=1.25)
footer(s, nxt(), "Recomputed in horn_design.py. The first deck's charts are unchanged and still correct FOR a 20 dBi antenna.")


# ============================================================================
# 3. REQUIREMENTS
# ============================================================================
s = slide()
header(s, "the brief", "What the antenna has to do",
       "Four constraints. Everything downstream is a consequence.", BLUE)

statcard(s, 0.7, 2.45, 2.92, 1.95, "> 3%", "Beat the drift floor",
         "The RTL-SDR wanders ~1% over minutes. The Sun must be several times "
         "that, or it is invisible.", AQUA)
statcard(s, 3.79, 2.45, 2.92, 1.95, "< 60 cm", "Longest packed piece",
         "Must fit a laptop bag or a daypack. This is the binding constraint.",
         BLUE)
statcard(s, 6.88, 2.45, 2.92, 1.95, "1 person", "Deploy solo",
         "No mast raising, no guy wires, no second pair of hands. Tripod and go.",
         VIOLET)
statcard(s, 9.97, 2.45, 2.68, 1.95, "< $250", "All in",
         "Including the SDR and the LNA, not just the metal.", YELLOW)

rect(s, 0.7, 4.65, 11.95, 1.75, PLANE)
tf = box(s, 1.0, 4.85, 11.4, 1.45)
para(tf, "THE ONE THAT DECIDES EVERYTHING", 11, YELLOW, bold=True, first=True)
para(tf, "Packed length < 60 cm rules out the dish and rules in the horn.", 16,
     INK, bold=True, space_before=6)
para(tf, "A 60 cm satellite dish performs better (23.8% vs 15.6%) and can be "
         "free — but it is a rigid parabola that will never fold. A pyramidal "
         "horn is four flat plates. It is the only high-gain shape that packs "
         "flat, and that single fact picks the design.", 12.5, INK_2,
     space_before=5, line=1.25)
footer(s, nxt())


# ============================================================================
# 4. CANDIDATES
# ============================================================================
art_slide("the options", "Six antennas, scored honestly",
          "Signal strength against the drift floor, annotated with how big the "
          "thing actually is when packed.",
          "d1_candidates.png", BLUE, nxt(),
          "The 'cantenna' is included to show where the floor is — at 0.7% it sits BELOW the drift floor and cannot work.")


# ============================================================================
# 5. THE PICK
# ============================================================================
s = slide()
header(s, "the design", "Flat-pack pyramidal horn, 50 × 40 cm",
       "Four trapezoids, a small back box, and one solder joint.", AQUA)

statcard(s, 0.7, 2.45, 2.92, 1.9, "14.6 dBi", "Gain",
         "From a 0.20 m² mouth at 51% aperture efficiency.", AQUA)
statcard(s, 3.79, 2.45, 2.92, 1.9, "15.6%", "Quiet-Sun signal",
         "Of system temperature — 16× the gain-drift floor.", GOOD)
statcard(s, 6.88, 2.45, 2.92, 1.9, "20.3 K", "Antenna temp rise",
         "On a ~130 K system. Large and unambiguous.", BLUE)
statcard(s, 9.97, 2.45, 2.68, 1.9, "~3 cm", "Packed thickness",
         "Seven flat plates in a stack. Bolts on site in ~10 min.", VIOLET)

rows = [
    ["Parameter", "Value", "Where it comes from"],
    ["Wavelength λ", "21.1 cm", "c / 1420 MHz"],
    ["Mouth (aperture)", "50 × 40 cm", "Chosen: the largest that still packs flat"],
    ["Throat", "16.5 × 8.25 cm", "WR-650 waveguide — the standard guide for 1.12–1.7 GHz"],
    ["Flare (axial) length", "39 cm", "a² / 3λ — near-optimum gain for this mouth"],
    ["Guide wavelength λg", "27.5 cm", "λ / √(1 − (λ/λc)²), λc = 2 × 16.5 cm"],
    ["Probe length", "5.3 cm", "λ/4 monopole — trim to tune"],
    ["Probe from back short", "6.9 cm", ("λg/4 — this is the number people get wrong", WARNING)],
]
table(s, 0.7, 4.62, 11.95, rows, [3.0, 2.6, 6.35], head_color=AQUA,
      size=11.5, rh=0.33)
footer(s, nxt(), "All values derived in antenna_design.py — change the mouth size and every other number follows.")


# ============================================================================
# 6. THE FOIL INSIGHT
# ============================================================================
s = slide()
header(s, "the trick", "Aluminium foil is a perfect mirror at 1.4 GHz",
       "This is what makes a $20 prototype electrically identical to a $100 "
       "metal one.", YELLOW)

rect(s, 0.7, 2.45, 11.95, 1.35, PLANE)
tf = box(s, 1.05, 2.63, 11.3, 1.1)
para(tf, "skin depth  δ  =  √( 2ρ / ωμ )   =   2.17 µm  in aluminium at 1420 MHz",
     19, YELLOW, bold=True, first=True)
para(tf, "Kitchen foil is ~16 µm thick — that is 7.4 skin depths. RF never "
         "reaches the far side. Electrically, foil IS solid aluminium.",
     12, MUTED, space_before=7)

bullets(s, 0.7, 4.1, 6.1, [
    ("Build it from foam board. ", "Cut the 7 panels from 5 mm foam board, face "
     "them with aluminium foil tape, tape the seams conductively. Total metal "
     "cost: about $18."),
    ("It performs the same. ", "The RF only ever sees the conductive surface. "
     "There is no gain penalty, no efficiency penalty."),
    ("What you lose is durability, not physics. ", "Foam board hates rain and "
     "creases. It is a prototype, not a field instrument."),
], dot=YELLOW)

rect(s, 7.1, 4.1, 5.55, 2.3, PLANE)
rect(s, 7.1, 4.1, 0.045, 2.3, GOOD)
tf = box(s, 7.4, 4.3, 5.0, 2.0)
para(tf, "THE BUILD ORDER THIS IMPLIES", 11, GOOD, bold=True, first=True)
para(tf, "Prototype in foil. Commit in metal.", 15, INK, bold=True,
     space_before=7, line=1.15)
para(tf, "Build the foam-and-foil horn first for ~$18 of materials. Prove the "
         "Sun shows up. Only then spend on aluminium sheet, rivets and a proper "
         "tripod — by which point you know your feed probe is tuned and your "
         "software works.", 12.5, INK_2, space_before=7, line=1.25)
footer(s, nxt(), "Seams matter: use conductive aluminium FOIL TAPE, not duct tape. The adhesive must not insulate the joint.")


# ============================================================================
# 7. CUT PLAN
# ============================================================================
art_slide("build · step 1", "The cut plan",
          "Seven flat pieces. Print this, scale it, and use it as a template.",
          "d2_cutplan.png", BLUE, nxt(),
          "Add a 1.5 cm folding tab to every mating edge BEFORE cutting — the dimensions shown are the finished sizes.")


# ============================================================================
# 8. ASSEMBLY + FEED
# ============================================================================
art_slide("build · step 2", "Assembly and the feed probe",
          "The only part where millimetres matter: the probe length and its "
          "distance from the shorted back wall.",
          "d3_assembly.png", AQUA, nxt(),
          "Probe 6.9 cm from the short = λg/4, which transforms the short into an open circuit at the probe. Get this wrong and the horn is deaf.")


# ============================================================================
# 9. BUILD STEPS
# ============================================================================
s = slide()
header(s, "build · step by step", "The whole build, in eight steps",
       "A weekend for the foil version; two for aluminium.", BLUE)

steps = [
    ("1", "Cut the 7 panels", "Use the cut plan. Add 1.5 cm tabs on mating "
     "edges. Deburr aluminium — the edges are vicious.", BLUE),
    ("2", "Build the back box", "16.5 × 8.25 cm cross-section, 15 cm long, "
     "closed at one end. This is a WR-650 waveguide stub.", BLUE),
    ("3", "Drill the SMA hole", "On a box SIDE (the 16.5 cm face), exactly "
     "6.9 cm from the closed end, centred.", YELLOW),
    ("4", "Fit the probe", "SMA bulkhead connector; leave 5.3 cm of centre pin "
     "protruding into the guide. Cut it slightly long — you will trim it.", YELLOW),
    ("5", "Rivet / bolt the flare", "Join the 4 trapezoids to each other and to "
     "the throat end of the box. Conductive contact at EVERY seam.", BLUE),
    ("6", "Check continuity", "Multimeter across every seam: < 1 Ω. A resistive "
     "joint is an RF leak and it will cost you gain.", AQUA),
    ("7", "Tune the probe", "If you have a NanoVNA, trim the probe for best "
     "return loss at 1420 MHz. If not, 5.3 cm is close enough.", AQUA),
    ("8", "Mount to the tripod", "A camera-tripod 1/4-20 plate bolted to the "
     "back box. Balance it — the horn is nose-heavy.", VIOLET),
]
y = 2.4
for i, (n, title, desc, col) in enumerate(steps):
    yy = y + (i % 4) * 1.02
    xx = 0.7 if i < 4 else 6.78
    rect(s, xx, yy, 5.87, 0.92, PLANE)
    rect(s, xx, yy, 0.045, 0.92, col)
    tf = box(s, xx + 0.26, yy + 0.10, 0.4, 0.5)
    para(tf, n, 17, col, bold=True, first=True)
    tf = box(s, xx + 0.72, yy + 0.09, 5.0, 0.8)
    para(tf, title, 13, INK, bold=True, first=True)
    para(tf, desc, 10.5, MUTED, space_before=2, line=1.15)
footer(s, nxt(), "Steps 3 and 4 are the ones that decide whether this works. Everything else is sheet-metal work.")


# ============================================================================
# 10. RF CHAIN
# ============================================================================
s = slide()
header(s, "the rf chain", "What hangs off the back of the horn",
       "Three parts, in this order. The order is not negotiable.", VIOLET)

chain = [
    ("HORN", "50 × 40 cm\n14.6 dBi", AQUA),
    ("SAWbird+ H1", "SAW filter + 40 dB LNA\nNF ≈ 0.8 dB", BLUE),
    ("RTL-SDR V4", "bias-tee ON\n(powers the LNA)", VIOLET),
    ("Laptop / Pi", "rtl_power → CSV", MUTED),
]
x = 0.7
for i, (name, note, col) in enumerate(chain):
    rect(s, x, 2.6, 2.62, 1.5, PLANE)
    rect(s, x, 2.6, 0.045, 1.5, col)
    tf = box(s, x + 0.26, 2.78, 2.2, 1.2)
    para(tf, name, 15, col, bold=True, first=True)
    para(tf, note, 11, INK_2, space_before=5, line=1.2)
    if i < 3:
        tf = box(s, x + 2.68, 3.15, 0.4, 0.4)
        para(tf, "→", 20, MUTED, bold=True, first=True)
    x += 3.08

bullets(s, 0.7, 4.5, 11.9, [
    ("The LNA goes AT THE HORN, not at the radio. ", "Noise figure is set by "
     "whatever comes first. Put 10 m of coax in front of the LNA and you have "
     "thrown away your antenna."),
    ("The SAWbird+ H1 is filter and amplifier in one. ", "It replaces the "
     "separate band-pass filter and LNA from the earlier bill of materials — "
     "one $44.95 module, 40 dB of gain, centred on 1420 MHz."),
    ("Turn the bias-tee ON. ", "The RTL-SDR V4 feeds 4.5 V up the coax to power "
     "the SAWbird. No separate supply, no extra cable. If you forget, you will "
     "see nothing and assume the horn is broken."),
], dot=VIOLET, size=13.5)
footer(s, nxt())


# ============================================================================
# 11. BOM -- TIER 1
# ============================================================================
s = slide()
header(s, "bill of materials · tier 1", "The $150 foil prototype",
       "Everything you need to see the Sun this weekend.", GOOD)

rows = [
    ["Item", "Spec / why", "Source", "Cost"],
    ["RTL-SDR Blog V4", "The receiver. Bias-tee is essential",
     "rtl-sdr.com/store", ("$39.95", GOOD)],
    ["Nooelec SAWbird+ H1", "1420 MHz SAW filter + 40 dB LNA in one",
     "nooelec.com / Amazon", ("$44.95", GOOD)],
    ["Foam board, 5 mm, 2 sheets", "The horn substrate", "Any craft/art store",
     ("~$10", MUTED)],
    ["Aluminium FOIL TAPE, 2 in × 50 yd", "The conductor. Must be foil, not duct tape",
     "Hardware store / HVAC aisle", ("~$12", MUTED)],
    ["SMA female bulkhead connector", "Becomes the feed probe",
     "Amazon / DigiKey", ("~$8", MUTED)],
    ["SMA–SMA coax jumper, 0.5 m", "Horn → SAWbird", "Amazon", ("~$8", MUTED)],
    ["SMA coax, 3 m", "SAWbird → SDR", "Amazon", ("~$12", MUTED)],
    ["Camera tripod", "Any that takes the weight; needs tilt", "Anywhere",
     ("~$25", MUTED)],
    [("TIER 1 TOTAL", INK), ("Prototype — proves the physics", MUTED), "",
     ("≈ $160", GOOD)],
]
# 10 rows at 0.38in ends at 6.25 -- the callout below must not cover the TOTAL.
table(s, 0.7, 2.42, 11.95, rows, [3.05, 4.5, 2.6, 1.8], head_color=GOOD,
      size=11, rh=0.38)

rect(s, 0.7, 6.35, 11.95, 0.5, PLANE)
tf = box(s, 1.0, 6.45, 11.4, 0.35)
para(tf, "Prices in green are VERIFIED against a vendor page. Prices in grey "
         "are estimates — commodity parts, shop around.", 11, MUTED, first=True)
footer(s, nxt())


# ============================================================================
# 12. BOM -- TIER 2
# ============================================================================
s = slide()
header(s, "bill of materials · tier 2", "The $225 aluminium field build",
       "Same electronics. A horn that survives being thrown in a car.", BLUE)

rows = [
    ["Item", "Spec", "Source", "Cost"],
    ["RTL-SDR + SAWbird+ H1", "Carried over from Tier 1", "—", ("$84.90", GOOD)],
    ["Aluminium sheet, 0.032 in (0.8 mm)", "5052 or 6061, one 36 × 48 in sheet. "
     "Need 0.58 m²", "McMaster: Aluminum Sheets", ("~$55", MUTED)],
    ["Aluminium angle, 1/2 × 1/2 in", "Seam stiffeners, ~3 m",
     "McMaster: Aluminum Angles", ("~$18", MUTED)],
    ["Pop rivets, 1/8 in, + rivet gun", "~80 rivets. Or use M3 bolts to keep it "
     "de-mountable", "Hardware store", ("~$20", MUTED)],
    ["SMA bulkhead + LMR-240 coax", "Lower loss than RG-316 for the 3 m run",
     "Amazon / Pasternack", ("~$28", MUTED)],
    ["Photo tripod with pan/tilt head", "Needs to hold ~2 kg and point at "
     "altitude", "Anywhere", ("~$45", MUTED)],
    [("TIER 2 TOTAL", INK), ("Field instrument", MUTED), "", ("≈ $225", BLUE)],
]
# 8 rows at 0.44in ends at 5.97 -- clear of the callout at 6.05.
table(s, 0.7, 2.45, 11.95, rows, [3.35, 4.35, 2.65, 1.6], head_color=BLUE,
      size=11, rh=0.44)

rect(s, 0.7, 6.05, 11.95, 0.8, PLANE)
rect(s, 0.7, 6.05, 0.045, 0.8, WARNING)
tf = box(s, 1.0, 6.16, 11.4, 0.65)
para(tf, "On McMaster part numbers: I could not verify them.", 12.5, WARNING,
     bold=True, first=True)
para(tf, "McMaster's catalogue is JavaScript-only and does not expose part "
         "numbers to search. Rather than invent numbers that would send you the "
         "wrong parts, the deck gives the exact category and spec — filter to "
         "0.032 in thickness and the number is on the page.", 11, INK_2,
     space_before=3, line=1.2)
footer(s, nxt())


# ============================================================================
# 13. WHERE TO BUY
# ============================================================================
s = slide()
header(s, "sourcing", "Where to actually buy each part",
       "Direct links. Two of these are the only items that are not commodity.",
       VIOLET)

rows = [
    ["Part", "Vendor", "Link / search term", "Note"],
    ["RTL-SDR Blog V4", "RTL-SDR Blog store", "rtl-sdr.com/store",
     ("V4 USB-A is EOL — get the USB-C version", WARNING)],
    ["Nooelec SAWbird+ H1", "Nooelec (or Amazon)", "nooelec.com/store/sawbird-h1.html",
     ("$44.95. The one part with no substitute", GOOD)],
    ["Aluminium sheet & angle", "McMaster-Carr", "mcmaster.com → Aluminum Sheets",
     "Filter: 5052, 0.032 in thick"],
    ["Aluminium foil tape", "Home Depot / Lowe's", "HVAC aisle, 'foil tape'",
     ("Must be FOIL. Not duct tape", CRITICAL)],
    ["SMA bulkhead, coax", "Amazon / DigiKey", "'SMA female bulkhead 4-hole flange'",
     "Any 50 Ω part is fine"],
    ["NanoVNA (optional)", "Amazon", "'NanoVNA-H4'", "~$60. Lets you tune the probe properly"],
    ["Used 60 cm sat dish", "Craigslist / kerb", "'satellite dish free'",
     ("Often free. Better gain, no portability", MUTED)],
]
table(s, 0.7, 2.45, 11.95, rows, [2.7, 2.5, 3.75, 3.0], head_color=VIOLET,
      size=10.5, rh=0.52)
footer(s, nxt(), "Only the SDR and the SAWbird are specialist. Everything else is a hardware store or Amazon.")


# ============================================================================
# 14. COST
# ============================================================================
art_slide("cost", "What it costs, by tier",
          "Tier 3 adds the VHF burst spectrograph on top — it is a second "
          "instrument, not a replacement.",
          "d5_cost.png", GOOD, nxt(),
          "Verified: RTL-SDR $39.95, SAWbird+ H1 $44.95. Everything else is a commodity-part estimate.")


# ============================================================================
# 15. THE VHF DIPOLE
# ============================================================================
art_slide("build 2", "The VHF burst dipole — it rolls up",
          "For the 20–80 MHz burst hunt. Ironically the MOST portable antenna "
          "in this whole project.",
          "d4_dipole.png", YELLOW, nxt(),
          "3.33 m of wire weighs nothing and packs into a fist. The mast is the bulky part, not the antenna.")


# ============================================================================
# 16. VHF DETAIL
# ============================================================================
s = slide()
header(s, "build 2 · notes", "Why the wire dipole is the easy one",
       "It looks crude. With 30 dB of margin, crude is fine.", YELLOW)

bullets(s, 0.7, 2.45, 6.1, [
    ("Cut it for 45 MHz. ", "Each leg 1.665 m — total 3.33 m. Ordinary "
     "insulated hookup wire is fine; nothing exotic."),
    ("You do NOT need it resonant across the band. ", "A Type III burst is 55× "
     "your system noise. You can afford 20 dB of mismatch loss and still see it "
     "easily — so one dipole covers 25–70 MHz."),
    ("Put the LNA at the feedpoint. ", "Same rule as the horn: whatever comes "
     "first sets the noise figure."),
    ("Deploy as an inverted-V. ", "One 6 m telescoping fibreglass mast in the "
     "middle, two guy cords to the ends. One person, five minutes."),
    ("The FM filter is not optional. ", "88–108 MHz will saturate the 8-bit ADC "
     "and deafen the whole band. This is the single most common failure."),
], dot=YELLOW)

rect(s, 7.1, 2.45, 5.55, 3.9, PLANE)
rect(s, 7.1, 2.45, 0.045, 3.9, CRITICAL)
tf = box(s, 7.4, 2.68, 5.0, 3.5)
para(tf, "THE CATCH", 11, CRITICAL, bold=True, first=True)
para(tf, "The antenna is trivial. The site is not.", 16, INK, bold=True,
     space_before=8, line=1.15)
para(tf, "At 20–80 MHz your own house is a noise generator: LED lamps, switching "
         "supplies, Ethernet, the laptop itself. A suburban noise floor can be "
         "20–30 dB above the galactic background.", 12.5, INK_2, space_before=8,
     line=1.25)
para(tf, "This is why 'mobile' is a science requirement here, not a "
         "convenience. The wire is free; the quiet site is what you are "
         "actually buying.", 12.5, WARNING, bold=True, space_before=9, line=1.2)
footer(s, nxt())


# ============================================================================
# 17. TEST & VERIFY
# ============================================================================
s = slide()
header(s, "does it work?", "How to prove the horn is alive",
       "In order. Do not skip to step 4 — you will not know what failed.", AQUA)

rows = [
    ["#", "Test", "What you do", "Pass looks like"],
    ["1", "Continuity", "Multimeter across every seam and to the SMA shell",
     "< 1 Ω everywhere; centre pin NOT shorted to shell"],
    ["2", "Noise step", "Bias-tee ON. Watch the noise floor in SDR#",
     ("Floor JUMPS ~40 dB when the SAWbird powers up", GOOD)],
    ["3", "Hand test", "Wave your hand across the mouth",
     "Power rises — your hand is a 310 K blackbody"],
    ["4", "Cold sky vs ground", "Point at zenith, then at the ground",
     ("Ground is ~290 K, sky is ~10 K. Big, obvious step", GOOD)],
    ["5", "THE SUN", "Point at the Sun, then 20° off it",
     ("~15% power rise. This is the result.", GOOD)],
    ["6", "Calibrate", "Y-factor from the sky/ground step → T_sys → SFU",
     "A number you can compare to Penticton F10.7"],
]
table(s, 0.7, 2.45, 11.95, rows, [0.6, 2.4, 4.35, 4.6], head_color=AQUA,
      size=11, rh=0.55)

rect(s, 0.7, 6.15, 11.95, 0.6, PLANE)
rect(s, 0.7, 6.15, 0.045, 0.6, WARNING)
tf = box(s, 1.0, 6.26, 11.4, 0.45)
para(tf, "Test 3 is the one that saves you. If your hand does nothing, the feed "
         "is dead — stop and fix the probe before you blame the sky, the "
         "software, or the Sun.", 12, INK_2, first=True)
footer(s, nxt())


# ============================================================================
# 18. GOTCHAS
# ============================================================================
s = slide()
header(s, "what will go wrong", "The five ways this fails",
       "Every one of these has bitten someone. Most are recoverable in minutes "
       "if you know to look.", CRITICAL)

items = [
    ("Bias-tee left off", "The SAWbird is unpowered, so you have a 40 dB hole "
     "in the chain and see nothing. Looks exactly like a broken antenna.",
     "Check for the 40 dB noise-floor jump when you enable it.", CRITICAL),
    ("Probe at the wrong distance", "6.9 cm (λg/4) — not 5.3 cm, and not λ/4 in "
     "free space. Get this wrong and the horn is deaf on-band.",
     "Measure from the INSIDE face of the back plate.", CRITICAL),
    ("Resistive seams", "Foil tape with insulating adhesive, or oxidised "
     "aluminium, makes an RF leak that quietly eats your gain.",
     "Multimeter every joint. Scuff aluminium before riveting.", WARNING),
    ("LNA at the wrong end", "Coax loss in front of the LNA adds directly to "
     "noise figure. 3 m of RG-316 before the LNA costs you ~2 dB.",
     "LNA bolts to the horn. Always.", WARNING),
    ("Chasing the quiet Sun at VHF", "It is 0.22% of T_sys — below gain drift. "
     "You will see noise and think the build failed.",
     "It didn't. That measurement is impossible with this receiver.", WARNING),
]
y = 2.4
for title, what, fix, col in items:
    rect(s, 0.7, y, 11.95, 0.83, PLANE)
    rect(s, 0.7, y, 0.045, 0.83, col)
    tf = box(s, 1.0, y + 0.08, 2.85, 0.7)
    para(tf, title, 12.5, col, bold=True, first=True)
    tf = box(s, 4.0, y + 0.07, 5.15, 0.75)
    para(tf, what, 10.5, INK_2, first=True, line=1.15)
    tf = box(s, 9.35, y + 0.07, 3.25, 0.75)
    para(tf, fix, 10.5, INK, bold=True, first=True, line=1.15)
    y += 0.9
footer(s, nxt(), "Right-hand column is the fix. Tape it to the inside of your kit bag.")


# ============================================================================
# 19. IF YOU DON'T WANT TO BUILD
# ============================================================================
s = slide()
header(s, "the escape hatch", "If you would rather not build anything",
       "Two routes that skip the metalwork entirely. Both are legitimate.", BLUE)

rect(s, 0.7, 2.5, 5.85, 3.6, PLANE)
rect(s, 0.7, 2.5, 0.045, 3.6, AQUA)
tf = box(s, 1.0, 2.75, 5.3, 3.2)
para(tf, "ROUTE 1 — THE PROVEN BUILD", 11, AQUA, bold=True, first=True)
para(tf, "2.4 GHz WiFi grid dish", 17, INK, bold=True, space_before=7)
para(tf, "A 100 × 60 cm parabolic WiFi grid antenna (~$50) works at 1420 MHz "
         "off-design and gives ~29% — better than the horn.", 12.5, INK_2,
     space_before=6, line=1.25)
para(tf, "This is a PUBLISHED, working hydrogen-line setup. Total ~$179 with "
         "the SDR, LNA and tripod. Zero fabrication.", 12.5, INK_2,
     space_before=6, line=1.25)
para(tf, "Cost: it does not fold. Car boot, not backpack.", 12.5, WARNING,
     bold=True, space_before=8, line=1.2)

rect(s, 6.78, 2.5, 5.87, 3.6, PLANE)
rect(s, 6.78, 2.5, 0.045, 3.6, VIOLET)
tf = box(s, 7.08, 2.75, 5.3, 3.2)
para(tf, "ROUTE 2 — THE FREE ONE", 11, VIOLET, bold=True, first=True)
para(tf, "A kerbside satellite dish", 17, INK, bold=True, space_before=7)
para(tf, "A used 60 cm offset TV dish gives ~24%. People give them away. You "
         "need a feed — a cantenna at the focus is enough.", 12.5, INK_2,
     space_before=6, line=1.25)
para(tf, "Best performance per dollar in this entire project, by a wide margin.",
     12.5, INK_2, space_before=6, line=1.25)
para(tf, "Cost: rigid, awkward, and the feed geometry is fiddly to get right.",
     12.5, WARNING, bold=True, space_before=8, line=1.2)
footer(s, nxt(), "Both beat the flat-pack horn on signal. The horn wins on one axis only — it fits in a bag.")


# ============================================================================
# 20. SOURCES
# ============================================================================
s = slide()
header(s, "references", "Sources and prices", None, MUTED)

srcs = [
    ("Nooelec SAWbird+ H1 — $44.95, 1420 MHz SAW filter + cascaded LNA, ~40 dB gain",
     "nooelec.com/store/sawbird-h1.html   [price VERIFIED]"),
    ("RTL-SDR Blog V4 — $39.95 with antenna kit / $29.95 dongle only. NOTE: USB-A "
     "V4 is EOL; a USB-C version has replaced it",
     "rtl-sdr.com/store   [price VERIFIED]"),
    ("Proven hydrogen-line build: RTL-SDR + WiFi grid dish + SAWbird, $179.40 total",
     "rtl-sdr.com/cheap-and-easy-hydrogen-line-radio-astronomy-...   [VERIFIED]"),
    ("Horn gain, aperture efficiency, waveguide probe feeds — standard antenna theory",
     "Derived in antenna_design.py; cross-checked against Balanis, Antenna Theory"),
    ("WR-650 waveguide: 165.1 × 82.55 mm, band 1.12–1.70 GHz",
     "EIA standard rectangular waveguide table"),
    ("Skin depth in aluminium at 1420 MHz = 2.17 µm (ρ = 2.65e-8 Ω·m)",
     "Computed in antenna_design.py — this is why foil works"),
    ("Aluminium sheet / angle stock",
     "mcmaster.com — part numbers NOT verifiable (JS-only catalogue); spec given instead"),
    ("Low-cost 21 cm telescope with an RTL-SDR-class receiver",
     "references/11_low-cost-21cm-radio-telescope.pdf"),
]
y = 2.05
for claim, where in srcs:
    tf = box(s, 0.95, y, 11.6, 0.55)
    para(tf, claim, 12, INK_2, first=True, line=1.15)
    para(tf, where, 10.5, MUTED, italic=True, space_before=1)
    y += 0.60

footer(s, nxt(), "Every geometric number recomputed from first principles — nothing copied from a forum post.")

prs.save(str(OUTFILE))
print(f"Wrote {OUTFILE}  ({OUTFILE.stat().st_size/1024:.0f} KB, {N} numbered slides)")
