"""GdFeCo switching probability scan (STRATEGY.md section 9.34).

Two sequential parts, per user request:
  1. Statistical replication of the 6 cooling schedules from
     gdfeco_switching.py (STRATEGY.md 9.32), n=N_REP_1D independent random
     seeds each, to get a switching PROBABILITY per schedule instead of a
     single noisy yes/no outcome (the same lesson learned the hard way in
     the NaCl Hall-effect work, STRATEGY.md 9.15.1-9.15.2: n=3 gave a false
     positive that vanished at n=30).
  2. A 2D phase-diagram scan over (peak T_e, cooling duration), n=N_REP_2D
     replicas per cell, to map out the actual switching boundary instead of
     probing six hand-picked 1D schedules.

Reuses gdfeco_switching.py's box/pair/fix construction unchanged (literature
parameters from Ostler et al. 2011, STRATEGY.md 9.32) via import -- no
duplicated physics, only the driving loop and analysis are new.
"""

import re
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import gdfeco_switching as gfc

HERE = Path(__file__).resolve().parent
RUN_DIR = gfc.RUN_DIR
DT = gfc.DT
FLIP_THRESHOLD = gfc.FLIP_THRESHOLD

N_REP_1D = 30
N_REP_2D = 30


def run_replica(data_path, schedule, label, seed_base):
    return gfc.run_case(data_path, schedule, label, seed_base=seed_base)


# =========================================================================
# Part 1: statistical replication of the 6 hand-picked schedules
# =========================================================================

def part1_schedule_probabilities(data_path):
    print("\n" + "=" * 70)
    print(f"PART 1: schedule switching probability (n={N_REP_1D} per schedule)")
    print("=" * 70)

    results = {}
    csv_path = HERE / "gdfeco_prob_schedules_N8000.csv"
    csv_f = open(csv_path, "w")
    csv_f.write("schedule,replica,seed_base,final_Fe,final_Gd,switched\n")

    for label, schedule in gfc.SCHEDULES.items():
        key = re.sub(r"[^a-zA-Z0-9]+", "_", label)[:30]
        n_switched = 0
        outcomes = []
        for rep in range(N_REP_1D):
            seed_base = 100000 + rep * 137
            rows = run_replica(data_path, schedule, f"{key}_r{rep}", seed_base)
            switched, mfeF, mgdF = gfc.classify_switching(rows)
            outcomes.append((mfeF, mgdF, switched))
            n_switched += int(switched)
            csv_f.write(f"{key},{rep},{seed_base},{mfeF:.6f},{mgdF:.6f},{int(switched)}\n")
        prob = n_switched / N_REP_1D
        results[label] = (prob, outcomes)
        print(f"  {label:45s} switching probability = {prob:.2f} "
              f"({n_switched}/{N_REP_1D})")
    csv_f.close()
    print(f"Saved {csv_path}")
    return results


def plot_part1(results):
    labels = list(results.keys())
    probs = [results[l][0] for l in labels]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(range(len(labels)), probs, color="tab:blue")
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlabel(f"switching probability (n={N_REP_1D} replicas)")
    ax.set_xlim(0, 1)
    ax.axvline(0.5, color="gray", lw=0.8, ls="--")
    ax.set_title("GdFeCo switching probability per cooling schedule\n"
                 "(literature parameters, Ostler et al. 2011 -- STRATEGY.md 9.34)")
    fig.tight_layout()
    png_path = HERE / "gdfeco_prob_schedules_plot_N8000.png"
    fig.savefig(png_path, dpi=150)
    print(f"Saved {png_path}")


# =========================================================================
# Part 2: 2D phase diagram, peak Te x cooling duration
# =========================================================================

PEAK_TE_VALUES = [800.0, 1500.0, 2000.0, 2500.0]
DURATION_MULTIPLIERS = [0.5, 1.0, 1.5, 2.0]   # scales the baseline stage lengths


def make_schedule(peak_te, duration_mult):
    """3-stage cooling: peak -> peak/2 -> 300K, stage lengths scaled by
    duration_mult from a 1000-step baseline (+2000 for the final hold)."""
    base = int(1000 * duration_mult)
    hold = int(2000 * duration_mult)
    mid = peak_te / 2.0
    return [(peak_te, base), (mid, base), (300.0, hold)]


def part2_phase_diagram(data_path):
    print("\n" + "=" * 70)
    print(f"PART 2: 2D phase diagram, peak Te x cooling duration "
          f"(n={N_REP_2D} per cell)")
    print("=" * 70)

    prob_grid = np.zeros((len(PEAK_TE_VALUES), len(DURATION_MULTIPLIERS)))
    csv_path = HERE / "gdfeco_prob_phasediagram_N8000.csv"
    csv_f = open(csv_path, "w")
    csv_f.write("peak_Te,duration_mult,replica,seed_base,final_Fe,final_Gd,switched\n")

    for i, peak_te in enumerate(PEAK_TE_VALUES):
        for j, dmult in enumerate(DURATION_MULTIPLIERS):
            schedule = make_schedule(peak_te, dmult)
            key = f"Te{int(peak_te)}_d{dmult}".replace(".", "p")
            n_switched = 0
            for rep in range(N_REP_2D):
                seed_base = 200000 + rep * 191
                rows = run_replica(data_path, schedule, f"{key}_r{rep}", seed_base)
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
    return prob_grid


def plot_part2(prob_grid):
    fig, ax = plt.subplots(figsize=(7, 6))
    im = ax.imshow(prob_grid, origin="lower", cmap="viridis", vmin=0, vmax=1,
                    aspect="auto")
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
    ax.set_title("GdFeCo switching phase diagram\n"
                 f"(n={N_REP_2D} replicas/cell, literature parameters -- STRATEGY.md 9.34)")
    fig.tight_layout()
    png_path = HERE / "gdfeco_prob_phasediagram_plot_N8000.png"
    fig.savefig(png_path, dpi=150)
    print(f"Saved {png_path}")


def main():
    data_path = RUN_DIR / "gdfeco.data"
    n_atoms, n_gd = gfc.build_data_file(data_path)
    print(f"Box: {n_atoms} atoms ({n_gd} Gd, {n_atoms - n_gd} Fe)")

    results1 = part1_schedule_probabilities(data_path)
    plot_part1(results1)

    grid2 = part2_phase_diagram(data_path)
    plot_part2(grid2)

    print("\nAll done.")


if __name__ == "__main__":
    main()
