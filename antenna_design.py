"""
DIY portable 1420 MHz solar horn -- full design + dimensioned build drawings.

Produces the cut plan, the assembly section, the feed detail, the VHF dipole,
and the comparison/cost charts used by the blueprint deck.

Everything here is derived, not copied: waveguide throat from the WR-650 band,
guide wavelength from the cutoff, panel slants from the flare geometry.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch, Circle
from pathlib import Path

OUT = Path(__file__).parent / "charts" / "antenna"
OUT.mkdir(parents=True, exist_ok=True)

# --- palette (dataviz reference, dark steps) --------------------------------
SURFACE, INK, INK_2, MUTED = "#1a1a19", "#ffffff", "#c3c2b7", "#898781"
GRID, BASE = "#2c2c2a", "#383835"
BLUE, AQUA, YELLOW, VIOLET, RED = "#3987e5", "#199e70", "#c98500", "#9085e9", "#e66767"
GOOD, WARNING, CRITICAL = "#0ca30c", "#fab219", "#d03b3b"

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "DejaVu Sans"],
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE, "text.color": INK, "axes.labelcolor": INK_2,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": BASE,
    "grid.color": GRID, "font.size": 12,
})

DECK = (13.2, 5.0)   # 2.64:1 -- fills the slide content band exactly

# ===========================================================================
# PHYSICS / GEOMETRY
# ===========================================================================
c = 2.998e8
k_B = 1.380649e-23
SFU = 1e-22

F = 1420e6
LAM = c / F                     # 0.2111 m
T_SYS = 130.0                   # LNA 50 K + spillover/ground 80 K
S_QUIET = 55.0                  # SFU
DRIFT = 1.0                     # % of T_sys -- the real floor

# Skin depth: why ALUMINIUM FOIL is electrically a solid metal mirror here.
RHO_AL = 2.65e-8
MU0 = 4 * np.pi * 1e-7
omega = 2 * np.pi * F
skin = np.sqrt(2 * RHO_AL / (omega * MU0))

# Horn: mouth, and the WR-650 throat (the standard guide covering 1.12-1.7 GHz)
MOUTH_W, MOUTH_H = 0.50, 0.40           # m
THR_W, THR_H = 0.1651, 0.08255          # m -- WR-650
L_AXIAL = MOUTH_W**2 / (3 * LAM)        # practical optimum flare length

# Guide wavelength in WR-650 at 1420 MHz -> sets the probe position
lam_c = 2 * THR_W
lam_g = LAM / np.sqrt(1 - (LAM / lam_c) ** 2)
PROBE_LEN = LAM / 4
PROBE_POS = lam_g / 4                   # from the shorted back wall
BOX_LEN = 0.15                          # back box length

# Panel slant heights (true cut lengths)
slant_H = np.hypot(L_AXIAL, (MOUTH_W - THR_W) / 2)   # wide panels
slant_E = np.hypot(L_AXIAL, (MOUTH_H - THR_H) / 2)   # tall panels

HORN_EFF = 0.51
A_phys = MOUTH_W * MOUTH_H
A_eff = HORN_EFF * A_phys
G = 4 * np.pi * A_eff / LAM**2
dT = S_QUIET * SFU * A_eff / (2 * k_B)

area_panels = (2 * (MOUTH_W + THR_W) / 2 * slant_H
               + 2 * (MOUTH_H + THR_H) / 2 * slant_E
               + 2 * THR_W * BOX_LEN + 2 * THR_H * BOX_LEN + THR_W * THR_H)

print("=" * 70)
print("PORTABLE 1420 MHz HORN -- DESIGN")
print("=" * 70)
print(f"  lambda                 {LAM*100:6.1f} cm")
print(f"  skin depth in Al       {skin*1e6:6.2f} um  -> 16 um kitchen foil = "
      f"{16/(skin*1e6):.1f} skin depths (a perfect mirror)")
print(f"  mouth                  {MOUTH_W*100:.0f} x {MOUTH_H*100:.0f} cm")
print(f"  throat (WR-650)        {THR_W*100:.1f} x {THR_H*100:.2f} cm")
print(f"  flare (axial) length   {L_AXIAL*100:6.1f} cm")
print(f"  guide wavelength       {lam_g*100:6.1f} cm")
print(f"  probe length (lam/4)   {PROBE_LEN*100:6.1f} cm")
print(f"  probe from back short  {PROBE_POS*100:6.1f} cm  (lam_g/4)")
print(f"  wide panel slant       {slant_H*100:6.1f} cm")
print(f"  tall panel slant       {slant_E*100:6.1f} cm")
print(f"  gain                   {10*np.log10(G):6.1f} dBi")
print(f"  quiet-Sun signal       {dT:6.1f} K = {dT/T_SYS*100:.1f}% of T_sys "
      f"-> {(dT/T_SYS*100)/DRIFT:.0f}x the drift floor")
print(f"  sheet metal needed     {area_panels:6.3f} m^2")
print("=" * 70)


def dim(ax, p1, p2, label, off=0.0, color=YELLOW, fs=10.5, vertical=False):
    """Draw a dimension line with arrows and a centred label."""
    (x1, y1), (x2, y2) = p1, p2
    if vertical:
        x1 += off; x2 += off
    else:
        y1 += off; y2 += off
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="<->",
                                 mutation_scale=11, color=color, lw=1.1,
                                 shrinkA=0, shrinkB=0, zorder=8))
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    ax.text(mx, my, f" {label} ", color=color, fontsize=fs, fontweight="600",
            ha="center", va="center", zorder=9,
            bbox=dict(fc=SURFACE, ec="none", pad=1.4))


# ===========================================================================
# 1. CANDIDATES -- detectability vs packability
# ===========================================================================
def chart_candidates():
    fig, ax = plt.subplots(figsize=DECK)
    items = [
        ("Used 60 cm sat dish",      23.8, "car boot only", MUTED),
        ("WiFi grid dish 100×60",    29.0, "car boot only", MUTED),
        ("FLAT-PACK HORN 50×40",     15.6, "PACKS FLAT",    AQUA),
        ("Compact horn 40×30",        9.4, "PACKS FLAT",    AQUA),
        ("10-turn helix",            16.3, "55 cm tube",    BLUE),
        ("Bare 'cantenna'",           0.7, "pocket — fails", RED),
    ]
    items.sort(key=lambda t: t[1])
    y = np.arange(len(items))
    ax.barh(y, [i[1] for i in items], height=0.55,
            color=[i[3] for i in items], edgecolor=SURFACE, lw=2, zorder=3)
    ax.axvline(DRIFT, color=CRITICAL, lw=2, ls=(0, (5, 3)), zorder=4)
    ax.set_ylim(-0.8, len(items) - 0.15)
    ax.text(DRIFT * 1.18, len(items) - 0.75, "gain-drift floor (1%)",
            color=CRITICAL, fontsize=10.5, fontweight="600")
    ax.text(DRIFT * 1.18, len(items) - 1.05, "below this = invisible",
            color=MUTED, fontsize=9.5)
    for yi, (name, v, pack, col) in zip(y, items):
        ax.text(v * 1.12, yi + 0.06, f"{v:.1f}%", color=INK, fontsize=12,
                fontweight="700", va="center")
        ax.text(v * 1.12, yi - 0.24, pack, color=MUTED, fontsize=9.5, va="center")
    ax.set_yticks(y)
    ax.set_yticklabels([i[0] for i in items], color=INK_2, fontsize=11.5)
    ax.set_xscale("log")
    ax.set_xlim(0.4, 200)
    ax.set_xlabel("Quiet-Sun signal, % of system temperature   (log scale)")
    ax.grid(axis="x", zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    fig.tight_layout()
    fig.savefig(OUT / "d1_candidates.png", dpi=200)
    plt.close(fig)


# ===========================================================================
# 2. CUT PLAN -- the four panels, flat, with true dimensions
# ===========================================================================
def chart_cutplan():
    fig, ax = plt.subplots(figsize=DECK)
    cm = 100.0
    mw, mh = MOUTH_W * cm, MOUTH_H * cm
    tw, th = THR_W * cm, THR_H * cm
    sH, sE = slant_H * cm, slant_E * cm

    def trap(x0, y0, wide, narrow, h, col, name, n):
        pts = [(x0 - wide / 2, y0), (x0 + wide / 2, y0),
               (x0 + narrow / 2, y0 + h), (x0 - narrow / 2, y0 + h)]
        ax.add_patch(Polygon(pts, closed=True, fc=col, alpha=0.20,
                             ec=col, lw=2, zorder=3))
        ax.text(x0, y0 + h / 2, f"{name}\n×{n}", color=INK, fontsize=12,
                fontweight="700", ha="center", va="center", zorder=6)
        dim(ax, (x0 - wide / 2, y0), (x0 + wide / 2, y0), f"{wide:.0f} cm",
            off=-4.5, color=YELLOW)
        dim(ax, (x0 - narrow / 2, y0 + h), (x0 + narrow / 2, y0 + h),
            f"{narrow:.1f} cm", off=4.5, color=YELLOW)
        dim(ax, (x0 + wide / 2, y0), (x0 + wide / 2, y0 + h), f"{h:.1f} cm",
            off=7, color=AQUA, vertical=True)

    trap(30, 0, mw, tw, sH, BLUE, "WIDE PANEL\n(H-plane)", 2)
    trap(105, 0, mh, th, sE, VIOLET, "TALL PANEL\n(E-plane)", 2)

    # back box: 2 side plates + 2 top/bottom + back short
    bx, by, bl = 150, 0, BOX_LEN * cm
    ax.add_patch(Rectangle((bx, by), tw, bl, fc=AQUA, alpha=0.20, ec=AQUA,
                           lw=2, zorder=3))
    ax.text(bx + tw / 2, by + bl / 2, "BOX\nSIDE\n×2", color=INK, fontsize=10,
            fontweight="700", ha="center", va="center", zorder=6)
    dim(ax, (bx, by), (bx + tw, by), f"{tw:.1f}", off=-4.5, color=YELLOW)
    dim(ax, (bx + tw, by), (bx + tw, by + bl), f"{bl:.0f} cm", off=4,
        color=AQUA, vertical=True)

    bx2 = bx + 26
    ax.add_patch(Rectangle((bx2, by), th, bl, fc=AQUA, alpha=0.20, ec=AQUA,
                           lw=2, zorder=3))
    ax.text(bx2 + th / 2, by + bl / 2, "BOX\nTOP\n×2", color=INK, fontsize=9.5,
            fontweight="700", ha="center", va="center", zorder=6)
    dim(ax, (bx2, by), (bx2 + th, by), f"{th:.1f}", off=-4.5, color=YELLOW)

    bx3 = bx2 + 20
    ax.add_patch(Rectangle((bx3, by), tw, th, fc=RED, alpha=0.20, ec=RED,
                           lw=2, zorder=3))
    # Label ABOVE the plate -- it is only 8 cm tall, text will not fit inside.
    ax.text(bx3 + tw / 2, by + th + 3, "BACK SHORT ×1", color=INK,
            fontsize=9.5, fontweight="700", ha="center", va="bottom", zorder=6)
    ax.text(bx3 + tw / 2, by - 4, "drill for SMA", color=MUTED,
            fontsize=9, ha="center", va="top", zorder=6)

    # Header sits well clear of the top dimension lines (which reach ~y=47).
    ax.text(2, 62, "Cut 7 flat pieces. No curves, no welding.", color=INK,
            fontsize=13, fontweight="700")
    ax.text(2, 57, f"Total area {area_panels:.2f} m² — one 36×48 in sheet does it "
                   f"with offcuts. Add 1.5 cm tabs on the mating edges.",
            color=MUTED, fontsize=11)

    ax.set_xlim(-5, 205)
    ax.set_ylim(-14, 68)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(OUT / "d2_cutplan.png", dpi=200)
    plt.close(fig)


# ===========================================================================
# 3. ASSEMBLY SECTION + FEED DETAIL
# ===========================================================================
def chart_assembly():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=DECK,
                                  gridspec_kw={"width_ratios": [1.55, 1]})
    cm = 100.0
    mh, th = MOUTH_H * cm, THR_H * cm
    L, bl = L_AXIAL * cm, BOX_LEN * cm

    # ---- side section of the whole horn ----
    x_thr, x_mouth = 0, L
    pts_top = [(-bl, th / 2), (x_thr, th / 2), (x_mouth, mh / 2)]
    pts_bot = [(-bl, -th / 2), (x_thr, -th / 2), (x_mouth, -mh / 2)]
    ax.add_patch(Polygon(pts_top + pts_bot[::-1], closed=True, fc=BLUE,
                         alpha=0.13, ec=BLUE, lw=2.2, zorder=3))
    ax.plot([-bl, -bl], [-th / 2, th / 2], color=RED, lw=3.5, zorder=5)
    ax.text(-bl - 1.5, 0, "shorted\nback", color=RED, fontsize=10,
            fontweight="700", ha="right", va="center")

    # probe -- label it ABOVE the box on a leader, so nothing lands on the guide
    px = -bl + PROBE_POS * cm
    ax.plot([px, px], [-th / 2, -th / 2 + PROBE_LEN * cm], color=YELLOW, lw=3,
            zorder=6, solid_capstyle="round")
    ax.add_patch(Circle((px, -th / 2), 0.9, fc=YELLOW, ec=SURFACE, lw=1, zorder=7))
    ax.plot([px, px], [-th / 2 + PROBE_LEN * cm, th / 2 + 7], color=YELLOW,
            lw=0.9, alpha=0.6, zorder=5)
    ax.text(px, th / 2 + 8, f"λ/4 probe\n{PROBE_LEN*cm:.1f} cm", color=YELLOW,
            fontsize=10.5, fontweight="700", ha="center", va="bottom")
    ax.text(px, -th / 2 - 3.5, "SMA bulkhead", color=YELLOW, fontsize=10,
            ha="center", va="top")

    dim(ax, (-bl, -th / 2), (px, -th / 2), f"{PROBE_POS*cm:.1f} cm",
        off=-11, color=AQUA)
    dim(ax, (x_thr, mh / 2), (x_mouth, mh / 2), f"flare {L:.0f} cm",
        off=7, color=AQUA)
    dim(ax, (x_mouth, -mh / 2), (x_mouth, mh / 2), f"{mh:.0f} cm",
        off=7, color=YELLOW, vertical=True)
    # Throat height is dimensioned on the detail view at right, not here --
    # there is no clearance for it inside a 8 cm gap.

    ax.text(x_mouth * 0.45, 0, "SIDE SECTION", color=INK_2, fontsize=12,
            fontweight="700", ha="center")
    ax.text(x_mouth * 0.45, -4.5, "(E-plane cut)", color=MUTED, fontsize=10,
            ha="center")
    ax.text(x_mouth + 3, 0, "→ Sun", color=INK, fontsize=12, fontweight="700",
            va="center")
    ax.set_xlim(-bl - 16, x_mouth + 20)
    ax.set_ylim(-mh / 2 - 16, mh / 2 + 20)
    ax.set_aspect("equal")
    ax.axis("off")

    # ---- feed detail ----
    ax2.add_patch(Rectangle((0, 0), THR_W * cm, THR_H * cm, fc=BLUE, alpha=0.13,
                            ec=BLUE, lw=2.2))
    pxx = THR_W * cm / 2
    ax2.plot([pxx, pxx], [0, PROBE_LEN * cm], color=YELLOW, lw=4, zorder=5,
             solid_capstyle="round")
    ax2.add_patch(Circle((pxx, 0), 0.7, fc=YELLOW, ec=SURFACE, lw=1, zorder=6))
    dim(ax2, (pxx, 0), (pxx, PROBE_LEN * cm), f"{PROBE_LEN*cm:.1f} cm",
        off=2.4, color=YELLOW, vertical=True)
    dim(ax2, (0, 0), (THR_W * cm, 0), f"{THR_W*cm:.1f} cm", off=-2.2, color=AQUA)
    dim(ax2, (0, 0), (0, THR_H * cm), f"{THR_H*cm:.2f}", off=-2.0, color=AQUA,
        vertical=True)
    ax2.text(THR_W * cm / 2, THR_H * cm + 2.6, "THROAT, LOOKING IN",
             color=INK_2, fontsize=12, fontweight="700", ha="center")
    ax2.text(THR_W * cm / 2, -5.6,
             "Probe = centre conductor of an SMA bulkhead,\n"
             "trimmed to 5.3 cm. Solder nothing else.",
             color=MUTED, fontsize=10, ha="center", va="top")
    ax2.set_xlim(-4, THR_W * cm + 4)
    ax2.set_ylim(-11, THR_H * cm + 6)
    ax2.set_aspect("equal")
    ax2.axis("off")

    fig.tight_layout()
    fig.savefig(OUT / "d3_assembly.png", dpi=200)
    plt.close(fig)


# ===========================================================================
# 4. VHF FOLDING DIPOLE
# ===========================================================================
def chart_dipole():
    fig, ax = plt.subplots(figsize=DECK)
    leg = 1.665  # m, each leg of a 45 MHz half-wave dipole

    ax.plot([-leg, -0.05], [0, 0], color=BLUE, lw=4, solid_capstyle="round", zorder=4)
    ax.plot([0.05, leg], [0, 0], color=BLUE, lw=4, solid_capstyle="round", zorder=4)
    ax.add_patch(Rectangle((-0.05, -0.09), 0.10, 0.18, fc=YELLOW, ec=SURFACE,
                           lw=1.5, zorder=6))
    ax.text(0, 0.30, "centre insulator\n+ 1:1 balun + LNA", color=YELLOW,
            fontsize=11, fontweight="700", ha="center")
    ax.plot([0, 0], [-0.12, -0.75], color=AQUA, lw=2.5, zorder=4)
    ax.text(0.08, -0.55, "coax to SDR", color=AQUA, fontsize=10.5)

    dim(ax, (-leg, 0), (0, 0), f"{leg*100:.0f} cm", off=0.42, color=INK_2)
    dim(ax, (0, 0), (leg, 0), f"{leg*100:.0f} cm", off=0.42, color=INK_2)
    dim(ax, (-leg, 0), (leg, 0), f"total {2*leg*100:.0f} cm  =  λ/2 at 45 MHz",
        off=0.78, color=YELLOW)

    for xx in (-leg, leg):
        ax.plot([xx], [0], "o", ms=9, color=BLUE, mec=SURFACE, mew=2, zorder=7)
    ax.text(-leg, -0.28, "end insulator\n+ guy cord", color=MUTED, fontsize=10,
            ha="center", va="top")
    ax.text(leg, -0.28, "end insulator\n+ guy cord", color=MUTED, fontsize=10,
            ha="center", va="top")

    ax.text(-2.05, 1.05, "It is just wire — it rolls up to the size of a fist.",
            color=INK, fontsize=13, fontweight="700")
    ax.text(-2.05, 0.80,
            "Deploy as an inverted-V over a 6 m telescoping fibreglass mast, or "
            "throw a line over a branch.\nWith 30 dB of burst margin you do not "
            "need it resonant — 25–70 MHz all works.",
            color=MUTED, fontsize=11, va="top")

    ax.set_xlim(-2.15, 2.15)
    ax.set_ylim(-1.15, 1.25)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(OUT / "d4_dipole.png", dpi=200)
    plt.close(fig)


# ===========================================================================
# 5. COST
# ===========================================================================
def chart_cost():
    fig, ax = plt.subplots(figsize=DECK)
    tiers = [
        ("TIER 1 — Foil & foamboard\nprototype", [
            ("RTL-SDR Blog V4", 39.95, BLUE),
            ("Nooelec SAWbird+ H1", 44.95, AQUA),
            ("Foamboard + foil tape", 18.00, YELLOW),
            ("SMA bulkhead, coax, misc", 22.00, VIOLET),
            ("Tripod", 25.00, MUTED),
        ]),
        ("TIER 2 — Aluminium\nfield build", [
            ("RTL-SDR Blog V4", 39.95, BLUE),
            ("Nooelec SAWbird+ H1", 44.95, AQUA),
            ("Alu sheet + angle + rivets", 62.00, YELLOW),
            ("SMA bulkhead, LMR-240, misc", 38.00, VIOLET),
            ("Photo tripod w/ pan head", 55.00, MUTED),
        ]),
        ("TIER 3 — + VHF burst\nspectrograph", [
            ("2nd RTL-SDR", 39.95, BLUE),
            ("Broadband VHF LNA", 25.00, AQUA),
            ("FM band-stop filter", 25.00, RED),
            ("Wire, balun, insulators", 30.00, YELLOW),
            ("6 m fibreglass mast", 45.00, VIOLET),
        ]),
    ]
    x = np.arange(len(tiers))
    for xi, (name, parts) in zip(x, tiers):
        bottom = 0
        for label, cost, col in parts:
            ax.bar(xi, cost, bottom=bottom, width=0.5, color=col,
                   edgecolor=SURFACE, lw=2, zorder=3)
            if cost > 20:
                ax.text(xi, bottom + cost / 2, f"{label}\n${cost:.0f}",
                        color=INK, fontsize=9, ha="center", va="center",
                        zorder=5, fontweight="600")
            bottom += cost
        ax.text(xi, bottom + 6, f"${bottom:.0f}", color=INK, fontsize=17,
                fontweight="700", ha="center")
    ax.set_xticks(x)
    ax.set_xticklabels([t[0] for t in tiers], color=INK_2, fontsize=11.5)
    ax.set_ylabel("Cost (USD)")
    ax.set_ylim(0, 235)
    ax.grid(axis="y", zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    ax.text(-0.42, 218, "Tier 3 is cumulative on top of Tier 2 — it adds the "
                        "second instrument, it does not replace the first.",
            color=MUTED, fontsize=10.5)
    fig.tight_layout()
    fig.savefig(OUT / "d5_cost.png", dpi=200)
    plt.close(fig)


chart_candidates()
chart_cutplan()
chart_assembly()
chart_dipole()
chart_cost()
print("\nDrawings written to charts/antenna/")
for p in sorted(OUT.glob("*.png")):
    print(f"  {p.name}")
