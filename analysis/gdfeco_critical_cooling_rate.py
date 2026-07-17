"""Sub-topic D (PAPER_STRATEGY.md 8-D): formalize the "cooling duration
must exceed a threshold" observation (STRATEGY.md 9.44/9.47/9.54, the
single most robust finding across every phase-diagram scan in this
project) as a critical cooling RATE, in analogy with the metallurgical
"critical cooling rate" concept -- a framing more familiar to a magnetism/
materials-science readership than a dimensionless "duration multiplier".

Pure post-processing of the existing 8x8 grid (gdfeco_prob_phasediagram_8x8_with_CI.csv,
STRATEGY.md 9.54/9.61) -- no new LAMMPS runs.

Definition used here: for a given peak T_e, the cooling profile is
(peak_Te, base steps) -> (peak_Te/2, base steps) -> (300K, hold steps),
base=1000*d, hold=2000*d (d=duration_mult), DT=0.0002 ps/step. Define the
average cooling rate as

    R = (peak_Te - 300) / t_total   [K/ps],   t_total = (2*base+hold)*DT

and the "critical cooling rate" R_c(peak_Te) as the fastest rate (largest
R, i.e. smallest d) at which the switching-probability point estimate is
still nonzero for that peak_Te (equivalently, the smallest d with p>0).
"""

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
CSV_PATH = HERE / "gdfeco_prob_phasediagram_8x8_with_CI.csv"
DT = 0.0002

PEAK_TE_VALUES = [800.0, 1100.0, 1400.0, 1700.0, 2000.0, 2300.0, 2600.0, 2900.0]
DURATION_MULTIPLIERS = [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25]


def cooling_rate(peak_te, d):
    base = int(1000 * d)
    hold = int(2000 * d)
    t_total = (2 * base + hold) * DT
    return (peak_te - 300.0) / t_total


def main():
    rows = defaultdict(dict)   # Te -> {d: (p, lo, hi)}
    with open(CSV_PATH) as f:
        for row in csv.DictReader(f):
            Te = float(row["peak_Te"])
            d = float(row["duration_mult"])
            rows[Te][d] = (float(row["p_hat"]), float(row["wilson_95_lo"]), float(row["wilson_95_hi"]))

    print(f"{'peak_Te':>8s} {'d_critical':>11s} {'R_critical [K/ps]':>18s} {'p at d_crit':>12s}")
    crit_Te, crit_R, crit_p = [], [], []
    for Te in PEAK_TE_VALUES:
        d_crit = None
        for d in DURATION_MULTIPLIERS:
            p, lo, hi = rows[Te][d]
            if p > 0:
                d_crit = d
                break
        if d_crit is None:
            print(f"{Te:8.0f} {'none (all p=0)':>11s} {'--':>18s} {'--':>12s}")
            continue
        R = cooling_rate(Te, d_crit)
        p_at = rows[Te][d_crit][0]
        print(f"{Te:8.0f} {d_crit:11.2f} {R:18.1f} {p_at:12.2f}")
        crit_Te.append(Te)
        crit_R.append(R)
        crit_p.append(p_at)

    csv_out = HERE / "gdfeco_critical_cooling_rate.csv"
    with open(csv_out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["peak_Te", "d_critical", "R_critical_K_per_ps", "p_at_d_critical"])
        for Te, R, p in zip(crit_Te, crit_R, crit_p):
            w.writerow([Te, None, f"{R:.1f}", f"{p:.2f}"])
    print(f"\nSaved {csv_out}")

    # also compute, for context, the "hard floor": d=0.5 rate for each Te
    # (the fastest rate tested, always giving p=0 -- an upper bound on R_c)
    hard_floor_R = [cooling_rate(Te, 0.5) for Te in PEAK_TE_VALUES]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5))

    ax1.plot(crit_Te, crit_R, "o-", color="tab:red", ms=8, lw=1.8,
              label="$R_c$ (fastest rate with nonzero switching)")
    ax1.plot(PEAK_TE_VALUES, hard_floor_R, "x--", color="gray", ms=8, lw=1.2,
              label="rate at $d$=0.5 (always $p$=0 -- upper bound on $R_c$)")
    ax1.set_xlabel("peak electron temperature $T_e$ [K]")
    ax1.set_ylabel("cooling rate $R$ [K/ps]")
    ax1.set_title("Critical cooling rate vs. peak $T_e$\n"
                  "(switching requires $R < R_c$, i.e. cooling slower than $R_c$)")
    ax1.legend(fontsize=8)
    ax1.grid(alpha=0.3)

    # heatmap of p_hat vs (Te, R) instead of (Te, d) -- rate framing
    R_grid = np.array([[cooling_rate(Te, d) for d in DURATION_MULTIPLIERS] for Te in PEAK_TE_VALUES])
    p_grid = np.array([[rows[Te][d][0] for d in DURATION_MULTIPLIERS] for Te in PEAK_TE_VALUES])
    for i, Te in enumerate(PEAK_TE_VALUES):
        order = np.argsort(R_grid[i])
        ax2.plot(R_grid[i][order], p_grid[i][order], "o-", ms=4, lw=1,
                  label=f"{Te:.0f} K", alpha=0.85)
    ax2.set_xlabel("cooling rate $R$ [K/ps]")
    ax2.set_ylabel("switching probability")
    ax2.set_title("Switching probability vs. cooling rate,\nby peak $T_e$")
    ax2.legend(fontsize=7, ncol=2, title="peak $T_e$")
    ax2.grid(alpha=0.3)

    fig.suptitle("GdFeCo switching reframed via critical cooling rate "
                 "(STRATEGY.md 9.63, sub-topic D)")
    fig.tight_layout()
    png_path = HERE / "gdfeco_critical_cooling_rate_plot.png"
    fig.savefig(png_path, dpi=150)
    print(f"Saved {png_path}")


if __name__ == "__main__":
    main()
