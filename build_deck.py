"""
Builds: Solar Radio Astronomy with a USB SDR -- a feasibility study.

Every number in this deck traces to link_budget.py; every chart to make_charts.py.
Run those first (charts/*.png must exist).
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

HERE = Path(__file__).parent
CHARTS = HERE / "charts"
OUTFILE = HERE / "Solar-Radio-Feasibility.pptx"

# --- palette: dataviz reference instance, dark steps -------------------------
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


# --- primitives --------------------------------------------------------------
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


def rect(s, x, y, w, h, color, alpha=None, shape=MSO_SHAPE.RECTANGLE):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    sh.shadow.inherit = False
    if alpha is not None:
        # python-pptx has no alpha API -- inject it into the solidFill
        from pptx.oxml.ns import qn
        import copy
        srgb = sh.fill.fore_color._xFill.find(qn("a:srgbClr"))
        a = srgb.makeelement(qn("a:alpha"), {"val": str(int(alpha * 100000))})
        srgb.append(a)
    sh.text_frame.word_wrap = True
    return sh


def header(s, kicker, title, sub=None, accent=BLUE):
    """Standard slide header: accent rule + kicker + title + optional subtitle."""
    rect(s, 0.7, 0.62, 0.055, 0.42, accent)
    tf = box(s, 0.95, 0.58, 11.9, 0.5)
    para(tf, kicker.upper(), 11.5, accent, bold=True, first=True)
    tf2 = box(s, 0.95, 0.92, 11.9, 0.7)
    para(tf2, title, 30, INK, bold=True, first=True)
    if sub:
        tf3 = box(s, 0.95, 1.62, 11.6, 0.5)
        para(tf3, sub, 14, MUTED, first=True)
    return 2.25 if sub else 1.85


def footer(s, n, note=""):
    tf = box(s, 0.95, 6.95, 11.5, 0.3)
    p = para(tf, note, 9.5, MUTED, first=True)
    tf2 = box(s, 12.0, 6.95, 0.6, 0.3)
    para(tf2, str(n), 9.5, MUTED, first=True, align=PP_ALIGN.RIGHT)


def chart_slide(kicker, title, sub, png, accent, n, note=""):
    s = slide()
    header(s, kicker, title, sub, accent)
    # Deck charts are title-less and 2.64:1, sized so that at the full 11.93in
    # content width they land exactly in the band between header and footer.
    s.shapes.add_picture(str(CHARTS / "deck" / png), Inches(0.7), Inches(2.32),
                         width=Inches(11.93))
    footer(s, n, note)
    return s


def bullets(s, x, y, w, items, size=14, gap=9, color=INK_2, dot=BLUE):
    """items: list of (bold_lead, rest) or plain strings."""
    tf = box(s, x, y, w, 4.0)
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = 1.22
        if isinstance(it, tuple):
            lead, rest = it
            r = p.add_run(); r.text = "— "
            r.font.size = Pt(size); r.font.color.rgb = dot; r.font.name = FONT
            r.font.bold = True
            r = p.add_run(); r.text = lead
            r.font.size = Pt(size); r.font.color.rgb = INK; r.font.name = FONT
            r.font.bold = True
            r = p.add_run(); r.text = rest
            r.font.size = Pt(size); r.font.color.rgb = color; r.font.name = FONT
        else:
            r = p.add_run(); r.text = "— "
            r.font.size = Pt(size); r.font.color.rgb = dot; r.font.name = FONT
            r.font.bold = True
            r = p.add_run(); r.text = it
            r.font.size = Pt(size); r.font.color.rgb = color; r.font.name = FONT
    return tf


def _no_borders(cell):
    """python-pptx has no border API. The default table style draws stark white
    gridlines, which fight a dark deck -- replace them with a hairline in the
    rule color."""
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
    """rows[0] is the header row."""
    nr, nc = len(rows), len(rows[0])
    shp = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w),
                             Inches(rh * nr))
    tbl = shp.table
    tbl.first_row = False
    tbl.horz_banding = False
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(rh if i else rh + 0.06)
        for j, val in enumerate(row):
            c = tbl.cell(i, j)
            c.text = ""
            c.margin_left = Inches(0.10)
            c.margin_right = Inches(0.06)
            c.margin_top = Inches(0.04)
            c.margin_bottom = Inches(0.04)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            c.fill.fore_color.rgb = SURFACE if i == 0 else (
                PLANE if i % 2 else SURFACE)
            _no_borders(c)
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
    tf = box(s, x + 0.28, y + 0.22, w - 0.45, h - 0.3)
    para(tf, value, 30, color, bold=True, first=True)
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
rect(s, 0, 0, 0.16, 7.5, YELLOW)
tf = box(s, 1.1, 2.05, 11.0, 0.4)
para(tf, "FEASIBILITY STUDY  ·  JULY 2026", 13, YELLOW, bold=True, first=True)
tf = box(s, 1.1, 2.55, 11.2, 1.8)
para(tf, "Tracking the Sun with a", 40, INK_2, first=True)
para(tf, "USB Radio Dongle", 52, INK, bold=True, line=0.95)
tf = box(s, 1.1, 4.55, 10.4, 1.1)
para(tf, "What an RTL-SDR and a small antenna can — and cannot — do "
         "for real solar radio science.", 17, INK_2, first=True, line=1.3)
rect(s, 1.1, 5.95, 3.2, 0.035, RULE)
tf = box(s, 1.1, 6.25, 11.0, 0.4)
para(tf, "Scope: hardware limits · detectability math · three candidate "
         "instruments · build path", 12, MUTED, first=True)


# ============================================================================
# 2. THE BOTTOM LINE
# ============================================================================
s = slide()
header(s, "the bottom line", "Yes — but not the experiment you think",
       "Two of the three obvious ideas work. The one most people try first is "
       "the one that fails.", YELLOW)

statcard(s, 0.7, 2.45, 3.85, 2.05, "54%", "Quiet Sun at 1420 MHz",
         "An 11 cm dipole in a small horn raises system temperature by half. "
         "Unmissable, every clear day.", AQUA)
statcard(s, 4.75, 2.45, 3.85, 2.05, "5 480%", "Solar burst at 45 MHz",
         "A Type III burst is 55× your entire system noise. Over 30 dB of "
         "margin — but you must wait for one.", YELLOW)
statcard(s, 8.80, 2.45, 3.85, 2.05, "0.22%", "Quiet Sun at 45 MHz",
         "Below the receiver's own gain drift. This is the one that looks "
         "obvious and quietly fails.", RED)

rect(s, 0.7, 4.95, 11.95, 1.5, PLANE)
rect(s, 0.7, 4.95, 0.045, 1.5, GOOD)
tf = box(s, 1.0, 5.15, 11.4, 1.2)
para(tf, "RECOMMENDATION", 11, GOOD, bold=True, first=True)
para(tf, "Start at 1420 MHz, not at VHF.", 19, INK, bold=True, space_before=4)
para(tf, "The L-band radiometer gives a guaranteed daily detection with a "
         "genuinely pocket-sized antenna. Build the calibration and data "
         "pipeline against a signal you KNOW is there — then reuse that "
         "pipeline for the harder VHF burst hunt.",
     13, INK_2, space_before=5, line=1.25)
footer(s, nxt(), "All figures computed in link_budget.py from published solar flux values.")


# ============================================================================
# 3. CHART — spectrum landscape
# ============================================================================
chart_slide("the playing field", "Two walls box you in",
            "The ionosphere blocks below ~10 MHz. FM broadcast saturates an "
            "8-bit receiver right above the band you want.",
            "01_spectrum_landscape.png", BLUE, nxt(),
            "RTL-SDR Blog V4 uses an upconverter for HF — no direct-sampling Nyquist folding.")


# ============================================================================
# 4. THE IONOSPHERE — why you cannot just go low
# ============================================================================
s = slide()
top = header(s, "constraint #1", "The ionosphere is not negotiable",
             "This single fact eliminates most of what makes solar radio "
             "astronomy exciting.", CRITICAL)

bullets(s, 0.7, 2.5, 6.0, [
    ("The plasma cutoff sits at 5–15 MHz. ",
     "Below it the ionosphere reflects — the sky is simply opaque from the "
     "ground. No antenna, no budget, no cleverness gets through."),
    ("Type II bursts from CME shocks ",
     "sweep downward in frequency for hours as the shock moves out. You only "
     "catch the first few minutes before they drop below the cutoff."),
    ("Everything below ~10 MHz is a space mission. ",
     "Wind/WAVES, STEREO, Parker Solar Probe, and SunRISE exist precisely "
     "because this band is unreachable from Earth."),
    ("The cutoff moves. ",
     "It rises by day, falls at night, and climbs with solar activity — so "
     "your usable low edge drifts on you."),
], dot=CRITICAL)

rect(s, 7.15, 2.5, 5.5, 3.55, PLANE)
tf = box(s, 7.45, 2.75, 4.9, 3.1)
para(tf, "WHAT THIS COSTS YOU", 11, CRITICAL, bold=True, first=True)
para(tf, "You cannot track a CME outward.", 16, INK, bold=True, space_before=8)
para(tf, "The scientifically valuable part of a Type II burst — following the "
         "shock from the corona out toward Earth — happens almost entirely "
         "below 10 MHz.", 12.5, INK_2, space_before=6, line=1.25)
para(tf, "From the ground you get the opening seconds and then the signal "
         "walks out of your window.", 12.5, INK_2, space_before=8, line=1.25)
para(tf, "Plan the science around what survives above 20 MHz.", 12.5, WARNING,
     bold=True, space_before=10, line=1.2)
footer(s, nxt())


# ============================================================================
# 5. CHART — solar flux spectrum
# ============================================================================
chart_slide("the signal", "A burst is a million times the quiet Sun",
            "These are two completely different experiments. Confusing them is "
            "the classic beginner mistake.",
            "02_solar_flux_spectrum.png", YELLOW, nxt(),
            "1 SFU = 10⁻²² W m⁻² Hz⁻¹. Quiet Sun at 1415 MHz ≈ 55 SFU (measured).")


# ============================================================================
# 6. BURST TAXONOMY
# ============================================================================
s = slide()
header(s, "the signal", "What the Sun actually does at radio",
       "Five burst types. Only some are reachable with a dongle from your "
       "back yard.", YELLOW)

rows = [
    ["Type", "Frequency", "Duration", "Cause", "Reachable?"],
    ["Type I", "80–200 MHz", "~1 s, in storms",
     "Active-region noise storms", ("YES — easiest burst", GOOD)],
    ["Type II", "20–100 MHz ↓", "5–30 min",
     "CME-driven shock wave", ("PARTLY — drifts below cutoff", WARNING)],
    ["Type III", "10 MHz – 1 GHz", "1–10 s",
     "Electron beams on open field lines", ("YES — the prime target", GOOD)],
    ["Type IV", "20 MHz – 2 GHz", "hours",
     "Trapped electrons behind a CME", ("YES — long and bright", GOOD)],
    ["Type V", "10–100 MHz", "1–3 min",
     "Continuum following a Type III", ("YES — but rare", INK_2)],
]
table(s, 0.7, 2.45, 11.95, rows, [1.15, 2.0, 1.85, 3.75, 3.2],
      head_color=YELLOW, size=11.5, rh=0.46)

rect(s, 0.7, 5.55, 11.95, 0.95, PLANE)
rect(s, 0.7, 5.55, 0.045, 0.95, YELLOW)
tf = box(s, 1.0, 5.72, 11.4, 0.7)
para(tf, "Type III is the target.", 14, YELLOW, bold=True, first=True)
para(tf, "It is the most common, the brightest, drifts fast (2–4 MHz/s in the "
         "decametric band), and lives squarely inside the 20–80 MHz window "
         "that survives the ionosphere. Solar cycle 25 is past maximum but "
         "still producing them.", 12.5, INK_2, space_before=3, line=1.25)
footer(s, nxt())


# ============================================================================
# 7. CHART — detectability
# ============================================================================
chart_slide("the math", "The verdict, in one chart",
            "Signal as a fraction of system temperature, against the two floors "
            "that actually stop you.",
            "03_detectability.png", AQUA, nxt(),
            "Criterion: signal must beat BOTH the radiometer noise 1/√(Bτ) and the receiver gain drift (~1%).")


# ============================================================================
# 8. THE LINK BUDGET, SHOWN
# ============================================================================
s = slide()
header(s, "the math", "Where those numbers come from",
       "Four lines of physics. Everything else in this deck is a consequence "
       "of them.", AQUA)

rect(s, 0.7, 2.4, 11.95, 1.15, PLANE)
tf = box(s, 1.05, 2.58, 11.3, 0.9)
para(tf, "ΔT_sun  =  S · A_eff / 2k          "
         "σ_noise  =  T_sys / √(B·τ)          "
         "T_sys  =  T_sky + T_rx", 17, AQUA, bold=True, first=True)
para(tf, "source brightness → antenna temperature      ·      how faint a change "
         "you can measure      ·      what you compete against",
     10.5, MUTED, space_before=6)

rows = [
    ["", "Option A — L-band horn", "Option B — VHF dipole"],
    ["Frequency", "1420 MHz", "45 MHz"],
    ["Effective area  A_eff", "0.355 m²  (20 dBi horn)", "5.77 m²  (½-wave dipole)"],
    ["Sky temperature  T_sky", "0.2 K  (cold sky)", ("3 213 K  (galactic background)", WARNING)],
    ["Receiver  T_rx + spillover", "130 K", "600 K"],
    ["System temperature  T_sys", "130 K", ("3 813 K  — 29× worse", WARNING)],
    ["Quiet Sun signal  ΔT", ("70.7 K   →  54% of T_sys", GOOD),
     ("8.4 K   →  0.22% of T_sys", RED)],
    ["Burst signal  ΔT", "642 K   →  493% of T_sys",
     ("208 963 K   →  5 480% of T_sys", GOOD)],
]
table(s, 0.7, 3.75, 11.95, rows, [3.45, 4.25, 4.25], head_color=AQUA,
      size=11.5, rh=0.36)

footer(s, nxt(), "At 45 MHz the GALAXY is your noise, not the dongle — see next slide. That is good news and bad news.")


# ============================================================================
# 9. THE SKY-NOISE INSIGHT
# ============================================================================
s = slide()
header(s, "the key insight", "At VHF, a cheap dongle is good enough",
       "The single most liberating fact in this whole study — and the trap "
       "hiding behind it.", BLUE)

rect(s, 0.7, 2.45, 5.85, 2.0, PLANE)
rect(s, 0.7, 2.45, 0.045, 2.0, GOOD)
tf = box(s, 1.0, 2.68, 5.3, 1.6)
para(tf, "THE GOOD NEWS", 11, GOOD, bold=True, first=True)
para(tf, "You are sky-limited, not receiver-limited.", 16, INK, bold=True,
     space_before=6, line=1.15)
para(tf, "At 45 MHz the galactic background is ~3 200 K while the RTL-SDR "
         "contributes ~600 K. The sky dominates. A better receiver buys you "
         "almost nothing — so a $40 dongle is not the bottleneck.",
     12.5, INK_2, space_before=6, line=1.25)

rect(s, 6.78, 2.45, 5.87, 2.0, PLANE)
rect(s, 6.78, 2.45, 0.045, 2.0, CRITICAL)
tf = box(s, 7.08, 2.68, 5.3, 1.6)
para(tf, "THE TRAP", 11, CRITICAL, bold=True, first=True)
para(tf, "Sensitivity was never the problem.", 16, INK, bold=True,
     space_before=6, line=1.15)
para(tf, "The quiet Sun clears the thermal-noise floor — but it is drowned by "
         "the dongle's own GAIN DRIFT (~1% over minutes). You cannot separate "
         "a 0.22% solar signal from a 1% wander in your amplifier.",
     12.5, INK_2, space_before=6, line=1.25)

rect(s, 0.7, 4.72, 11.95, 1.75, PLANE)
rect(s, 0.7, 4.72, 0.045, 1.75, BLUE)
tf = box(s, 1.0, 4.95, 11.4, 1.4)
para(tf, "SO WHAT DOES THIS BUY YOU?", 11, BLUE, bold=True, first=True)
para(tf, "Over 30 dB of link margin at VHF — spend it on portability.", 16,
     INK, bold=True, space_before=6)
para(tf, "Because a Type III burst is 55× the system temperature, you can "
         "afford a badly-matched, undersized, inefficient antenna and STILL "
         "see it. A compromised 1 m whip that throws away 15 dB leaves the "
         "burst at ~170% of T_sys. This is what makes a mobile VHF burst "
         "detector actually viable.", 12.5, INK_2, space_before=5, line=1.25)
footer(s, nxt())


# ============================================================================
# 10. CHART — antenna size
# ============================================================================
chart_slide("the trade-off", "Small antenna and low frequency are the same knob",
            "You asked for small and mobile. Physics asks which half of that "
            "you want to keep.",
            "04_antenna_size.png", BLUE, nxt(),
            "Half-wave dipole = λ/2. Directive antennas (horns, Yagis, LPDAs) scale the same way.")


# ============================================================================
# 11. THE RTL-SDR ITSELF
# ============================================================================
s = slide()
header(s, "the hardware", "What the dongle can and cannot do",
       "An RTL-SDR is a TV tuner. Knowing exactly where it breaks saves you "
       "months.", BLUE)

rows = [
    ["Spec", "RTL-SDR Blog V4", "What it means for solar work"],
    ["Tuning range", "500 kHz – 1.766 GHz",
     ("Covers both VHF bursts and the 1420 MHz window", GOOD)],
    ["Instantaneous bandwidth", "2.4 MHz usable",
     ("Cannot see 20–80 MHz at once — you must SWEEP", WARNING)],
    ["ADC resolution", "8 bits",
     ("~48 dB dynamic range. One strong FM station desenses everything", CRITICAL)],
    ["Noise figure", "~4–6 dB  (T_rx ≈ 600 K)",
     ("Irrelevant at VHF (sky-limited); needs an LNA at L-band", INK_2)],
    ["Gain stability", "poor — drifts ~1% / minutes",
     ("THE limiting factor for any total-power measurement", CRITICAL)],
    ["Frequency stability", "TCXO, ~1 ppm",
     ("Fine. Not your problem.", GOOD)],
    ["Cost", "~$40",
     ("Buy two — one per band, no re-tuning between runs", INK_2)],
]
table(s, 0.7, 2.45, 11.95, rows, [2.85, 3.55, 5.55], head_color=BLUE,
      size=11.5, rh=0.47)

rect(s, 0.7, 6.05, 11.95, 0.62, PLANE)
tf = box(s, 1.0, 6.16, 11.4, 0.45)
para(tf, "Sweeping 20–80 MHz in 2.4 MHz bites takes ~25 hops. At a realistic "
         "hop rate that is a 1–4 s sweep — fast enough for a Type III burst "
         "(1–10 s), but you WILL smear the fast frequency drift.",
     12, INK_2, first=True)
footer(s, nxt())


# ============================================================================
# 12. OPTION A
# ============================================================================
s = slide()
header(s, "option a  ·  recommended", "The L-band solar radiometer",
       "1420 MHz total-power. The Sun is the loudest thing in the radio sky "
       "and this is how you prove it.", AQUA)

bullets(s, 0.7, 2.45, 6.1, [
    ("What you measure: ", "total received power as the Sun drifts through a "
     "fixed beam. Sun-on / Sun-off gives you flux in SFU."),
    ("The antenna is genuinely small. ", "A ~40 cm sheet-metal or foil-lined "
     "cardboard horn, or a 60 cm offset TV dish. λ/2 is 11 cm."),
    ("Guaranteed signal. ", "+54% of T_sys. You will see it the first "
     "afternoon you point it — no waiting on solar weather."),
    ("Real science: ", "daily solar flux time series. Cross-check against the "
     "Penticton F10.7 index. Watch flares add a factor of 2–10."),
    ("Beats gain drift ", "by 54×, so it works even with the dongle's sloppy "
     "AGC — this is why it is the right first build."),
], dot=AQUA)

rect(s, 7.1, 2.45, 5.55, 3.9, PLANE)
tf = box(s, 7.4, 2.68, 4.95, 3.5)
para(tf, "SIGNAL CHAIN", 11, AQUA, bold=True, first=True)
for i, (part, note) in enumerate([
    ("Horn or 60 cm dish", "the only bulky part; still car-portable"),
    ("Band-pass filter, 1420 MHz", "kills cellular and Wi-Fi before the LNA"),
    ("LNA, NF ≈ 0.7 dB", "at the feed, powered by bias-tee over the coax"),
    ("RTL-SDR V4", "bias-tee on; 2.4 MHz bandwidth"),
    ("rtl_power / rtlobs", "integrate 1 s samples, log to CSV"),
]):
    para(tf, f"{i+1}.  {part}", 13, INK, bold=True, space_before=9 if i else 8)
    para(tf, f"     {note}", 11, MUTED, space_before=1)
footer(s, nxt(), "Note: 1420 MHz is the protected hydrogen-line band — it is quiet by law, which is why we borrow it.")


# ============================================================================
# 13. OPTION B
# ============================================================================
s = slide()
header(s, "option b  ·  the real prize", "The VHF burst spectrograph",
       "20–80 MHz. This is the one that produces publishable space-weather "
       "science — and the one that will fight you.", YELLOW)

bullets(s, 0.7, 2.45, 6.1, [
    ("What you measure: ", "a dynamic spectrum — power vs frequency vs time. "
     "A Type III burst appears as a bright diagonal streak drifting downward."),
    ("Enormous margin. ", "5 480% of T_sys. The burst is 55× your entire "
     "system noise; detection is trivial once a burst happens."),
    ("The antenna is the compromise. ", "A resonant 45 MHz dipole is 3.33 m. "
     "Foldable, but not pocket-sized."),
    ("You can cheat. ", "With 30 dB of margin, a short/inefficient antenna "
     "still sees bursts. Trade sensitivity for portability deliberately."),
    ("The real enemy is RFI, ", "not sensitivity. See the RFI slide — this is "
     "where the project lives or dies."),
], dot=YELLOW)

rect(s, 7.1, 2.45, 5.55, 3.9, PLANE)
tf = box(s, 7.4, 2.68, 4.95, 3.5)
para(tf, "THE HARD PARTS", 11, WARNING, bold=True, first=True)
para(tf, "Sweeping", 13, INK, bold=True, space_before=10)
para(tf, "2.4 MHz at a time × 25 hops. Cadence must stay under ~1 s or you "
         "smear the burst's frequency drift.", 11, MUTED, space_before=2, line=1.2)
para(tf, "8-bit dynamic range", 13, INK, bold=True, space_before=9)
para(tf, "A single pager or FM carrier eats your headroom and the whole band "
         "goes deaf. Filtering is mandatory.", 11, MUTED, space_before=2, line=1.2)
para(tf, "You must wait", 13, INK, bold=True, space_before=9)
para(tf, "Bursts are unpredictable. Expect to run unattended for weeks and "
         "catch a handful.", 11, MUTED, space_before=2, line=1.2)
para(tf, "Quiet Sun is invisible here", 13, RED, bold=True, space_before=9)
para(tf, "0.22% of T_sys — below gain drift. Do not plan on it.", 11, MUTED,
     space_before=2, line=1.2)
footer(s, nxt())


# ============================================================================
# 14. OPTION C
# ============================================================================
s = slide()
header(s, "option c  ·  the cheap win", "The VLF flare monitor",
       "Detect flares indirectly, at 24 kHz — by watching the ionosphere "
       "flinch. Notably, this does NOT use the SDR.", VIOLET)

bullets(s, 0.7, 2.45, 6.1, [
    ("The trick: ", "you don't listen to the Sun at all. You listen to a "
     "distant military VLF transmitter and watch its signal strength jump "
     "when a flare ionizes the D-layer."),
    ("Sudden Ionospheric Disturbance (SID). ", "X-rays from an M- or X-class "
     "flare hit the ionosphere; the VLF path suddenly gets more reflective."),
    ("Hardware: ", "a ~1 m wire loop antenna, a preamp, and a PC SOUND CARD. "
     "24 kHz is an audio frequency — the RTL-SDR cannot even go there."),
    ("Works indoors, day or night, ", "in any weather, with no pointing. "
     "Immune to clouds. Runs unattended forever."),
    ("Validates instantly ", "against the GOES X-ray flux — every flare you "
     "catch has a public ground truth."),
], dot=VIOLET)

rect(s, 7.1, 2.45, 5.55, 3.9, PLANE)
tf = box(s, 7.4, 2.68, 4.95, 3.5)
para(tf, "WHY BOTHER?", 11, VIOLET, bold=True, first=True)
para(tf, "It is the highest science-per-dollar on this list.", 15, INK,
     bold=True, space_before=8, line=1.15)
para(tf, "Stanford's SuperSID program has run a global network of these for "
         "years. The build is well-documented and the data is scientifically "
         "used.", 12, INK_2, space_before=8, line=1.25)
para(tf, "It also gives you something the radio options cannot: an "
         "always-on flare ALARM.", 12, INK_2, space_before=8, line=1.25)
para(tf, "Use it to tell you when to go look at the Sun with Option A or B.",
     12.5, VIOLET, bold=True, space_before=8, line=1.2)
footer(s, nxt(), "Caveat: this is a complement to the SDR work, not a substitute — it detects flares, not radio emission.")


# ============================================================================
# 15. RFI — the make-or-break
# ============================================================================
s = slide()
header(s, "the real enemy", "RFI will kill this before physics does",
       "Every failed amateur solar radio project failed here. Budget for it "
       "up front.", CRITICAL)

rows = [
    ["Source", "Where it hurts", "Mitigation"],
    ["FM broadcast, 88–108 MHz", "Saturates the 8-bit ADC; the whole VHF band goes deaf",
     ("FM band-stop filter — MANDATORY, not optional", GOOD)],
    ["Switch-mode PSUs, LED lamps", "Broadband hash across 20–80 MHz",
     "Battery power. Ferrites. Turn off the house."],
    ["Ethernet, USB 3, HDMI", "Dirty noise right at the dongle",
     "Shielded USB extension; move the PC away; USB 2 only"],
    ["Pagers, VHF-low commercial", "Strong narrowband carriers eat headroom",
     "Notch filters; pick your sweep sub-bands around them"],
    ["The dongle's own PC", "Laptop is a broadband noise source",
     "Long USB run, or a Raspberry Pi in a shielded box"],
    ["Everything, at your house", "Suburbia is loud from 20–80 MHz",
     ("This is why MOBILE is an advantage — drive somewhere quiet", GOOD)],
]
table(s, 0.7, 2.45, 11.95, rows, [3.0, 4.35, 4.6], head_color=CRITICAL,
      size=11, rh=0.5)

rect(s, 0.7, 6.05, 11.95, 0.68, PLANE)
rect(s, 0.7, 6.05, 0.045, 0.68, GOOD)
tf = box(s, 1.0, 6.17, 11.4, 0.5)
para(tf, "Mobility is a SCIENCE feature, not just a convenience. "
         "A 20 dB drop in noise floor from driving 30 minutes out of town is "
         "worth more than any amount of money spent on the receiver.",
     12.5, INK_2, first=True, line=1.2)
footer(s, nxt())


# ============================================================================
# 16. CALIBRATION
# ============================================================================
s = slide()
header(s, "doing it properly", "Turning arbitrary counts into real numbers",
       "This is the line between a cool demo and actual science. It is also "
       "the part everyone skips.", AQUA)

bullets(s, 0.7, 2.45, 6.1, [
    ("The dongle reports uncalibrated counts. ", "They mean nothing on their "
     "own and they drift. A plot with 'dB (arbitrary)' on the y-axis is not "
     "a measurement."),
    ("Y-factor calibration. ", "Point at two known temperatures — the cold sky "
     "(~10 K at L-band) and an ambient absorber (~290 K, i.e. a bucket of "
     "wet foam). Two points give you gain and T_sys."),
    ("Sun-on / Sun-off differencing. ", "The only reliable defence against "
     "gain drift. Chop between the Sun and blank sky every few seconds and "
     "keep the DIFFERENCE, never the absolute level."),
    ("Then convert to SFU: ", "S = 2k·ΔT / A_eff. Now your y-axis is a "
     "physical unit that someone else can check."),
    ("Validate against ground truth. ", "Penticton F10.7 for L-band flux; "
     "GOES X-ray for flares; e-CALLISTO for bursts."),
], dot=AQUA)

rect(s, 7.1, 2.45, 5.55, 3.9, PLANE)
tf = box(s, 7.4, 2.68, 4.95, 3.5)
para(tf, "THE ONE RULE", 11, AQUA, bold=True, first=True)
para(tf, "Never trust an absolute power level from an RTL-SDR.", 16, INK,
     bold=True, space_before=8, line=1.15)
para(tf, "Its gain wanders by ~1% over minutes and with temperature. Every "
         "credible measurement you make will be a DIFFERENCE between two "
         "states taken seconds apart.", 12.5, INK_2, space_before=8, line=1.25)
para(tf, "Design the observing pattern around differencing from day one. "
         "Retrofitting it later means throwing away all your data.",
     12.5, WARNING, bold=True, space_before=10, line=1.2)
footer(s, nxt())


# ============================================================================
# 17. WHAT YOU CANNOT DO
# ============================================================================
s = slide()
header(s, "honest limits", "What this setup will never do",
       "Worth knowing now, so the project is not quietly disappointing in "
       "six months.", CRITICAL)

rows = [
    ["You cannot…", "Why", "What it would take"],
    ["Image the Sun", "A single small antenna has a beam many degrees wide. "
     "The Sun is 0.5° — you cannot resolve it at all",
     "An interferometer: many antennas, km baselines"],
    ["Measure quiet-Sun flux at VHF", "0.22% of T_sys — below the dongle's own "
     "gain drift", "A Dicke-switched or correlation receiver"],
    ["Observe below ~10 MHz", "The ionosphere is opaque. Hard stop",
     "A spacecraft"],
    ["Track a CME to Earth", "The Type II drifts below the cutoff within minutes",
     "Wind/WAVES, STEREO, SunRISE"],
    ["See the Sun through heavy cloud at VHF", "You actually CAN — radio "
     "passes cloud. (This one is a freebie)",
     ("Nothing. Clouds are irrelevant.", GOOD)],
    ["Do any of it from a noisy suburb", "RFI floor swamps the signal at VHF",
     ("Go mobile — which is your plan anyway", GOOD)],
]
table(s, 0.7, 2.45, 11.95, rows, [3.15, 4.9, 3.9], head_color=CRITICAL,
      size=11, rh=0.58)
footer(s, nxt(), "The 'cannot' list is short and none of it blocks Option A. That is the argument for starting there.")


# ============================================================================
# 18. BILL OF MATERIALS
# ============================================================================
s = slide()
header(s, "what it costs", "Bill of materials",
       "All three instruments, built out, cost less than a mid-range laptop.",
       GOOD)

rows = [
    ["Item", "For", "Est. cost"],
    ["RTL-SDR Blog V4 dongle  ×2", "Options A + B", "$80"],
    ["1420 MHz LNA (bias-tee powered, NF ≈ 0.7 dB)", "Option A", "$35"],
    ["1420 MHz band-pass filter", "Option A", "$30"],
    ["Horn (sheet metal / foil-lined board) or used 60 cm offset dish", "Option A", "$0 – 40"],
    ["FM band-stop filter  (88–108 MHz)", "Option B — MANDATORY", "$25"],
    ["Wire, coax, balun, PVC for a foldable 20–80 MHz dipole", "Option B", "$40"],
    ["Broadband VHF LNA", "Option B", "$25"],
    ["VLF loop antenna kit + preamp (SuperSID)", "Option C", "$60"],
    ["Raspberry Pi 5 + SD, for unattended logging", "All", "$90"],
    ["Ferrites, shielded USB, SMA adapters, battery pack", "All", "$60"],
    [("TOTAL — all three instruments", INK), ("", INK), ("≈ $445 – 485", GOOD)],
]
# 12 rows at 0.32in ends at 6.35 -- leaving clear room for the callout below.
table(s, 0.7, 2.42, 11.95, rows, [6.4, 3.35, 2.2], head_color=GOOD,
      size=11.5, rh=0.32)

rect(s, 0.7, 6.44, 11.95, 0.44, PLANE)
rect(s, 0.7, 6.44, 0.045, 0.44, GOOD)
tf = box(s, 1.0, 6.54, 11.4, 0.32)
para(tf, "Minimum viable start — Option A only:  dongle + LNA + filter + a "
         "cardboard-and-foil horn  ≈  $145.", 12.5, GOOD, bold=True, first=True)
footer(s, nxt())


# ============================================================================
# 19. SOFTWARE
# ============================================================================
s = slide()
header(s, "the stack", "Software and data pipeline",
       "All open source. All Python. This is the part that becomes the git "
       "repo.", BLUE)

bullets(s, 0.7, 2.45, 6.1, [
    ("rtl_power_fftw ", "— the workhorse. Sweeps a band, FFTs, writes binned "
     "power. Faster and better-behaved than stock rtl_power."),
    ("rtlobs (Python) ", "— purpose-built for RTL-SDR radio astronomy: total "
     "power, spectra, and switched (differenced) observations. Start here."),
    ("Radio-Sky Spectrograph ", "— produces the classic dynamic-spectrum "
     "waterfall and is what the Radio JOVE community already uses."),
    ("numpy / astropy / matplotlib ", "— calibration, SFU conversion, "
     "time-series plots, FITS output."),
    ("Store raw. ", "Write raw power spectra to disk and calibrate downstream. "
     "You will change your calibration three times."),
], dot=BLUE)

rect(s, 7.1, 2.45, 5.55, 3.9, PLANE)
tf = box(s, 7.4, 2.68, 4.95, 3.5)
para(tf, "PIPELINE", 11, BLUE, bold=True, first=True)
for i, (stage, note) in enumerate([
    ("Acquire", "sweep or total-power → raw counts + timestamp"),
    ("Difference", "Sun-on minus Sun-off — beats gain drift"),
    ("Calibrate", "Y-factor → T_sys → flux in SFU"),
    ("Detect", "threshold / drift-rate search for bursts"),
    ("Publish", "FITS + PNG waterfall, pushed to the repo"),
]):
    para(tf, f"{i+1}.  {stage}", 13.5, INK, bold=True, space_before=11 if i else 9)
    para(tf, f"     {note}", 11, MUTED, space_before=1)
footer(s, nxt())


# ============================================================================
# 20. NETWORKS
# ============================================================================
s = slide()
header(s, "you are not alone", "Existing networks — join them, check against them",
       "Independent ground truth is what turns your plot into a measurement.",
       VIOLET)

rows = [
    ["Network", "What it gives you", "Use it to…"],
    ["e-CALLISTO", "Global solar radio spectrometer network, 45–870 MHz, "
     "open FITS data", ("Confirm a burst you caught was real", GOOD)],
    ["NASA Radio JOVE", "Citizen-science kit + community, ~20 MHz, dual dipole, "
     "SDRplay-based", "Copy their proven antenna design and software"],
    ["Stanford SuperSID", "VLF flare-monitor network and build docs",
     "Option C, essentially off the shelf"],
    ["NOAA GOES X-ray flux", "Public, real-time, authoritative flare record",
     ("Ground truth for every flare you claim", GOOD)],
    ["Penticton F10.7", "Daily calibrated solar radio flux at 2800 MHz",
     ("Cross-check your Option A flux calibration", GOOD)],
    ["SARA", "Society of Amateur Radio Astronomers — journal, forums",
     "Where this kind of work gets published"],
]
table(s, 0.7, 2.45, 11.95, rows, [2.5, 5.15, 4.3], head_color=VIOLET,
      size=11, rh=0.55)

rect(s, 0.7, 6.2, 11.95, 0.55, PLANE)
tf = box(s, 1.0, 6.30, 11.4, 0.4)
para(tf, "e-CALLISTO is the key one: if your spectrograph and a CALLISTO "
         "station both show the same burst at the same second, your instrument "
         "is validated.", 12.5, INK_2, first=True)
footer(s, nxt())


# ============================================================================
# 21. ROADMAP
# ============================================================================
s = slide()
header(s, "the plan", "A build order that cannot fail early",
       "Each phase produces a real result and hands working code to the next.",
       GOOD)

phases = [
    ("PHASE 1", "Prove the chain", "2 weeks", AQUA,
     "Option A. Dongle + LNA + filter + foil horn. Point at the Sun, see +54%. "
     "Get ANY detection before optimising anything."),
    ("PHASE 2", "Make it a measurement", "1 month", AQUA,
     "Add Y-factor calibration and Sun-on/Sun-off differencing. Output real "
     "SFU. Cross-check against Penticton F10.7."),
    ("PHASE 3", "Go wide", "1 month", YELLOW,
     "Build the 20–80 MHz dipole and the sweeping spectrograph. Fight RFI. "
     "Produce a clean dynamic spectrum of the empty sky."),
    ("PHASE 4", "Catch a burst", "open-ended", YELLOW,
     "Run unattended through active regions. Confirm every candidate against "
     "e-CALLISTO. This is the science."),
    ("PHASE 5", "Go mobile & publish", "ongoing", BLUE,
     "Pi + battery + folding antenna. Drive to a quiet site. Push data and "
     "code to the repo; write it up for SARA."),
]
y = 2.35
for tag, name, dur, col, desc in phases:
    rect(s, 0.7, y, 11.95, 0.78, PLANE)
    rect(s, 0.7, y, 0.045, 0.78, col)
    tf = box(s, 1.0, y + 0.09, 1.3, 0.6)
    para(tf, tag, 10.5, col, bold=True, first=True)
    para(tf, dur, 9.5, MUTED, space_before=2)
    tf = box(s, 2.4, y + 0.09, 2.6, 0.6)
    para(tf, name, 14, INK, bold=True, first=True)
    tf = box(s, 5.0, y + 0.13, 7.5, 0.6)
    para(tf, desc, 11.5, INK_2, first=True, line=1.2)
    y += 0.88
footer(s, nxt(), "Phase 1 is deliberately trivial. A guaranteed early win is what keeps a hard project alive.")


# ============================================================================
# 22. GIT / DEPLOY
# ============================================================================
s = slide()
header(s, "next step", "Getting this into git",
       "You already have the pattern — DEPLOY.md in this folder documents the "
       "exact GitHub Pages workflow from the farm-plan project.", BLUE)

bullets(s, 0.7, 2.45, 6.1, [
    ("Reuse the farm-plan runbook. ", "DEPLOY.md here already covers git + gh "
     "install, auth, the .gitignore privacy guard, and enabling Pages on /docs."),
    ("Proposed repo: ", "jrb985/radio-solar — public, so GitHub Pages works on "
     "the free plan."),
    ("Publish: ", "this deck, the link-budget script, the calibration code, and "
     "a live waterfall gallery under /docs."),
    ("Keep private: ", "the same .gitignore trick — only /docs is committed, so "
     "raw data and notes stay local until you choose otherwise."),
    ("The code in this folder ", "(link_budget.py, make_charts.py) is already "
     "the seed of the repo — it is reproducible, not just a slide."),
], dot=BLUE)

rect(s, 7.1, 2.45, 5.55, 3.9, PLANE)
tf = box(s, 7.4, 2.68, 4.95, 3.5)
para(tf, "OPEN DECISIONS", 11, WARNING, bold=True, first=True)
para(tf, "1.  Which option first?", 13.5, INK, bold=True, space_before=10)
para(tf, "     Recommendation: Option A. Cheap, small, guaranteed.", 11,
     MUTED, space_before=2, line=1.2)
para(tf, "2.  Horn or dish at L-band?", 13.5, INK, bold=True, space_before=9)
para(tf, "     Horn is more portable; a used dish is cheaper and has more gain.",
     11, MUTED, space_before=2, line=1.2)
para(tf, "3.  How mobile is mobile?", 13.5, INK, bold=True, space_before=9)
para(tf, "     Backpack (L-band only) or car boot (VHF dipole too)?", 11,
     MUTED, space_before=2, line=1.2)
para(tf, "4.  Public repo from day one?", 13.5, INK, bold=True, space_before=9)
para(tf, "     Required for free Pages hosting.", 11, MUTED, space_before=2,
     line=1.2)
footer(s, nxt())


# ============================================================================
# 23. SOURCES
# ============================================================================
s = slide()
header(s, "references", "Sources", None, MUTED)

srcs = [
    ("Quiet-Sun flux, 55 SFU at 1415 MHz; calibration of solar radio spectrometers",
     "arxiv.org/pdf/1507.04866"),
    ("Galactic background ~10⁴ K at 30 MHz, index −2.8; sensitivity–linearity "
     "trade-off in HF/VHF front ends", "arxiv.org/pdf/1603.02868"),
    ("CALLISTO spectrometer: 45–870 MHz, 300 kHz channels, log-periodic antenna",
     "e-CALLISTO network / Monstein et al."),
    ("Type III bursts: 10–80 MHz, drift 2–4 MHz s⁻¹, duration 4–10 s",
     "A Review of Solar Type III Radio Bursts — Reid & Ratcliffe"),
    ("RTL-SDR Blog V4: 500 kHz–1.766 GHz via upconverter, 2.4 MHz BW, 8-bit ADC",
     "rtl-sdr.com/rtl-sdr-blog-v4-dongle-initial-release"),
    ("RTL-SDR radio astronomy software (total power, switched observations)",
     "github.com/evanmayer/rtlobs"),
    ("NASA Radio JOVE 2.1: ~20 MHz dual dipole, solar + Jovian bursts",
     "radiojove.gsfc.nasa.gov"),
    ("Stanford SuperSID: VLF SID flare monitoring, loop antenna + sound card",
     "solar-center.stanford.edu/sid"),
    ("Sun detection at 1420 MHz with a small horn and RTL-SDR",
     "astronomy.me.uk/how-to-build-a-horn-antenna-at-1420-mhz"),
]
y = 2.0
for i, (claim, where) in enumerate(srcs):
    tf = box(s, 0.95, y, 11.6, 0.5)
    para(tf, claim, 12, INK_2, first=True, line=1.15)
    para(tf, where, 10.5, MUTED, italic=True, space_before=1)
    y += 0.545

footer(s, nxt(), "Numbers recomputed independently in link_budget.py — sources give inputs, not conclusions.")

prs.save(str(OUTFILE))
print(f"Wrote {OUTFILE}  ({OUTFILE.stat().st_size/1024:.0f} KB, {len(prs.slides.__iter__.__self__._sldIdLst)} slides)")
