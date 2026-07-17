"""Repeat of the N=8788 2D phase diagram (STRATEGY.md 9.36) but with
J1_FeGd fixed at -0.0200 eV (~3x the literature -0.006803, the stronger of
the two values that revived switching in the N=8788 confirmation scan,
STRATEGY.md 9.42) instead of the literature-nominal value that gave 0.00
switching probability everywhere.

Same grid as 9.36 (PEAK_TE_VALUES x DURATION_MULTIPLIERS, n=30/cell) for
direct comparability -- only the coupling constant changes. Goal: locate
the actual switching phase boundary now that the model is inside a
parameter regime where switching is known to occur (STRATEGY.md 9.42 found
slow cooling, which corresponds to duration_mult=2.0 in this grid's
3-stage schedule family, gives ~30% switching probability with this
coupling).
"""

import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import gdfeco_switching as gfc

HERE = Path(__file__).resolve().parent
RUN_DIR = gfc.RUN_DIR
DT = gfc.DT

assert gfc.N_SIDE == 13, f"expected N_SIDE=13 (8788 atoms), got {gfc.N_SIDE}"

J1_FEGD_FIXED = -0.0200   # STRATEGY.md 9.42: confirmed to revive switching at N=8788
N_REP_2D = 30

PEAK_TE_VALUES = [800.0, 1500.0, 2000.0, 2500.0]
DURATION_MULTIPLIERS = [0.5, 1.0, 1.5, 2.0]


def make_schedule(peak_te, duration_mult):
    base = int(1000 * duration_mult)
    hold = int(2000 * duration_mult)
    mid = peak_te / 2.0
    return [(peak_te, base), (mid, base), (300.0, hold)]


def main():
    gfc.J1_FEGD = J1_FEGD_FIXED   # monkey-patch: make_input() reads this by name
    data_path = RUN_DIR / "gdfeco.data"
    n_atoms, n_gd = gfc.build_data_file(data_path)
    print(f"Box: {n_atoms} atoms ({n_gd} Gd, {n_atoms - n_gd} Fe), "
          f"J1_FeGd fixed at {J1_FEGD_FIXED} eV\n")

    print("=" * 70)
    print(f"2D phase diagram (strong coupling), peak Te x cooling duration "
          f"(n={N_REP_2D} per cell)")
    print("=" * 70)

    prob_grid = np.zeros((len(PEAK_TE_VALUES), len(DURATION_MULTIPLIERS)))
    csv_path = HERE / "gdfeco_prob_phasediagram_strongJ.csv"
    csv_f = open(csv_path, "w")
    csv_f.write("peak_Te,duration_mult,replica,seed_base,final_Fe,final_Gd,switched\n")

    for i, peak_te in enumerate(PEAK_TE_VALUES):
        for j, dmult in enumerate(DURATION_MULTIPLIERS):
            schedule = make_schedule(peak_te, dmult)
            key = f"strongJ_Te{int(peak_te)}_d{dmult}".replace(".", "p")
            n_switched = 0
            for rep in range(N_REP_2D):
                seed_base = 500000 + rep * 251
                rows = gfc.run_case(data_path, schedule, f"{key}_r{rep}", seed_base=seed_base)
                switched, mfeF, mgdF = gfc.classify_switching(rows)
                n_switched += int(switched)
                csv_f.write(f"{peak_te},{dmult},{rep},{seed_base},"
                            f"{mfeF:.6f},{mgdF:.6f},{int(switched)}\n")
            prob = n_switched / N_REP_2D
            prob_grid[i, j] = prob
            print(f"  Te={peak_te:6.0f}K  duration_mult={dmult:.1f}  "
                  f"P(switch)={prob:.2f} ({n_switched}/{N_REP_2D})")
    csv_f.close()
    print(f"Saved {csv_path}")

    fig, ax = plt.subplots(figsize=(7, 6))
    im = ax.imshow(prob_grid, origin="lower", cmap="viridis", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(DURATION_MULTIPLIERS)))
    ax.set_xticklabels(DURATION_MULTIPLIERS)
    ax.set_yticks(range(len(PEAK_TE_VALUES)))
    ax.set_yticklabels([f"{t:.0f}" for t in PEAK_TE_VALUES])
    ax.set_xlabel("cooling duration multiplier (x1000 steps baseline)")
    ax.set_ylabel("peak electron temperature [K]")
    for i in range(len(PEAK_TE_VALUES)):
        for j in range(len(DURATION_MULTIPLIERS)):
            ax.text(j, i, f"{prob_grid[i,j]:.2f}", ha="center", va="center",
                     color="white" if prob_grid[i, j] < 0.5 else "black", fontsize=10)
    fig.colorbar(im, ax=ax, label="switching probability")
    ax.set_title(f"GdFeCo switching phase diagram, N=8788, J1_FeGd={J1_FEGD_FIXED} eV\n"
                 f"(n={N_REP_2D} replicas/cell -- STRATEGY.md 9.44, cf. 9.36 which used literature J1=-0.0068)")
    fig.tight_layout()
    png_path = HERE / "gdfeco_prob_phasediagram_strongJ_plot.png"
    fig.savefig(png_path, dpi=150)
    print(f"Saved {png_path}")

    print("\nAll done.")


if __name__ == "__main__":
    main()
