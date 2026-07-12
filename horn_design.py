"""
Antenna sizing for a PORTABLE 1420 MHz solar radiometer -- and the correction
to the first deck.

The first deck quoted a "20 dBi horn" and called it ~40 cm. Those are not the
same antenna. Optimum-gain pyramidal horn:

    G = 0.51 * 4*pi*A_phys / lambda^2

so 20 dBi (G=100) at lambda=21.1 cm demands A_phys = 0.70 m^2 -- an 83x83 cm
mouth. That is a car-boot antenna, not a backpack antenna.

This script sizes candidate antennas that ACTUALLY fold/pack, and reports the
solar signal each one delivers against the two floors that matter.
"""

import numpy as np

k_B = 1.380649e-23
SFU = 1e-22
c = 2.998e8

F = 1420e6                 # Hz
LAM = c / F                # 0.2111 m
S_QUIET = 55.0             # SFU, quiet Sun at 1415 MHz (measured)
S_FLARE = 500.0            # SFU, a strong flare enhancement

T_RX = 50.0                # good LNA, NF ~0.7 dB
T_SPILL = 80.0             # spillover + ground + feedline loss (realistic)
T_SYS = T_RX + T_SPILL

B = 2.4e6                  # Hz, RTL-SDR usable bandwidth
TAU = 1.0                  # s integration
DRIFT = 0.01               # RTL-SDR gain stability -- THE real floor

HORN_EFF = 0.51            # optimum pyramidal horn aperture efficiency
DISH_EFF = 0.55            # typical offset dish with a decent feed

print(f"lambda = {LAM*100:.1f} cm   T_sys = {T_SYS:.0f} K   "
       f"radiometer floor = {1/np.sqrt(B*TAU)*100:.3f}%   drift floor = {DRIFT*100:.0f}%\n")


def gain_from_area(A_phys, eff):
    A_eff = eff * A_phys
    G = 4 * np.pi * A_eff / LAM**2
    return G, A_eff


def area_for_gain(G_dbi, eff):
    G = 10 ** (G_dbi / 10)
    A_eff = G * LAM**2 / (4 * np.pi)
    return A_eff / eff


def report(name, A_phys, eff, packs_to):
    G, A_eff = gain_from_area(A_phys, eff)
    dT_q = S_QUIET * SFU * A_eff / (2 * k_B)
    dT_f = S_FLARE * SFU * A_eff / (2 * k_B)
    pct_q = dT_q / T_SYS * 100
    margin = pct_q / (DRIFT * 100)
    verdict = ("EXCELLENT" if margin > 10 else
               "WORKS" if margin > 3 else
               "MARGINAL" if margin > 1 else "FAILS")
    print(f"{name}")
    print(f"   aperture {A_phys*1e4:6.0f} cm^2   gain {10*np.log10(G):5.1f} dBi   "
          f"A_eff {A_eff:.3f} m^2")
    print(f"   quiet Sun  dT = {dT_q:5.1f} K  = {pct_q:5.1f}% of T_sys   "
          f"-> {margin:4.1f}x the drift floor   {verdict}")
    print(f"   flare      dT = {dT_f:5.0f} K  = {dT_f/T_SYS*100:5.0f}% of T_sys")
    print(f"   packs to:  {packs_to}\n")
    return pct_q


print("=" * 72)
print("THE CORRECTION -- what 20 dBi actually costs you")
print("=" * 72)
A20 = area_for_gain(20.0, HORN_EFF)
print(f"A 20 dBi horn needs {A20:.2f} m^2 of aperture = {np.sqrt(A20)*100:.0f} x "
      f"{np.sqrt(A20)*100:.0f} cm.")
print("That is NOT portable. The first deck's 54% assumed this antenna.\n")

print("=" * 72)
print("CANDIDATES THAT ACTUALLY PACK")
print("=" * 72)

# 1. Flat-pack pyramidal horn -- 4 bolt-together aluminium panels
report("A. FLAT-PACK PYRAMIDAL HORN  50 x 40 cm mouth",
       0.50 * 0.40, HORN_EFF,
       "4 flat panels, ~52 x 42 cm, ~3 cm thick stack. Slides in a laptop bag.")

# 2. Smaller horn -- the true backpack limit
report("B. COMPACT HORN  40 x 30 cm mouth",
       0.40 * 0.30, HORN_EFF,
       "4 panels ~42 x 32 cm. Genuinely small.")

# 3. Axial-mode helix -- lightest high-gain option
N_TURNS, S_SPACING = 10, 0.25 * LAM
G_helix = 10 ** ((10.8 + 10 * np.log10(1.0 * N_TURNS * 0.25)) / 10)
A_eff_h = G_helix * LAM**2 / (4 * np.pi)
dT_h = S_QUIET * SFU * A_eff_h / (2 * k_B)
print(f"C. AXIAL-MODE HELIX  {N_TURNS} turns")
print(f"   D = {LAM/np.pi*100:.1f} cm, pitch {S_SPACING*100:.1f} cm, "
      f"boom {N_TURNS*S_SPACING*100:.0f} cm, ground plane {0.8*LAM*100:.0f} cm")
print(f"   gain {10*np.log10(G_helix):5.1f} dBi   A_eff {A_eff_h:.3f} m^2")
print(f"   quiet Sun  dT = {dT_h:5.1f} K  = {dT_h/T_SYS*100:5.1f}% of T_sys   "
      f"-> {(dT_h/T_SYS*100)/(DRIFT*100):4.1f}x drift floor")
print(f"   packs to:  a 55 cm tube. Lightest option, but hardest to match.\n")

# 4. Repurposed offset satellite dish
report("D. USED 60 cm OFFSET SAT DISH",
       np.pi * 0.30**2, DISH_EFF,
       "Does not fold. Car boot only. But often free, and the best performer.")

# 5. Cantenna / cylindrical waveguide feed used bare
report("E. BARE 'CANTENNA' (cylindrical horn, ~10 cm can)",
       np.pi * 0.05**2, 0.6,
       "Fits in a coat pocket. Included to show where the floor is.")

print("=" * 72)
print("PYRAMIDAL HORN CUT DIMENSIONS -- design A (50 x 40 cm mouth)")
print("=" * 72)
a1, b1 = 0.50, 0.40                       # mouth width (E) x height (H)
# Optimum horn: axial length from the standard-gain relations
R_E = a1**2 / (8 * 0.25 * LAM)            # ~ a^2 / (2*lambda) style approximation
L_axial = a1**2 / (3 * LAM)               # practical optimum-ish axial length
print(f"  Mouth (aperture):        {a1*100:.0f} cm  x  {b1*100:.0f} cm")
print(f"  Axial length (mouth->throat): {L_axial*100:.0f} cm")
print(f"  Throat = WR-650-ish waveguide, or a simple back-plate with a probe")
print(f"  Feed probe: quarter-wave monopole = {LAM/4*100:.1f} cm of wire")
print(f"  Probe sits {LAM/4*100:.1f} cm in front of the back plate (quarter-wave short)")
slant = np.sqrt(L_axial**2 + (a1 / 2)**2)
print(f"  Panel slant height (E-plane): {slant*100:.1f} cm")
print(f"  Two panels are trapezoids {a1*100:.0f} cm wide at the mouth,")
print(f"  two are trapezoids {b1*100:.0f} cm wide -- all taper to the throat.")
print()
print("Total aluminium needed: about 0.5 m^2 -> one 60 x 60 cm sheet, with offcuts.")
