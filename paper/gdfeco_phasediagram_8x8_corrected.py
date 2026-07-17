"""8x8 phase diagram RE-SCANNED with the moment-dependent (1/mu_i)
correction fix enabled (STRATEGY.md 9.65/9.66/9.67, PAPER_STRATEGY.md
follow-up item 1). Same grid, same N=8788, same literal literature
J1_FeGd and re-derived radial shape as gdfeco_phasediagram_8x8.py
(STRATEGY.md 9.54) -- the ONLY difference is `gfc.MOMENT_CORRECTION=True`,
which appends `fix moment/scale/spin` after the langevin fixes so
FixNVESpin's patched ComputeInteractionsSpin() applies the missing 1/mu_i
scaling to every atom's exchange+precession+Langevin torque.

Given the dramatic single-cell result in STRATEGY.md 9.66 (switching
probability 0.05->0.80 at T_e=1400K/d=2.0), this full-grid rescan is
expected to look very different from the uncorrected 8x8 (STRATEGY.md
9.54) -- likely much higher probabilities across a wider region, possibly
requiring the classify_switching() threshold/interpretation to be
revisited once results are in.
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

gfc.MOMENT_CORRECTION = True   # STRATEGY.md 9.65/9.66 -- the key change vs 9.54's scan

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
    print(f"MOMENT_CORRECTION=True, mu_ref={gfc.MOMENT_CORRECTION_MU_REF} "
          f"(STRATEGY.md 9.65/9.66)")
    print(f"J1_FeGd={gfc.J1_FEGD} (literal literature), J2={gfc.J2_COMMON}, "
          f"J3={gfc.J3_COMMON} (re-derived shape, STRATEGY.md 9.49)")
    print(f"Grid: {len(PEAK_TE_VALUES)}x{len(DURATION_MULTIPLIERS)} x n={N_REP} "
          f"= {len(PEAK_TE_VALUES)*len(DURATION_MULTIPLIERS)*N_REP} runs\n")

    prob_grid = np.zeros((len(PEAK_TE_VALUES), len(DURATION_MULTIPLIERS)))
    csv_path = HERE / "gdfeco_prob_phasediagram_8x8_corrected.csv"
    csv_f = open(csv_path, "w")
    csv_f.write("peak_Te,duration_mult,replica,seed_base,final_Fe,final_Gd,switched\n")

    for i, peak_te in enumerate(PEAK_TE_VALUES):
        for j, dmult in enumerate(DURATION_MULTIPLIERS):
            schedule = make_schedule(peak_te, dmult)
            key = f"grid8corr_Te{int(peak_te)}_d{dmult}".replace(".", "p")
            n_switched = 0
            for rep in range(N_REP):
                seed_base = 1500000 + rep * 401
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
    ax.set_title("GdFeCo switching phase diagram (8x8, MOMENT-CORRECTED), N=8788\n"
                 "re-derived radial shape + 1/mu_i correction fix, literal literature "
                 f"J1_FeGd, n={N_REP}/cell -- STRATEGY.md 9.67")
    fig.tight_layout()
    png_path = HERE / "gdfeco_prob_phasediagram_8x8_corrected_plot.png"
    fig.savefig(png_path, dpi=150)
    print(f"Saved {png_path}")

    print("\nAll done.")


if __name__ == "__main__":
    main()
