"""Fig. 5(c): direct comparison vs Ostler et al., Nat. Commun. 3, 666 (2012),
Fig. 2 (10 T applied-field case).

Overlays our corrected-LAMMPS sublattice transients m_z(t) under a 10 T
field opposing the reversal (gdfeco_ostler_field10T.py output) on the
digitized VAMPIRE curves from Ostler 2012 Fig. 2 (10 T panel).

Inputs:
  ostler2012_fig2_Fe.csv  -- digitized (time_s, mz_normalized), no header
  ostler2012_fig2_Gd.csv  -- digitized (time_s, mz_absolute_muB), no header;
                             pre-pulse baseline at negative times
  gdfeco_representative_transient_10T.csv -- ours (time_ps, mz_fe, mz_gd,
                             already normalized to |m_z(0)|)

Each digitized curve is normalized by the magnitude of its own pre-pulse
value (mean of the earliest points), preserving sign, so all curves share
the axis m_z/|m_z(0)|. Copyright: digitized data points replotted with
citation (standard practice); the original figure image is not reproduced.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OURS = HERE / "gdfeco_representative_transient_10T.csv"


def smooth(y, w=7):
    """Centered moving average with edge shrinking (digitization noise)."""
    n = len(y)
    out = []
    for i in range(n):
        h = min(w // 2, i, n - 1 - i)
        seg = y[i - h:i + h + 1]
        out.append(sum(seg) / len(seg))
    return out


def read_digitized(path):
    pts = []
    with open(path, newline="") as f:
        for row in csv.reader(f):
            if len(row) >= 2 and row[0].strip():
                pts.append((float(row[0]) * 1e12, float(row[1])))  # s -> ps
    pts.sort(key=lambda p: p[0])
    # normalize by pre-pulse magnitude: mean |m| of the first few points
    base = sum(abs(m) for _, m in pts[:3]) / 3
    return [t for t, _ in pts], smooth([m / base for _, m in pts])


def main():
    fig, ax = plt.subplots(figsize=(6.5, 4.5))

    for species, color in [("Fe", "tab:blue"), ("Gd", "tab:red")]:
        t, m = read_digitized(HERE / f"ostler2012_fig2_{species}.csv")
        ax.plot(t, m, "--", lw=1.5, color=color,
                label=f"{species} (Ostler 2012, VAMPIRE, 10 T)")

    with open(OURS, newline="") as f:
        rows = [(float(r["time_ps"]), float(r["mz_fe"]), float(r["mz_gd"]))
                for r in csv.DictReader(f)]
    t = [r[0] for r in rows]
    ax.plot(t, [r[1] for r in rows], lw=2, color="tab:blue",
            label="Fe (this work, LAMMPS corrected, 10 T)")
    ax.plot(t, [r[2] for r in rows], lw=2, color="tab:red",
            label="Gd (this work, LAMMPS corrected, 10 T)")

    ax.axhline(0, color="0.7", lw=0.8)
    ax.set_xlabel("time (ps)")
    ax.set_ylabel(r"$m_z / |m_z(0)|$")
    ax.legend(fontsize=6.4, loc="lower right")
    fig.tight_layout()
    fig.savefig(HERE / "fig5c_ostler_comparison.png", dpi=300)
    print("Saved fig5c_ostler_comparison.png")


if __name__ == "__main__":
    main()
