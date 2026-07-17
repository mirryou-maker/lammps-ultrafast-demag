"""System-size convergence study (PAPER_STRATEGY.md 5.1 item 1, STRATEGY.md
9.61/9.62): switching probability at a single representative condition
(T_e=1400K, duration_mult=2.0, literal literature J1_FeGd, re-derived
radial exchange shape -- the single highest-probability cell found in the
8x8 phase diagram, STRATEGY.md 9.54) as a function of system size N.

Previously (STRATEGY.md 9.36) only two sizes were compared (N=500 vs
N=8788), showing probability collapsing from noisy nonzero values to
near-zero -- but with only two points, "has it converged by N=8788?"
cannot be answered. This script adds two intermediate sizes (N_SIDE=7,9)
to build a proper 4-point convergence curve: N_SIDE in {5,7,9,13} ->
N_atoms in {500, 1372, 2916, 8788}, n=30 replicas each (120 runs total).
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import gdfeco_switching as gfc

HERE = Path(__file__).resolve().parent
RUN_DIR = gfc.RUN_DIR

assert gfc.J1_FEGD == -0.006803, "expected literal literature J1_FeGd (no inflation)"
assert abs(gfc.J2_COMMON - 0.4050) < 1e-6 and abs(gfc.J3_COMMON - 3.1677) < 1e-6, \
    "expected re-derived radial shape params (STRATEGY.md 9.49)"

N_SIDE_VALUES = [5, 7, 9, 13]
PEAK_TE = 1400.0
DURATION_MULT = 2.0
N_REP = 30


def make_schedule(peak_te, duration_mult):
    base = int(1000 * duration_mult)
    hold = int(2000 * duration_mult)
    mid = peak_te / 2.0
    return [(peak_te, base), (mid, base), (300.0, hold)]


def wilson_interval(k, n, z=1.96):
    import math
    if n == 0:
        return 0.0, 0.0, 0.0
    p = k / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))) / denom
    return p, max(0.0, center - half), min(1.0, center + half)


def main():
    schedule = make_schedule(PEAK_TE, DURATION_MULT)
    csv_path = HERE / "gdfeco_convergence_study.csv"
    csv_f = open(csv_path, "w")
    csv_f.write("N_side,N_atoms,replica,seed_base,final_Fe,final_Gd,switched\n")

    results = []
    for n_side in N_SIDE_VALUES:
        gfc.N_SIDE = n_side
        n_atoms_expected = 4 * n_side ** 3
        data_path = RUN_DIR / f"gdfeco_conv_N{n_atoms_expected}.data"
        n_atoms, n_gd = gfc.build_data_file(data_path)
        print(f"\n=== N_SIDE={n_side} -> {n_atoms} atoms ({n_gd} Gd) ===")

        n_switched = 0
        for rep in range(N_REP):
            seed_base = 1100000 + rep * 449
            key = f"conv_N{n_atoms}_r{rep}"
            rows = gfc.run_case(data_path, schedule, key, seed_base=seed_base)
            switched, mfeF, mgdF = gfc.classify_switching(rows)
            n_switched += int(switched)
            csv_f.write(f"{n_side},{n_atoms},{rep},{seed_base},"
                        f"{mfeF:.6f},{mgdF:.6f},{int(switched)}\n")
            if (rep + 1) % 10 == 0:
                print(f"  {rep+1}/{N_REP} done, running total switched={n_switched}")
        csv_f.flush()

        p, lo, hi = wilson_interval(n_switched, N_REP)
        results.append((n_atoms, p, lo, hi, n_switched))
        print(f"N={n_atoms}: P(switch)={p:.3f} [{lo:.3f}, {hi:.3f}] ({n_switched}/{N_REP})")

    csv_f.close()
    print(f"\nSaved {csv_path}")

    # restore N_SIDE to the project-standard 13 for any subsequent scripts
    gfc.N_SIDE = 13

    Ns = [r[0] for r in results]
    ps = [r[1] for r in results]
    los = [r[1] - r[2] for r in results]
    his = [r[3] - r[1] for r in results]

    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    ax.errorbar(Ns, ps, yerr=[los, his], fmt="o-", color="tab:blue",
                capsize=4, ms=8, lw=1.5)
    ax.set_xscale("log")
    ax.set_xlabel("N (atoms)")
    ax.set_ylabel("switching probability")
    ax.set_ylim(-0.02, max(ps) + max(his) + 0.05)
    ax.set_title("System-size convergence of switching probability\n"
                 f"(T_e={PEAK_TE:.0f}K, duration_mult={DURATION_MULT}, literal literature "
                 "J1_FeGd, re-derived shape, n=30/size -- STRATEGY.md 9.62)")
    ax.grid(alpha=0.3, which="both")
    for N, p, lo, hi, k in results:
        ax.annotate(f"{p:.2f}\n({k}/{N_REP})", (N, p), textcoords="offset points",
                     xytext=(0, 12), ha="center", fontsize=8)
    fig.tight_layout()
    png_path = HERE / "gdfeco_convergence_study_plot.png"
    fig.savefig(png_path, dpi=150)
    print(f"Saved {png_path}")
    print("\nAll done.")


if __name__ == "__main__":
    main()
