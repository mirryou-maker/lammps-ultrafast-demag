"""Sensitivity scan of damping (alpha_t) and anisotropy (K)
(PAPER_STRATEGY.md item 5.2-7; paper Supplementary figure).

Both are fixed at literature values in the main text; reviewers may ask how
robust the switching probability is. This scans each by x0.5 / x0.75 / x1.0
/ x1.5 (one-at-a-time, the other held at baseline) at the representative
near-optimal condition (peak Te = 2500 K, duration_mult = 2.0), n = 20
replicas each, moment correction ON, N = 8788.

Runtime: 7 distinct parameter points x 20 runs -- substantial (comparable
to two rows of the 8x8 phase diagram). Outputs CSV + plot with Wilson CIs.
"""
import csv
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import gdfeco_switching as gfc

gfc.MOMENT_CORRECTION = True

HERE = Path(__file__).resolve().parent
N_REPLICAS = 20
SCHEDULE = [(2500.0, 2000), (1200.0, 2000), (500.0, 2000), (300.0, 4000)]  # d=2.0
SCALES = [0.5, 0.75, 1.0, 1.5]
ALPHA_BASE = gfc.ALPHA_FE
K_BASE = gfc.ANISO_K


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0, 1.0
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return p, (c - h) / d, (c + h) / d


def run_point(tag, alpha, K, data_path):
    gfc.ALPHA_FE = gfc.ALPHA_GD = alpha
    gfc.ANISO_K = K
    k = 0
    for rep in range(N_REPLICAS):
        rows = gfc.run_case(data_path, SCHEDULE, f"sens_{tag}_r{rep}",
                            seed_base=770000 + hash(tag) % 10000 * 100 + rep * 449)
        switched, _, _ = gfc.classify_switching(rows)
        k += int(switched)
    return k


def main():
    data_path = gfc.RUN_DIR / "gdfeco_sens.data"
    gfc.RUN_DIR.mkdir(exist_ok=True)
    gfc.build_data_file(data_path)

    results = []  # (param, scale, k, n, p, lo, hi)
    for s in SCALES:
        k = run_point(f"alpha{s}", ALPHA_BASE * s, K_BASE, data_path)
        results.append(("alpha_t", s, k, N_REPLICAS, *wilson(k, N_REPLICAS)))
        print(f"alpha_t x{s}: {k}/{N_REPLICAS}")
    for s in SCALES:
        if s == 1.0:
            continue  # baseline already run in the alpha loop
        k = run_point(f"K{s}", ALPHA_BASE, K_BASE * s, data_path)
        results.append(("K", s, k, N_REPLICAS, *wilson(k, N_REPLICAS)))
        print(f"K x{s}: {k}/{N_REPLICAS}")

    with open(HERE / "gdfeco_sensitivity_scan.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["param", "scale", "k", "n", "p_hat", "wilson_lo", "wilson_hi"])
        w.writerows(results)

    fig, ax = plt.subplots(figsize=(6, 4))
    for param, marker in [("alpha_t", "o"), ("K", "s")]:
        pts = [r for r in results if r[0] == param]
        if param == "K":  # baseline point (scale 1.0) shared with the alpha scan
            pts += [("K", 1.0, *r[2:]) for r in results
                    if r[0] == "alpha_t" and r[1] == 1.0]
        pts = sorted(pts, key=lambda r: r[1])
        xs = [r[1] for r in pts]
        ps = [r[4] for r in pts]
        # clamp: at p=1.0 the Wilson bound can undershoot p by float epsilon
        err = [[max(0.0, r[4] - r[5]) for r in pts],
               [max(0.0, r[6] - r[4]) for r in pts]]
        ax.errorbar(xs, ps, yerr=err, marker=marker, capsize=3, label=param)
    ax.set_xlabel("parameter scale factor (x literature value)")
    ax.set_ylabel("switching probability (Wilson 95% CI)")
    ax.set_ylim(0, 1)
    ax.legend()
    ax.set_title(f"Sensitivity at Te=2500K, d=2.0, N=8788, n={N_REPLICAS}")
    fig.tight_layout()
    fig.savefig(HERE / "gdfeco_sensitivity_scan_plot.png", dpi=200)
    print("Saved gdfeco_sensitivity_scan_plot.png")


if __name__ == "__main__":
    main()
