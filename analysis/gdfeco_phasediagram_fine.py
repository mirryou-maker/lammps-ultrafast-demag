"""Refined 2D phase diagram (STRATEGY.md 9.45, items 1-2): finer cooling
duration resolution around the d=1.5 local maximum found in 9.44, AND a
finer J1_FeGd sweep around the -0.0140~-0.0200 window that revived
switching (9.42/9.44), combined into one grid.

peak T_e is fixed at 2500K (the value that gave the single highest cell
probability, 0.20, in 9.44's coarse grid) -- 9.44 found T_e itself has no
clear monotonic trend among 1500/2000/2500K, so refining T_e further is
lower priority than refining duration/coupling (STRATEGY.md 9.45 items
1-2 explicitly).

Grid: duration_mult in {1.0, 1.25, 1.5, 1.75, 2.0} (5 values, bracketing
the d=1.5 peak from 9.44) x J1_FeGd in {-0.0140, -0.0160, -0.0180,
-0.0200, -0.0220} (5 values, bracketing/extending the 9.42/9.44 window),
n=20 replicas/cell (reduced from 30 to keep the 25-cell grid's total run
count comparable to 9.44's 480-run budget: 25*20=500 runs).
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import gdfeco_switching as gfc

HERE = Path(__file__).resolve().parent
RUN_DIR = gfc.RUN_DIR

assert gfc.N_SIDE == 13, f"expected N_SIDE=13 (8788 atoms), got {gfc.N_SIDE}"

PEAK_TE_FIXED = 2500.0
DURATION_MULTIPLIERS = [1.0, 1.25, 1.5, 1.75, 2.0]
J1_FEGD_VALUES = [-0.0140, -0.0160, -0.0180, -0.0200, -0.0220]
N_REP = 20


def make_schedule(peak_te, duration_mult):
    base = int(1000 * duration_mult)
    hold = int(2000 * duration_mult)
    mid = peak_te / 2.0
    return [(peak_te, base), (mid, base), (300.0, hold)]


def main():
    data_path = RUN_DIR / "gdfeco.data"
    n_atoms, n_gd = gfc.build_data_file(data_path)
    print(f"Box: {n_atoms} atoms ({n_gd} Gd, {n_atoms - n_gd} Fe), "
          f"peak_Te fixed at {PEAK_TE_FIXED}K\n")
    print(f"Grid: {len(DURATION_MULTIPLIERS)}x{len(J1_FEGD_VALUES)} "
          f"x n={N_REP} = {len(DURATION_MULTIPLIERS)*len(J1_FEGD_VALUES)*N_REP} runs\n")

    prob_grid = np.zeros((len(J1_FEGD_VALUES), len(DURATION_MULTIPLIERS)))
    csv_path = HERE / "gdfeco_prob_phasediagram_fine.csv"
    csv_f = open(csv_path, "w")
    csv_f.write("peak_Te,duration_mult,J1_FeGd,replica,seed_base,final_Fe,final_Gd,switched\n")

    for i, j1 in enumerate(J1_FEGD_VALUES):
        gfc.J1_FEGD = j1
        for j, dmult in enumerate(DURATION_MULTIPLIERS):
            schedule = make_schedule(PEAK_TE_FIXED, dmult)
            key = f"fine_J{abs(j1):.4f}_d{dmult}".replace(".", "p")
            n_switched = 0
            for rep in range(N_REP):
                seed_base = 600000 + rep * 271
                rows = gfc.run_case(data_path, schedule, f"{key}_r{rep}", seed_base=seed_base)
                switched, mfeF, mgdF = gfc.classify_switching(rows)
                n_switched += int(switched)
                csv_f.write(f"{PEAK_TE_FIXED},{dmult},{j1},{rep},{seed_base},"
                            f"{mfeF:.6f},{mgdF:.6f},{int(switched)}\n")
            prob = n_switched / N_REP
            prob_grid[i, j] = prob
            print(f"  J1_FeGd={j1:+.4f}  duration_mult={dmult:.2f}  "
                  f"P(switch)={prob:.2f} ({n_switched}/{N_REP})")
    csv_f.close()
    print(f"Saved {csv_path}")

    fig, ax = plt.subplots(figsize=(7.5, 6.5))
    im = ax.imshow(prob_grid, origin="lower", cmap="viridis", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(DURATION_MULTIPLIERS)))
    ax.set_xticklabels(DURATION_MULTIPLIERS)
    ax.set_yticks(range(len(J1_FEGD_VALUES)))
    ax.set_yticklabels([f"{v:+.4f}" for v in J1_FEGD_VALUES])
    ax.set_xlabel("cooling duration multiplier")
    ax.set_ylabel(r"$J_{Fe-Gd}$ [eV]")
    for i in range(len(J1_FEGD_VALUES)):
        for j in range(len(DURATION_MULTIPLIERS)):
            ax.text(j, i, f"{prob_grid[i,j]:.2f}", ha="center", va="center",
                     color="white" if prob_grid[i, j] < 0.5 else "black", fontsize=10)
    fig.colorbar(im, ax=ax, label="switching probability")
    ax.set_title(f"GdFeCo switching phase diagram (refined), N=8788, peak T_e={PEAK_TE_FIXED:.0f}K\n"
                 f"(n={N_REP} replicas/cell -- STRATEGY.md 9.46, refines 9.44's coarse grid)")
    fig.tight_layout()
    png_path = HERE / "gdfeco_prob_phasediagram_fine_plot.png"
    fig.savefig(png_path, dpi=150)
    print(f"Saved {png_path}")

    print("\nAll done.")


if __name__ == "__main__":
    main()
