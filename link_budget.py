"""
Link budget / detectability calculation for small-aperture solar radio observing.

Answers the only question that matters up front: for a given antenna and band,
does the Sun raise the system temperature by enough to see above the radiometer
noise -- and above the receiver's own gain drift?

Detection criterion used throughout:
    dT_sun / T_sys   must exceed   both
      (a) the radiometer noise  1/sqrt(B*tau)      [fundamental]
      (b) the receiver gain stability dG/G ~ 1e-2  [what actually bites you]
"""

import numpy as np

k_B = 1.380649e-23  # J/K
SFU = 1e-22         # W / m^2 / Hz
c = 2.998e8


def sky_temp(f_mhz):
    """Galactic background brightness temp. ~1e4 K at 30 MHz, index -2.8."""
    return 1e4 * (f_mhz / 30.0) ** -2.8


def dipole_Ae(f_mhz):
    """Effective area of a half-wave dipole = 0.13 * lambda^2."""
    lam = c / (f_mhz * 1e6)
    return 0.13 * lam**2


def gain_Ae(f_mhz, gain_dbi):
    """Effective area from boresight gain: Ae = G*lambda^2/(4pi)."""
    lam = c / (f_mhz * 1e6)
    return 10 ** (gain_dbi / 10) * lam**2 / (4 * np.pi)


def dT_from_flux(S_sfu, Ae):
    """Antenna temperature rise from an unresolved source of flux S.
    dT = S * Ae / (2k)  -- the 2 is because one polarization is received."""
    return S_sfu * SFU * Ae / (2 * k_B)


def report(name, f_mhz, Ae, S_quiet_sfu, S_burst_sfu, T_rx, B_hz, tau_s,
           gain_stab=1e-2, extra_T=0.0):
    T_sky = sky_temp(f_mhz)
    T_sys = T_sky + T_rx + extra_T
    dT_q = dT_from_flux(S_quiet_sfu, Ae)
    dT_b = dT_from_flux(S_burst_sfu, Ae)
    radiometer = 1 / np.sqrt(B_hz * tau_s)          # fractional noise
    dT_min_noise = radiometer * T_sys                # sensitivity floor
    dT_min_drift = gain_stab * T_sys                 # gain-drift floor

    print(f"\n=== {name} @ {f_mhz:g} MHz ===")
    print(f"  Effective area      Ae   = {Ae:8.3f} m^2")
    print(f"  Sky (galactic)      Tsky = {T_sky:8.1f} K")
    print(f"  Receiver+spillover  Trx  = {T_rx + extra_T:8.1f} K")
    print(f"  System temperature  Tsys = {T_sys:8.1f} K")
    print(f"  Bandwidth {B_hz/1e6:.2f} MHz, integration {tau_s:g} s")
    print(f"  --- noise floors ---")
    print(f"  radiometer  1/sqrt(B*t) = {radiometer*100:8.4f} %  -> {dT_min_noise:8.3f} K")
    print(f"  gain drift  dG/G={gain_stab:.0e}   = {gain_stab*100:8.4f} %  -> {dT_min_drift:8.3f} K")
    print(f"  --- signals ---")
    print(f"  QUIET Sun  {S_quiet_sfu:>9.1f} SFU -> dT = {dT_q:9.3f} K "
          f"({dT_q/T_sys*100:7.3f} % of Tsys)  SNR_noise={dT_q/dT_min_noise:7.2f}  "
          f"SNR_drift={dT_q/dT_min_drift:7.2f}")
    print(f"  BURST      {S_burst_sfu:>9.0f} SFU -> dT = {dT_b:9.1f} K "
          f"({dT_b/T_sys*100:7.1f} % of Tsys)  SNR_noise={dT_b/dT_min_noise:7.0f}  "
          f"SNR_drift={dT_b/dT_min_drift:7.1f}")

    def verdict(snr_n, snr_d):
        if snr_n > 5 and snr_d > 5:
            return "DETECTABLE (robust)"
        if snr_n > 5 and snr_d <= 5:
            return "sensitivity OK but LOST IN GAIN DRIFT -> needs switching/ref"
        return "NOT DETECTABLE"

    print(f"  >> quiet Sun: {verdict(dT_q/dT_min_noise, dT_q/dT_min_drift)}")
    print(f"  >> burst    : {verdict(dT_b/dT_min_noise, dT_b/dT_min_drift)}")
    return dict(f=f_mhz, Tsys=T_sys, dT_q=dT_q, dT_b=dT_b,
                floor_noise=dT_min_noise, floor_drift=dT_min_drift)


print("=" * 74)
print("SMALL-APERTURE SOLAR RADIO -- DETECTABILITY")
print("=" * 74)

# --- Option B: VHF burst spectrograph, half-wave dipole -------------------
# Quiet Sun at 45 MHz ~ 0.4 SFU (Tb~1e6 K over 0.5 deg disc).
# Type III bursts routinely 1e3 - 1e6 SFU. Use a modest 1e4 SFU.
report("VHF dipole (Option B)", 45,
       Ae=dipole_Ae(45), S_quiet_sfu=0.4, S_burst_sfu=1e4,
       T_rx=600,          # RTL-SDR NF ~5 dB
       B_hz=300e3, tau_s=0.25)   # CALLISTO-like channel & cadence

# --- Option A: L-band total-power radiometer, small horn -------------------
# Quiet Sun at 1415 MHz = 55 SFU (measured). Flare enhancement ~ 2-10x.
report("L-band horn 20 dBi (Option A)", 1420,
       Ae=gain_Ae(1420, 20.0), S_quiet_sfu=55, S_burst_sfu=500,
       T_rx=50,           # good LNA, NF ~0.7 dB
       extra_T=80,        # spillover + ground + loss -- realistic for a horn
       B_hz=2.4e6, tau_s=1.0)

# --- Same, but a 60 cm offset satellite dish -------------------------------
lam = c / 1420e6
Ae_dish = 0.60**2 * np.pi / 4 * 0.55   # 60cm dish, 55% aperture efficiency
report("L-band 60cm dish (Option A+)", 1420,
       Ae=Ae_dish, S_quiet_sfu=55, S_burst_sfu=500,
       T_rx=50, extra_T=60, B_hz=2.4e6, tau_s=1.0)

print("\n" + "=" * 74)
print("Antenna physical size needed, by band (half-wave dipole):")
for f in [20, 45, 80, 150, 408, 1420]:
    lam = c / (f * 1e6)
    print(f"  {f:6.0f} MHz   lambda = {lam:6.2f} m   half-wave dipole = {lam/2:5.2f} m")
print("=" * 74)
