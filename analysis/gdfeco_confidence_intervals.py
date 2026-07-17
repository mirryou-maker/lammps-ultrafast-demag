"""Wilson score confidence intervals for the 8x8 switching-probability
phase diagram (STRATEGY.md 9.54/9.61, PAPER_STRATEGY.md 5.1 item 2).

Pure post-processing of gdfeco_prob_phasediagram_8x8.csv -- no new LAMMPS
runs. For each (peak_Te, duration_mult) cell, computes the point estimate
p=k/n plus a 95% Wilson score interval (more reliable than the normal
approximation at small n and p near 0), and re-renders the phase diagram
with the interval width annotated.
"""

import csv
import math
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import sys

HERE = Path(__file__).resolve().parent

# STRATEGY.md 9.71: accept an optional CSV filename + output-suffix pair on
# the command line so this script can be reused for the moment-corrected
# grid (STRATEGY.md 9.69) without duplicating code. Defaults reproduce the
# original STRATEGY.md 9.61 (uncorrected) analysis unchanged.
if len(sys.argv) >= 3:
    CSV_PATH = HERE / sys.argv[1]
    SUFFIX = sys.argv[2]
else:
    CSV_PATH = HERE / "gdfeco_prob_phasediagram_8x8.csv"
    SUFFIX = ""

PEAK_TE_VALUES = [800.0, 1100.0, 1400.0, 1700.0, 2000.0, 2300.0, 2600.0, 2900.0]
DURATION_MULTIPLIERS = [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25]


def wilson_interval(k, n, z=1.96):
    """95% Wilson score interval for a binomial proportion."""
    if n == 0:
        return 0.0, 0.0, 0.0
    p = k / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))) / denom
    return p, max(0.0, center - half), min(1.0, center + half)


def main():
    counts = defaultdict(lambda: [0, 0])  # (Te, d) -> [n_switched, n_total]
    with open(CSV_PATH) as f:
        for row in csv.DictReader(f):
            key = (float(row["peak_Te"]), float(row["duration_mult"]))
            counts[key][1] += 1
            counts[key][0] += int(row["switched"])

    results = {}
    for key, (k, n) in counts.items():
        p, lo, hi = wilson_interval(k, n)
        results[key] = (p, lo, hi, k, n)

    csv_out = HERE / f"gdfeco_prob_phasediagram_8x8_with_CI{SUFFIX}.csv"
    with open(csv_out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["peak_Te", "duration_mult", "k_switched", "n_total",
                    "p_hat", "wilson_95_lo", "wilson_95_hi", "ci_width"])
        for Te in PEAK_TE_VALUES:
            for d in DURATION_MULTIPLIERS:
                p, lo, hi, k, n = results[(Te, d)]
                w.writerow([Te, d, k, n, f"{p:.4f}", f"{lo:.4f}", f"{hi:.4f}", f"{hi-lo:.4f}"])
    print(f"Saved {csv_out}")

    # print the widest and narrowest intervals for context
    widths = [(hi - lo, Te, d, p, k, n) for (Te, d), (p, lo, hi, k, n) in results.items()]
    widths.sort(reverse=True)
    print("\nWidest 95% CIs (least certain cells):")
    for w_, Te, d, p, k, n in widths[:5]:
        print(f"  Te={Te:6.0f}K d={d:.2f}  p={p:.2f} ({k}/{n})  95% CI width={w_:.2f}")
    print("\nNarrowest 95% CIs (most certain cells, mostly the all-zero ones):")
    for w_, Te, d, p, k, n in widths[-5:]:
        print(f"  Te={Te:6.0f}K d={d:.2f}  p={p:.2f} ({k}/{n})  95% CI width={w_:.2f}")

    # figure: point estimate heatmap with CI width as cell-text annotation
    p_grid = np.zeros((len(PEAK_TE_VALUES), len(DURATION_MULTIPLIERS)))
    ci_grid = np.zeros_like(p_grid)
    for i, Te in enumerate(PEAK_TE_VALUES):
        for j, d in enumerate(DURATION_MULTIPLIERS):
            p, lo, hi, k, n = results[(Te, d)]
            p_grid[i, j] = p
            ci_grid[i, j] = hi - lo

    fig, ax = plt.subplots(figsize=(9.5, 8))
    im = ax.imshow(p_grid, origin="lower", cmap="viridis", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(DURATION_MULTIPLIERS)))
    ax.set_xticklabels([f"{v:.2f}" for v in DURATION_MULTIPLIERS], fontsize=8)
    ax.set_yticks(range(len(PEAK_TE_VALUES)))
    ax.set_yticklabels([f"{t:.0f}" for t in PEAK_TE_VALUES], fontsize=8)
    ax.set_xlabel("cooling duration multiplier")
    ax.set_ylabel("peak electron temperature [K]")
    for i in range(len(PEAK_TE_VALUES)):
        for j in range(len(DURATION_MULTIPLIERS)):
            p = p_grid[i, j]
            ci = ci_grid[i, j]
            ax.text(j, i, f"{p:.2f}\n±{ci/2:.2f}", ha="center", va="center",
                     color="white" if p < 0.5 else "black", fontsize=6.5)
    fig.colorbar(im, ax=ax, label="switching probability (point estimate)")
    title_tag = "MOMENT-CORRECTED, STRATEGY.md 9.71" if SUFFIX else "STRATEGY.md 9.61"
    ax.set_title(f"GdFeCo switching phase diagram with 95% Wilson CI half-width (±)\n"
                 f"N=8788, re-derived radial shape, literal literature J1_FeGd, n=20/cell "
                 f"-- {title_tag}")
    fig.tight_layout()
    png_path = HERE / f"gdfeco_prob_phasediagram_8x8_with_CI{SUFFIX}.png"
    fig.savefig(png_path, dpi=150)
    print(f"\nSaved {png_path}")


if __name__ == "__main__":
    main()
