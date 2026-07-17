"""Confirmation run (STRATEGY.md 9.41, item 1): does switching survive at
N=8788 atoms if J1_FeGd is increased 2-3x above the literature value?

STRATEGY.md 9.36/9.38 found that at N=8788 with the literature-nominal
J1_FeGd=-0.006803 eV, switching probability was 0.00 for every schedule and
every (peak Te, cooling duration) cell tried, and no transient
ferromagnetic-like state appeared either -- the system just demagnetizes
and stays near zero. STRATEGY.md 9.40's cheap N=500 pre-scan found a
qualitatively clean threshold: J1_FeGd at half the literature value never
switches in ANY of 25 composition/replica cells, while literature value and
above show a nonzero (if noisy) fraction, increasing further with stronger
coupling.

This script tests directly whether that trend survives finite-size-noise
suppression: run the same baseline and slow-cooling schedules at N=8788,
Gd fraction fixed at the literature-nominal 0.25, but with J1_FeGd set to
-0.0140 and -0.0200 eV (2x and ~3x the literature magnitude) instead of
-0.006803, n=15 replicas per (schedule, J1_FeGd) cell.

Reuses gdfeco_switching.py's box/pair/fix construction via import;
monkey-patches gfc.J1_FEGD before each build_data_file/run_case call since
make_input() reads the module-global J1_FEGD by name at call time.
"""

import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import gdfeco_switching as gfc

HERE = Path(__file__).resolve().parent
DT = gfc.DT

# N_SIDE is already 13 (8788 atoms) from STRATEGY.md 9.35/9.36's edit to
# gdfeco_switching.py -- confirm and keep it.
assert gfc.N_SIDE == 13, f"expected N_SIDE=13 (8788 atoms), got {gfc.N_SIDE}"

SCHEDULES_TO_TEST = {
    "baseline": gfc.SCHEDULES["baseline (1500-800-400-300K, 1k/1k/1k/2k steps)"],
    "slow cooling": gfc.SCHEDULES["slow cooling (double durations)"],
}
J1_FEGD_VALUES = [-0.0140, -0.0200]
N_REPLICAS = 15


def main():
    print(f"Confirmation scan: N={4*gfc.N_SIDE**3} atoms, "
          f"{len(SCHEDULES_TO_TEST)} schedules x {len(J1_FEGD_VALUES)} J1_FeGd "
          f"values x n={N_REPLICAS} replicas "
          f"({len(SCHEDULES_TO_TEST)*len(J1_FEGD_VALUES)*N_REPLICAS} runs total)\n")

    results = {}
    csv_path = HERE / "gdfeco_strong_coupling_confirm.csv"
    csv_f = open(csv_path, "w")
    csv_f.write("schedule,J1_FeGd,replica,seed_base,final_Fe,final_Gd,switched\n")

    data_path_cache = {}

    for sched_label, schedule in SCHEDULES_TO_TEST.items():
        for j1 in J1_FEGD_VALUES:
            gfc.J1_FEGD = j1   # monkey-patch module global read by make_input()
            n_switched = 0
            key_base = f"{re.sub(r'[^a-zA-Z0-9]+', '_', sched_label)}_J{abs(j1):.4f}".replace(".", "p")
            for rep in range(N_REPLICAS):
                seed_base = 400000 + rep * 233
                # rebuild the box per replica so Gd/Fe placement (SEED-based
                # random assignment) is independent -- reuse gfc.SEED override
                gfc.SEED = seed_base
                data_path = HERE / "gdfeco" / f"box_confirm_{key_base}_r{rep}.data"
                gfc.build_data_file(data_path)
                rows = gfc.run_case(data_path, schedule, f"confirm_{key_base}_r{rep}",
                                     seed_base=seed_base)
                switched, mfeF, mgdF = gfc.classify_switching(rows)
                n_switched += int(switched)
                csv_f.write(f"{sched_label},{j1},{rep},{seed_base},"
                            f"{mfeF:.6f},{mgdF:.6f},{int(switched)}\n")
            prob = n_switched / N_REPLICAS
            results[(sched_label, j1)] = prob
            print(f"  schedule={sched_label:15s} J1_FeGd={j1:+.4f}  "
                  f"P(switch)={prob:.2f} ({n_switched}/{N_REPLICAS})")
    csv_f.close()
    print(f"\nSaved {csv_path}")

    # bar plot
    labels = [f"{s}\nJ1={j:+.4f}" for (s, j) in results]
    probs = list(results.values())
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(range(len(labels)), probs, color="tab:red")
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel(f"switching probability (n={N_REPLICAS})")
    ax.set_ylim(0, 1)
    ax.set_title("GdFeCo switching at N=8788: literature J1_FeGd=-0.0068 gave 0.00 everywhere\n"
                 "(STRATEGY.md 9.36) -- does 2-3x stronger coupling revive it?")
    fig.tight_layout()
    png_path = HERE / "gdfeco_strong_coupling_confirm_plot.png"
    fig.savefig(png_path, dpi=150)
    print(f"Saved {png_path}")

    print("\nAll done.")


if __name__ == "__main__":
    main()
