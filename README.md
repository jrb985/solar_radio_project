# solar_radio_project

Can you do real solar radio science with a $40 USB dongle and an antenna that
fits in a bag?

**Yes — but not the experiment most people try first.** This repo is the
feasibility study, the detectability math, and a build blueprint for a portable
1420 MHz solar radiometer.

Everything here is *computed*, not quoted. The scripts derive every number from
published solar flux values and first-principles radiometry; the decks are
generated from those scripts.

---

## The finding, in three numbers

| Experiment | Signal, as % of system temperature | Verdict |
|---|---|---|
| Quiet Sun @ 1420 MHz, 50×40 cm horn | **15.6 %** | Works — 16× the noise floor that matters |
| Type III burst @ 45 MHz, wire dipole | **5 480 %** | Works — 55× the *entire* system noise |
| Quiet Sun @ 45 MHz, wire dipole | **0.22 %** | **Fails** — below the receiver's own gain drift |

The floor that actually stops you is not thermal noise — it is the RTL-SDR's
**gain drift (~1 % over minutes)**. Any measurement smaller than that is
invisible no matter how long you integrate. That single fact picks the whole
project: start at 1420 MHz, where the Sun is unmissable, and treat the VHF burst
hunt as the second instrument.

Two hard walls bound everything else:

- **The ionosphere is opaque below ~10 MHz.** Tracking a CME outward is a
  spacecraft job, not a backyard one.
- **FM broadcast (88–108 MHz) saturates an 8-bit ADC.** An FM band-stop filter
  is mandatory for any VHF work, not optional.

---

## Decks

| File | What it is |
|---|---|
| `Solar-Radio-Feasibility.pptx` | 23 slides. What's possible, what isn't, the link budget, three candidate instruments, cost, roadmap. |
| `Antenna-Build-Blueprint.pptx` | 19 slides. A flat-pack 1420 MHz horn: cut plan, feed design, bill of materials, where to buy. |

Rendered previews (PDF) are in `preview/`.

> **Note on the horn:** the feasibility deck originally specified a "20 dBi horn,
> ~40 cm". Those are inconsistent — 20 dBi at 1420 MHz needs an 83 × 83 cm mouth.
> The blueprint deck opens with the correction. A portable 50 × 40 cm horn gives
> 14.6 dBi and 15.6 %, which is still a completely safe detection.

---

## Scripts

Run in this order; each is standalone and prints its results.

| Script | What it computes |
|---|---|
| `link_budget.py` | Detectability of each observing option: ΔT, T_sys, radiometer noise, gain-drift floor. |
| `horn_design.py` | Antenna sizing, and the correction to the 20 dBi error. |
| `antenna_design.py` | Full horn geometry (WR-650 throat, guide wavelength, probe position) + all build drawings. |
| `make_charts.py` | Charts for the feasibility deck. |
| `build_deck.py` | Builds `Solar-Radio-Feasibility.pptx`. |
| `build_antenna_deck.py` | Builds `Antenna-Build-Blueprint.pptx`. |
| `fetch_references.py` | Downloads the 14 open-access source papers into `references/`. |

```bash
pip install python-pptx matplotlib numpy
python link_budget.py          # the physics
python antenna_design.py       # the design + drawings
python make_charts.py && python build_deck.py
python build_antenna_deck.py
python fetch_references.py     # rebuild the paper library
```

## References

`references/` is **not** committed — the papers are copyrighted and this repo
does not re-host them. Run `python fetch_references.py` to download all 14
open-access PDFs (arXiv preprints, a UCL copy, Stanford's SuperSID paper) and
generate an annotated index.

---

## The build, briefly

A **flat-pack pyramidal horn**: 7 flat panels, no curves, no welding, ~3 cm thick
packed.

- Mouth **50 × 40 cm**, throat **16.5 × 8.25 cm** (WR-650), flare **39 cm**
- Feed: a **5.3 cm** (λ/4) probe, **6.9 cm** from the shorted back wall
  — that 6.9 cm is λ*g*/4, the **guide** wavelength, not free-space λ/4. This is
  the number people get wrong, and getting it wrong makes the horn deaf.
- **Skin depth in aluminium at 1420 MHz is 2.17 µm.** Kitchen foil is ~16 µm —
  7.4 skin depths. Foil-on-foamboard is *electrically identical* to solid
  aluminium, so the $18 prototype performs like the $55 one.

**Cost:** ≈$160 for the foil prototype, ≈$225 for the aluminium field build.
The only two non-commodity parts are the **Nooelec SAWbird+ H1** ($44.95 — SAW
filter and 40 dB LNA in one) and an **RTL-SDR Blog V4** ($39.95; note the USB-A
version is EOL, get the USB-C one).

---

## Honest caveats

- **Bursts are unpredictable.** The 5 480 % figure assumes a solid Type III
  event. Expect to run unattended for weeks and catch a handful — solar cycle 25
  is past maximum.
- **The horn is not the best performer.** A free kerbside 60 cm satellite dish
  gives 23.8 % and a $50 WiFi grid dish gives ~29 %. The horn wins on exactly one
  axis: it fits in a bag.
- **RFI, not sensitivity, is what kills VHF work.** At 20–80 MHz your own house
  is the noise source. "Mobile" is a science requirement here, not a convenience.
- **McMaster part numbers are not in this repo** because their catalogue is
  JavaScript-only and I could not verify them. The decks give the exact category
  and spec instead, rather than invent numbers that would ship you the wrong metal.
