"""Direct comparison figure vs Ostler et al., Nat. Commun. 3, 666 (2012)
(PAPER_STRATEGY.md item 5.1-5; paper Fig. 5 companion).

Overlays our corrected LAMMPS sublattice transients m_z(t) on digitized
VAMPIRE curves from Ostler 2012 Fig. 2 (or Fig. 3), same axes, to show
"qualitatively consistent, quantitatively comparable after the 1/mu fix".

PREPARATION REQUIRED (manual, ~15 min):
  1. Digitize the Fe and Gd m_z(t) curves from Ostler 2012 Fig. 2 with
     WebPlotDigitizer (https://automeris.io/WebPlotDigitizer) or similar.
  2. Save as CSV files with two columns (time_ps, mz), no header:
        paper/ostler2012_fig2_fe.csv
        paper/ostler2012_fig2_gd.csv
  3. Copyright note: digitized *data points* replotted in our own figure
     with citation are standard practice; do NOT reproduce the original
     figure image itself without publisher permission.

Our transients are read from the moment-correction validation run output;
regenerate with analysis/gdfeco_moment_correction_validate.py if absent.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ANALYSIS = HERE.parent / "analysis"

DIGITIZED = {
    "Fe (Ostler 2012, VAMPIRE)": HERE / "ostler2012_fig2_fe.csv",
    "Gd (Ostler 2012, VAMPIRE)": HERE / "ostler2012_fig2_gd.csv",
}
# Our m_z(t): CSV with columns time_ps, mz_fe, mz_gd -- export a
# representative corrected switching trajectory to this file.
OURS = ANALYSIS / "gdfeco_representative_transient_corrected.csv"


def read_xy(path):
    with open(path, newline="") as f:
        return list(zip(*[(float(a), float(b)) for a, b in csv.reader(f)]))


def main():
    missing = [p for p in [*DIGITIZED.values(), OURS] if not p.exists()]
    if missing:
        raise SystemExit("Missing input files (see module docstring):\n  " +
                         "\n  ".join(str(p) for p in missing))

    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    for label, path in DIGITIZED.items():
        t, m = read_xy(path)
        ax.plot(t, m, "--", lw=1.5, label=label)

    with open(OURS, newline="") as f:
        rdr = csv.DictReader(f)
        rows = [(float(r["time_ps"]), float(r["mz_fe"]), float(r["mz_gd"])) for r in rdr]
    t = [r[0] for r in rows]
    ax.plot(t, [r[1] for r in rows], lw=2, label="Fe (this work, LAMMPS corrected)")
    ax.plot(t, [r[2] for r in rows], lw=2, label="Gd (this work, LAMMPS corrected)")

    ax.axhline(0, color="0.7", lw=0.8)
    ax.set_xlabel("time (ps)")
    ax.set_ylabel(r"$m_z / m_z(0)$")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(HERE / "fig_ostler_comparison.png", dpi=300)
    print("Saved fig_ostler_comparison.png")


if __name__ == "__main__":
    main()
