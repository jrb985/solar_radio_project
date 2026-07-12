"""
Charts for the solar-radio feasibility deck.

Two variants are rendered from the same code:
  charts/        -- standalone, with title + subtitle baked in (for the repo/web)
  charts/deck/   -- title-less and wide (2.64:1), because the SLIDE supplies the
                    title; baking it in twice both duplicates it and steals the
                    vertical space the chart needs.

Palette: the dataviz reference instance, DARK steps on the dark surface #1a1a19
(validated as a set: worst adjacent CVD dE 10.3). That is the floor band, so
every series here is ALSO direct-labeled -- identity never rests on color alone.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from pathlib import Path

ROOT = Path(__file__).parent / "charts"
DECK = ROOT / "deck"
ROOT.mkdir(exist_ok=True)
DECK.mkdir(exist_ok=True)

# --- reference palette, dark steps -----------------------------------------
SURFACE  = "#1a1a19"
INK      = "#ffffff"
INK_2    = "#c3c2b7"
MUTED    = "#898781"
GRID     = "#2c2c2a"
BASELINE = "#383835"

BLUE   = "#3987e5"   # slot 1
AQUA   = "#199e70"   # slot 2
YELLOW = "#c98500"   # slot 3
VIOLET = "#9085e9"   # slot 5
RED    = "#e66767"   # slot 6

GOOD     = "#0ca30c"
WARNING  = "#fab219"
CRITICAL = "#d03b3b"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Segoe UI", "DejaVu Sans"],
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE,
    "text.color": INK,
    "axes.labelcolor": INK_2,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.edgecolor": BASELINE,
    "axes.linewidth": 1.0,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "font.size": 12,
})

# Deck figures are wide and short so they fill the slide's content band
# (11.93in x 4.52in => 2.64:1) instead of being scaled down to fit.
DECK_SIZE = (13.2, 5.0)


def style(ax, title, sub, bare):
    """Recessive chrome. In bare mode the slide supplies the title, so we omit it."""
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    if bare:
        return
    ax.text(0, 1.115, title, transform=ax.transAxes, color=INK,
            fontsize=17, fontweight="600", va="bottom")
    if sub:
        ax.text(0, 1.035, sub, transform=ax.transAxes, color=MUTED,
                fontsize=11.5, va="bottom")


def save(fig, name, bare):
    out = (DECK if bare else ROOT) / name
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)


def mhz_fmt(v, _):
    if v >= 1000:
        return f"{v/1000:g} GHz"
    if v >= 1:
        return f"{v:g} MHz"
    return f"{v*1000:g} kHz"


# ===========================================================================
# 1. THE SPECTRUM LANDSCAPE
# ===========================================================================
def chart_landscape(bare):
    fig, ax = plt.subplots(figsize=DECK_SIZE if bare else (12.2, 6.4))

    ax.axvspan(0.001, 10, color=CRITICAL, alpha=0.13, zorder=0)
    ax.axvspan(88, 108, color=WARNING, alpha=0.20, zorder=0)

    ax.text(0.30, 6.20, "IONOSPHERE — opaque below ~10 MHz", color=CRITICAL,
            fontsize=11.5, fontweight="700", ha="center")
    ax.text(0.30, 5.85, "no ground-based access at any cost", color=MUTED,
            fontsize=10, ha="center", style="italic")
    ax.text(97, 6.20, "FM", color=WARNING, fontsize=11.5, fontweight="700",
            ha="center")
    ax.text(97, 5.85, "RFI wall", color=WARNING, fontsize=10, ha="center")

    bands = [
        (4.2, 0.5, 1766, BLUE, "RTL-SDR V4 tuning range",
         "500 kHz – 1.766 GHz  ·  but only 2.4 MHz at a time"),
        (2.8, 20, 80, YELLOW, "Option B — VHF burst spectrograph",
         "Type II / III bursts  ·  3.3 m dipole  ·  brutal RFI"),
        (1.4, 1400, 1440, AQUA, "Option A — L-band solar radiometer",
         "quiet Sun every day  ·  11 cm dipole  ·  RECOMMENDED START"),
        (0.0, 0.018, 0.025, VIOLET, "Option C — VLF flare monitor",
         "flares via ionosphere  ·  needs a sound card, not the SDR"),
    ]
    for y, lo, hi, c, label, note in bands:
        ax.plot([lo, hi], [y, y], color=c, lw=10, solid_capstyle="round", zorder=3)
        mid = np.sqrt(lo * hi)
        # A band under half a decade wide is a lozenge on a 6-decade log axis.
        # Give it a leader so the label is unambiguously tied to its band.
        if np.log10(hi / lo) < 0.5:
            ax.plot([mid, mid], [y + 0.12, y + 0.48], color=c, lw=1.2,
                    alpha=0.7, zorder=2)
        ax.text(mid, y + 0.55, label, color=INK, fontsize=12.5,
                fontweight="600", ha="center")
        ax.text(mid, y - 0.58, note, color=MUTED, fontsize=10, ha="center")

    ax.set_xscale("log")
    ax.set_xlim(0.008, 12000)
    ax.set_ylim(-1.0, 6.8)
    ax.set_yticks([])
    ax.xaxis.set_major_formatter(FuncFormatter(mhz_fmt))
    ax.grid(axis="x", zorder=0)
    ax.spines["left"].set_visible(False)
    style(ax, "Where a USB dongle is allowed to look",
          "The ionosphere sets a hard floor at ~10 MHz. Everything interesting "
          "below it is a space mission.", bare)
    save(fig, "01_spectrum_landscape.png", bare)


# ===========================================================================
# 2. WHAT THE SUN EMITS
# ===========================================================================
def chart_flux(bare):
    fig, ax = plt.subplots(figsize=DECK_SIZE if bare else (11.6, 6.0))

    f = np.logspace(np.log10(15), np.log10(3000), 400)
    quiet = np.clip(0.30 * (f / 40.0) ** 1.35, 0.25, None)
    burst_lo = 1e3 * (f / 40.0) ** -0.35
    burst_hi = 1e6 * (f / 40.0) ** -0.55

    ax.fill_between(f, burst_lo, burst_hi, color=YELLOW, alpha=0.18, zorder=1)
    ax.plot(f, burst_hi, color=YELLOW, lw=2, zorder=3)
    ax.plot(f, burst_lo, color=YELLOW, lw=2, ls=(0, (5, 3)), zorder=3)
    ax.plot(f, quiet, color=BLUE, lw=2.5, zorder=4)

    ax.axvspan(20, 80, color=INK, alpha=0.045, zorder=0)
    ax.axvline(1420, color=AQUA, lw=1.6, ls=(0, (4, 3)), zorder=2)

    ax.text(150, 3.5e4, "SOLAR RADIO BURSTS", color=YELLOW, fontsize=14,
            fontweight="700")
    ax.text(150, 1.3e4, "Type II / III — up to 10⁶ SFU\nthe whole reason to do this",
            color=INK_2, fontsize=11, va="top")
    ax.text(950, 0.75, "Quiet Sun", color=BLUE, fontsize=13, fontweight="700",
            ha="right")
    ax.text(950, 0.42, "the steady thermal disc", color=MUTED, fontsize=10.5,
            ha="right")
    ax.annotate("55 SFU\nat 1420 MHz", xy=(1420, 55), xytext=(1900, 7),
                color=AQUA, fontsize=11, fontweight="600", ha="center",
                arrowprops=dict(arrowstyle="-", color=AQUA, lw=1.4))
    ax.text(40, 6.0, "Option B\nlooks here", color=INK_2, fontsize=10.5,
            ha="center", va="center")

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(15, 3000)
    ax.set_ylim(0.1, 3e6)
    ax.set_xlabel("Frequency")
    ax.set_ylabel("Flux density  (SFU = 10⁻²² W m⁻² Hz⁻¹)")
    ax.set_xticks([20, 50, 100, 200, 500, 1000, 2000])
    ax.xaxis.set_major_formatter(FuncFormatter(mhz_fmt))
    ax.xaxis.set_minor_formatter(plt.NullFormatter())
    ax.grid(zorder=0)
    style(ax, "A burst is a million times the quiet Sun",
          "Bursts are transient and unpredictable; the quiet Sun is there every "
          "single day. Pick your target accordingly.", bare)
    save(fig, "02_solar_flux_spectrum.png", bare)


# ===========================================================================
# 3. DETECTABILITY
# ===========================================================================
def chart_detect(bare):
    fig, ax = plt.subplots(figsize=DECK_SIZE if bare else (11.6, 5.8))

    items = [
        ("Type III burst\n45 MHz dipole",   5480.0, YELLOW, "Option B"),
        ("Quiet Sun\n1420 MHz horn",          54.3, AQUA,   "Option A"),
        ("Quiet Sun\n1420 MHz 60 cm dish",    28.1, AQUA,   "Option A"),
        ("Quiet Sun\n45 MHz dipole",           0.22, RED,   "Option B"),
    ]
    y = np.arange(len(items))[::-1]
    ax.barh(y, [i[1] for i in items], height=0.52,
            color=[i[2] for i in items], zorder=3,
            edgecolor=SURFACE, linewidth=2)

    DRIFT = 1.0  # % of Tsys -- receiver gain stability, the real floor
    ax.axvline(DRIFT, color=CRITICAL, lw=2, ls=(0, (5, 3)), zorder=4)
    # Explicit headroom so this callout stays INSIDE the axes.
    ax.set_ylim(-0.75, 4.45)
    ax.text(DRIFT * 1.25, 4.02, "gain-drift floor  (1% of T_sys)",
            color=CRITICAL, fontsize=11, fontweight="600", va="center")
    ax.text(DRIFT * 1.25, 3.70, "anything left of this line is invisible",
            color=MUTED, fontsize=10, va="center")

    for yi, (label, v, c, tag) in zip(y, items):
        txt = f"{v:,.2f}%" if v < 1 else f"{v:,.0f}%".replace(",", " ")
        ax.text(v * 1.35, yi, txt, color=INK, fontsize=13, fontweight="700",
                va="center")
        ax.text(v * 1.35, yi - 0.30, tag, color=MUTED, fontsize=9.5, va="center")

    ax.set_yticks(y)
    ax.set_yticklabels([i[0] for i in items], color=INK_2, fontsize=11.5)
    ax.set_xscale("log")
    ax.set_xlim(0.05, 60000)
    ax.set_xlabel("Signal strength as % of system temperature   (log scale)")
    ax.grid(axis="x", zorder=0)
    ax.spines["left"].set_visible(False)
    style(ax, "The verdict, in one chart",
          "Computed from the link budget. Two clean wins, one clean loss — and "
          "the loss is the one everybody tries first.", bare)
    save(fig, "03_detectability.png", bare)


# ===========================================================================
# 4. THE MOBILITY TRADE-OFF
# ===========================================================================
def chart_antenna(bare):
    fig, ax = plt.subplots(figsize=DECK_SIZE if bare else (11.6, 5.8))

    f = np.logspace(np.log10(15), np.log10(2000), 300)
    c_ms = 2.998e8
    ax.plot(f, (c_ms / (f * 1e6)) / 2, color=BLUE, lw=2.5, zorder=4)

    BACKPACK = 1.0
    ax.axhline(BACKPACK, color=GOOD, lw=2, ls=(0, (5, 3)), zorder=3)
    ax.fill_between(f, 0.01, BACKPACK, color=GOOD, alpha=0.09, zorder=0)
    ax.text(17, 0.72, "FITS IN A BACKPACK", color=GOOD, fontsize=12,
            fontweight="700")
    ax.text(17, 0.55, "half-wave element ≤ 1 m", color=MUTED, fontsize=10.5)

    # Label each option OUTBOARD of the line so no label sits on the curve.
    for fx, lbl, col, dy in [(45, "Option B\n3.33 m", YELLOW, 1.55),
                             (1420, "Option A\n0.11 m", AQUA, 1.95)]:
        hw = (c_ms / (fx * 1e6)) / 2
        ax.plot([fx], [hw], "o", ms=11, color=col, mec=SURFACE, mew=2, zorder=6)
        ax.text(fx, hw * dy, lbl, color=col, fontsize=12, fontweight="700",
                ha="center", va="bottom")

    ax.text(190, 3.6, "30× the frequency\n= 30× smaller antenna", color=INK_2,
            fontsize=11.5, style="italic", ha="center")

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(15, 2000)
    ax.set_ylim(0.05, 12)
    ax.set_xlabel("Frequency")
    ax.set_ylabel("Half-wave dipole length  (m)")
    ax.set_xticks([20, 50, 100, 200, 500, 1000, 2000])
    ax.set_yticks([0.1, 0.3, 1, 3, 10])
    ax.xaxis.set_major_formatter(FuncFormatter(mhz_fmt))
    ax.xaxis.set_minor_formatter(plt.NullFormatter())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g} m"))
    ax.yaxis.set_minor_formatter(plt.NullFormatter())
    ax.grid(zorder=0)
    style(ax, "Small antenna and low frequency are the same knob",
          "You cannot have both. The science you want is at the left; the "
          "portability you want is at the right.", bare)
    save(fig, "04_antenna_size.png", bare)


for bare in (False, True):
    chart_landscape(bare)
    chart_flux(bare)
    chart_detect(bare)
    chart_antenna(bare)

print("standalone (titled):")
for p in sorted(ROOT.glob("*.png")):
    print(f"  charts/{p.name}")
print("deck (title-less, wide):")
for p in sorted(DECK.glob("*.png")):
    print(f"  charts/deck/{p.name}")
