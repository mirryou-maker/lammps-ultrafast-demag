"""8x8 upgrade of the final N=8788 phase diagram (STRATEGY.md 9.52/9.54):
same physical model (re-derived radial exchange shape J2=0.4050/J3=3.1677,
LITERAL literature J1_FeGd=-0.006803, no inflation) as
gdfeco_phasediagram_radial_final.py, but with an 8x8 (peak Te x cooling
duration) grid instead of 4x4, for a much finer-resolution switching
phase diagram. Requested explicitly by the user, accepting a long runtime.

Grid: peak T_e in {800,1100,1400,1700,2000,2300,2600,2900} K (8 values,
step 300K, extending slightly past the 9.52 grid's 2500K max) x cooling
duration multiplier in {0.5,0.75,1.0,1.25,1.5,1.75,2.0,2.25} (8 values,
step 0.25, extending slightly past 9.52's 2.0 max since d=2.0 was still
giving nonzero probability there). n=20 replicas/cell (reduced from 9.52's
n=30 to keep total runtime bounded: 64 cells x 20 = 1280 runs, still a
comparable per-cell sample size to STRATEGY.md 9.47's n=20 fine scan).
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

PEAK_TE_VALUES = [800.0, 1100.0, 1400.0, 1700.0, 2000.0, 2300.0, 2600.0, 2900.0]
DURATION_MULTIPLIERS = [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25]
N_REP = 20


def make_schedule(peak_te, duration_mult):
    base = int(1000 * duration_mult)
    hold = int(2000 * duration_mult)
    mid = peak_te / 2.0
    return [(peak_te, base), (mid, base), (300.0, hold)]


def main():
    data_path = RUN_DIR / "gdfeco.data"
    n_atoms, n_gd = gfc.build_data_file(data_path)
    print(f"Box: {n_atoms} atoms ({n_gd} Gd, {n_atoms - n_gd} Fe)")
    print(f"J1_FeGd={gfc.J1_FEGD} (literal literature), J2={gfc.J2_COMMON}, "
          f"J3={gfc.J3_COMMON} (re-derived shape, STRATEGY.md 9.49)")
    print(f"Grid: {len(PEAK_TE_VALUES)}x{len(DURATION_MULTIPLIERS)} x n={N_REP} "
          f"= {len(PEAK_TE_VALUES)*len(DURATION_MULTIPLIERS)*N_REP} runs\n")

    prob_grid = np.zeros((len(PEAK_TE_VALUES), len(DURATION_MULTIPLIERS)))
    csv_path = HERE / "gdfeco_prob_phasediagram_8x8.csv"
    csv_f = open(csv_path, "w")
    csv_f.write("peak_Te,duration_mult,replica,seed_base,final_Fe,final_Gd,switched\n")

    for i, peak_te in enumerate(PEAK_TE_VALUES):
        for j, dmult in enumerate(DURATION_MULTIPLIERS):
            schedule = make_schedule(peak_te, dmult)
            key = f"grid8_Te{int(peak_te)}_d{dmult}".replace(".", "p")
            n_switched = 0
            for rep in range(N_REP):
                seed_base = 1000000 + rep * 401
                rows = gfc.run_case(data_path, schedule, f"{key}_r{rep}", seed_base=seed_base)
                switched, mfeF, mgdF = gfc.classify_switching(rows)
                n_switched += int(switched)
                csv_f.write(f"{peak_te},{dmult},{rep},{seed_base},"
                            f"{mfeF:.6f},{mgdF:.6f},{int(switched)}\n")
            prob = n_switched / N_REP
            prob_grid[i, j] = prob
            print(f"  Te={peak_te:6.0f}K  duration_mult={dmult:.2f}  "
                  f"P(switch)={prob:.2f} ({n_switched}/{N_REP})")
        csv_f.flush()
    csv_f.close()
    print(f"Saved {csv_path}")

    fig, ax = plt.subplots(figsize=(8.5, 7.5))
    im = ax.imshow(prob_grid, origin="lower", cmap="viridis", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(DURATION_MULTIPLIERS)))
    ax.set_xticklabels([f"{v:.2f}" for v in DURATION_MULTIPLIERS], fontsize=8)
    ax.set_yticks(range(len(PEAK_TE_VALUES)))
    ax.set_yticklabels([f"{t:.0f}" for t in PEAK_TE_VALUES], fontsize=8)
    ax.set_xlabel("cooling duration multiplier")
    ax.set_ylabel("peak electron temperature [K]")
    for i in range(len(PEAK_TE_VALUES)):
        for j in range(len(DURATION_MULTIPLIERS)):
            ax.text(j, i, f"{prob_grid[i,j]:.2f}", ha="center", va="center",
                     color="white" if prob_grid[i, j] < 0.5 else "black", fontsize=7)
    fig.colorbar(im, ax=ax, label="switching probability")
    ax.set_title("GdFeCo switching phase diagram (8x8, upgraded), N=8788\n"
                 "re-derived radial shape, LITERAL literature J1_FeGd=-0.006803 eV, "
                 f"n={N_REP}/cell -- STRATEGY.md 9.54")
    fig.tight_layout()
    png_path = HERE / "gdfeco_prob_phasediagram_radialfinal_plot.png"
    fig.savefig(png_path, dpi=150)
    print(f"Saved {png_path}")

    print("\nAll done.")


if __name__ == "__main__":
    main()
