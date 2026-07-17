"""B3 (REVISION_PLAN): re-verification of convergence at and beyond N=8788.

Reruns ONE representative near-optimal phase-diagram cell (peak Te = 2500 K,
duration_mult = 2.0, moment correction ON) at N_SIDE = 13 (8788 atoms,
the production size), 16 (16384), and 18 (23328), n = 20 replicas each,
to check whether the production size is still affected by finite-size
effects. Wilson 95% CIs. Outputs CSV + plot extending the corrected
convergence curve (fig7b) to larger N.

WARNING: very expensive -- 60 runs at up to 2.7x the production size.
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
N_SIDES = [13, 16, 18]


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return p, (c - h) / d, (c + h) / d


def main():
    gfc.RUN_DIR.mkdir(exist_ok=True)
    results = []
    for ns in N_SIDES:
        gfc.N_SIDE = ns
        data_path = gfc.RUN_DIR / f"gdfeco_largeN_ns{ns}.data"
        n_atoms, n_gd = gfc.build_data_file(data_path)
        k = 0
        for rep in range(N_REPLICAS):
            rows = gfc.run_case(data_path, SCHEDULE, f"largeN_ns{ns}_r{rep}",
                                seed_base=880000 + ns * 1000 + rep * 449)
            switched, _, _ = gfc.classify_switching(rows)
            k += int(switched)
            print(f"N_SIDE={ns} ({n_atoms} atoms) rep {rep}: "
                  f"{'SWITCHED' if switched else 'no'} (running {k}/{rep+1})",
                  flush=True)
        p, lo, hi = wilson(k, N_REPLICAS)
        results.append((ns, n_atoms, k, N_REPLICAS, p, lo, hi))
        print(f"=== N_SIDE={ns}: P = {p:.2f} [{lo:.2f},{hi:.2f}] ({k}/{N_REPLICAS})",
              flush=True)

    with open(HERE / "gdfeco_convergence_recheck_largeN.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["N_side", "N_atoms", "k", "n", "p_hat", "wilson_lo", "wilson_hi"])
        w.writerows(results)

    fig, ax = plt.subplots(figsize=(6, 4))
    xs = [r[1] for r in results]
    ps = [r[4] for r in results]
    err = [[r[4] - r[5] for r in results], [r[6] - r[4] for r in results]]
    ax.errorbar(xs, ps, yerr=err, marker="o", capsize=3)
    ax.set_xlabel("system size N (atoms)")
    ax.set_ylabel("switching probability (Wilson 95% CI)")
    ax.set_ylim(0, 1)
    ax.set_title(f"Large-N convergence recheck, Te=2500K, d=2.0, n={N_REPLICAS}")
    fig.tight_layout()
    fig.savefig(HERE / "gdfeco_convergence_recheck_largeN_plot.png", dpi=200)
    print("Saved gdfeco_convergence_recheck_largeN_plot.png")


if __name__ == "__main__":
    main()
