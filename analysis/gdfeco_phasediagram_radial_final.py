"""Final N=8788 confirmation (STRATEGY.md 9.51, item 1): same 2D phase
diagram grid as STRATEGY.md 9.36/9.44 (peak Te x cooling duration, n=30),
but now with the re-derived radial exchange shape (J2=0.4050, J3=3.1677,
STRATEGY.md 9.49) and the LITERAL literature J1_FeGd=-0.006803 eV (no
manual inflation) -- gdfeco_switching.py already has these as its default
module-level values, so this script needs no monkey-patching, just reuses
gfc.run_case()/build_data_file() as-is.

Goal: does the structurally-corrected model reproduce switching robustly
at large N using literal literature parameters, the way STRATEGY.md 9.50's
cheap N=500 validation suggested (probabilities up to 0.50, much higher
than the 9.44/9.47 "inflated coupling" results which topped out at 0.20)?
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
assert gfc.J1_FEGD == -0.006803, "expected literal literature J1_FeGd (no inflation)"
assert abs(gfc.J2_COMMON - 0.4050) < 1e-6 and abs(gfc.J3_COMMON - 3.1677) < 1e-6, \
    "expected re-derived radial shape params (STRATEGY.md 9.49)"

PEAK_TE_VALUES = [800.0, 1500.0, 2000.0, 2500.0]
DURATION_MULTIPLIERS = [0.5, 1.0, 1.5, 2.0]
N_REP = 30


def make_schedule(peak_te, duration_mult):
    base = int(1000 * duration_mult)
    hold = int(2000 * duration_mult)
    mid = peak_te / 2.0
    return [(peak_te, base), (mid, base), (300.0, hold)]


def main():
    data_path = RUN_DIR / "gdfeco.data"
    n_atoms, n_gd = gfc.build_data_file(data_path)
    print(f"Box: {n_atoms} atoms ({n_gd} Gd, {n_atoms - n_gd} Fe)")
    print(f"J1_FeGd={gfc.J1_FEGD} (LITERAL literature value, no inflation), "
          f"J2={gfc.J2_COMMON}, J3={gfc.J3_COMMON} (re-derived shape, STRATEGY.md 9.49)\n")

    prob_grid = np.zeros((len(PEAK_TE_VALUES), len(DURATION_MULTIPLIERS)))
    csv_path = HERE / "gdfeco_prob_phasediagram_radialfinal.csv"
    csv_f = open(csv_path, "w")
    csv_f.write("peak_Te,duration_mult,replica,seed_base,final_Fe,final_Gd,switched\n")

    for i, peak_te in enumerate(PEAK_TE_VALUES):
        for j, dmult in enumerate(DURATION_MULTIPLIERS):
            schedule = make_schedule(peak_te, dmult)
            key = f"radialfinal_Te{int(peak_te)}_d{dmult}".replace(".", "p")
            n_switched = 0
            for rep in range(N_REP):
                seed_base = 900000 + rep * 353
                rows = gfc.run_case(data_path, schedule, f"{key}_r{rep}", seed_base=seed_base)
                switched, mfeF, mgdF = gfc.classify_switching(rows)
                n_switched += int(switched)
                csv_f.write(f"{peak_te},{dmult},{rep},{seed_base},"
                            f"{mfeF:.6f},{mgdF:.6f},{int(switched)}\n")
            prob = n_switched / N_REP
            prob_grid[i, j] = prob
            print(f"  Te={peak_te:6.0f}K  duration_mult={dmult:.1f}  "
                  f"P(switch)={prob:.2f} ({n_switched}/{N_REP})")
    csv_f.close()
    print(f"Saved {csv_path}")

    fig, ax = plt.subplots(figsize=(7, 6))
    im = ax.imshow(prob_grid, origin="lower", cmap="viridis", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(DURATION_MULTIPLIERS)))
    ax.set_xticklabels(DURATION_MULTIPLIERS)
    ax.set_yticks(range(len(PEAK_TE_VALUES)))
    ax.set_yticklabels([f"{t:.0f}" for t in PEAK_TE_VALUES])
    ax.set_xlabel("cooling duration multiplier")
    ax.set_ylabel("peak electron temperature [K]")
    for i in range(len(PEAK_TE_VALUES)):
        for j in range(len(DURATION_MULTIPLIERS)):
            ax.text(j, i, f"{prob_grid[i,j]:.2f}", ha="center", va="center",
                     color="white" if prob_grid[i, j] < 0.5 else "black", fontsize=10)
    fig.colorbar(im, ax=ax, label="switching probability")
    ax.set_title("GdFeCo switching phase diagram, N=8788, re-derived radial shape\n"
                 "LITERAL literature J1_FeGd=-0.006803 eV, n=30/cell -- STRATEGY.md 9.52")
    fig.tight_layout()
    png_path = HERE / "gdfeco_prob_phasediagram_radialfinal_plot.png"
    fig.savefig(png_path, dpi=150)
    print(f"Saved {png_path}")

    print("\nAll done.")


if __name__ == "__main__":
    main()
