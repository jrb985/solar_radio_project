"""
Downloads the open-access source PDFs behind the feasibility deck into references/.

Only open-access material: arXiv preprints, university/institutional copies, and
public project docs. Nothing paywalled. Each file is verified to actually be a
PDF (%PDF magic bytes) -- a 200 response can still be an HTML error page.
"""

import urllib.request
import urllib.error
from pathlib import Path

OUT = Path(__file__).parent / "references"
OUT.mkdir(exist_ok=True)

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

# (filename, url, why it matters)
DOCS = [
    # --- the numbers in the link budget come from these two ------------------
    ("01_quiet-sun-flux-and-spectrometer-calibration.pdf",
     "https://arxiv.org/pdf/1507.04866",
     "Quiet-Sun flux = 55 SFU at 1415 MHz. THE source for the Option A budget, "
     "plus how solar radio spectrometers get calibrated."),

    ("02_sensitivity-linearity-limits-HF-VHF-frontends.pdf",
     "https://arxiv.org/pdf/1603.02868",
     "Galactic background ~1e4 K at 30 MHz falling as f^-2.8. Why you are "
     "SKY-limited at VHF and a cheap receiver is good enough."),

    # --- what you are trying to catch ---------------------------------------
    ("03_review-of-solar-type-III-radio-bursts.pdf",
     "https://discovery.ucl.ac.uk/id/eprint/10168255/1/Reid_t3_reid_ratcliffe_ms1742.pdf",
     "The definitive review of Type III bursts -- your prime target. Drift "
     "rates, durations, brightness. Read this one first."),

    ("04_type-III-spectral-analysis-20kHz-to-410MHz.pdf",
     "https://arxiv.org/pdf/2110.10935",
     "Type III burst flux vs frequency across the whole band. Shows exactly "
     "what survives above the ionospheric cutoff."),

    ("05_type-III-bursts-and-space-weather-statistics.pdf",
     "https://arxiv.org/pdf/2012.01210",
     "How OFTEN bursts happen -- sets your expectations for how long you must "
     "run unattended before catching one."),

    ("06_decameter-type-III-like-bursts.pdf",
     "https://arxiv.org/pdf/1802.07311",
     "The 10-30 MHz decametric regime specifically -- the low edge of what you "
     "can reach from the ground."),

    # --- instruments and detection ------------------------------------------
    ("07_low-freq-solar-bursts-rosse-observatory.pdf",
     "https://arxiv.org/pdf/1204.0943",
     "A small-observatory CALLISTO-class solar spectrograph, described end to "
     "end. Closest published thing to what Option B is."),

    ("08_automated-detection-of-solar-radio-bursts.pdf",
     "https://arxiv.org/pdf/1906.11780",
     "Statistical burst-detection method. This is the algorithm you want in "
     "the Phase 4 pipeline, so you are not eyeballing waterfalls."),

    ("09_MEXART-first-solar-burst-observations-140MHz.pdf",
     "https://arxiv.org/pdf/2201.07828",
     "First-light solar burst detections from a modest array. Useful model for "
     "how to write up a first detection."),

    ("10_estimating-solar-flux-from-sky-brightness-model.pdf",
     "https://arxiv.org/pdf/1701.07798",
     "How to turn counts into absolute solar flux at low frequencies using a "
     "sky model -- directly relevant to your calibration slide."),

    # --- the L-band / small-telescope side ----------------------------------
    ("11_low-cost-21cm-radio-telescope.pdf",
     "https://arxiv.org/pdf/2202.11039",
     "A working low-cost 1420 MHz telescope with an RTL-SDR-class receiver. "
     "The build template for Option A."),

    # --- Option C: VLF flare monitoring -------------------------------------
    ("12_supersid-tracking-solar-flares.pdf",
     "https://solar-center.stanford.edu/sid/publications/Tracking_Solar_Flares_Using_the_Super_SI.pdf",
     "Stanford SuperSID: the whole Option C build and method, from the people "
     "who designed it."),

    ("13_solar-flare-effects-on-lower-ionosphere.pdf",
     "https://arxiv.org/pdf/2109.06558",
     "The physics Option C actually measures -- how flares change the D-layer "
     "and thus VLF propagation."),

    # --- hardware ------------------------------------------------------------
    ("14_rtl-sdr-v4-review.pdf",
     "https://udxf.nl/RTL-SDR-V4-Review.pdf",
     "Independent RTL-SDR Blog V4 review: real measured performance, not the "
     "marketing numbers."),
]

print(f"Fetching {len(DOCS)} open-access PDFs -> {OUT}\n")

ok, failed = [], []
for name, url, why in DOCS:
    dest = OUT / name
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        if not data.startswith(b"%PDF"):
            raise ValueError(f"not a PDF (got {data[:16]!r}) — likely an error page")
        dest.write_bytes(data)
        kb = len(data) / 1024
        print(f"  OK    {name}  ({kb:,.0f} KB)")
        ok.append((name, url, why))
    except Exception as e:
        print(f"  FAIL  {name}  -- {e}")
        failed.append((name, url, why, str(e)))

# --- an index so the folder is navigable, not just 14 opaque filenames -------
lines = ["# Reference library",
         "",
         "Open-access sources behind `Solar-Radio-Feasibility.pptx`.",
         "Downloaded by `fetch_references.py` — re-run it to refresh.",
         "",
         "## Start here",
         "",
         "1. **03** — Type III burst review. What you are hunting.",
         "2. **01** — Quiet-Sun flux. Where the 55 SFU / 54% number comes from.",
         "3. **11** — A working low-cost 1420 MHz telescope. The Option A build.",
         "4. **12** — SuperSID. Option C, essentially off the shelf.",
         "",
         "## All documents",
         ""]
for name, url, why in ok:
    lines += [f"### {name}", "", why, "", f"Source: <{url}>", ""]

if failed:
    lines += ["## Could not be downloaded automatically", ""]
    for name, url, why, err in failed:
        lines += [f"- **{name}** — {why}", f"  - Source: <{url}>",
                  f"  - Error: `{err}`", ""]

(OUT / "README.md").write_text("\n".join(lines), encoding="utf-8")

print(f"\n{len(ok)} downloaded, {len(failed)} failed.")
print(f"Index written to {OUT / 'README.md'}")
