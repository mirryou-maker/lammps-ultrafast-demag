"""Generate final phase-2 (v2 code, literature-parameter) figures and
PARAMSET_COMPARISON.md from the merged ledger."""
import csv
import math
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
LEDGER = HERE / "phase2_ledger_merged.csv"
PEAK_TE = [800.0, 1100.0, 1400.0, 1700.0, 2000.0, 2300.0, 2600.0, 2900.0]
DMULT = [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25]

plt.rcParams.update({"font.size": 15, "axes.labelsize": 16, "axes.titlesize": 15})


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return p, (c - h) / d, (c + h) / d


def load():
    rows = list(csv.DictReader(open(LEDGER)))
    return rows


def phase_grid(rows, sname):
    P = np.zeros((len(PEAK_TE), len(DMULT)))
    CIW = np.zeros_like(P)
    for i, te in enumerate(PEAK_TE):
        for j, d in enumerate(DMULT):
            cell = [r for r in rows if r["stage"] == "full" and r["set"] == sname
                   and abs(float(r["peak_Te"]) - te) < 1e-6
                   and abs(float(r["dmult"]) - d) < 1e-6]
            k = sum(int(r["switched"]) for r in cell)
            n = len(cell)
            p, lo, hi = wilson(k, n)
            P[i, j] = p
            CIW[i, j] = (hi - lo) / 2
    return P, CIW


def plot_grid(P, CIW, title, fname):
    fig, ax = plt.subplots(figsize=(12.5, 9.5))
    im = ax.imshow(P, origin="lower", cmap="viridis", vmin=0, vmax=1, aspect="auto")
    for i in range(len(PEAK_TE)):
        for j in range(len(DMULT)):
            ax.text(j, i, f"{P[i, j]:.2f}\n±{CIW[i, j]:.2f}", ha="center",
                    va="center", fontsize=13,
                    color="white" if P[i, j] < 0.6 else "black")
    ax.set_xticks(range(len(DMULT)), [f"{d:g}" for d in DMULT])
    ax.set_yticks(range(len(PEAK_TE)), [f"{t:g}" for t in PEAK_TE])
    ax.set_xlabel("cooling duration multiplier $d$")
    ax.set_ylabel("peak electron temperature $T_e^{\\,0}$ (K)")
    ax.set_title(title, pad=14)
    cb = fig.colorbar(im, ax=ax, pad=0.02)
    cb.set_label("switching probability")
    fig.tight_layout()
    fig.savefig(HERE / fname, dpi=200)
    print("saved", fname)


def main():
    rows = load()
    results = {}
    for sname in ["O", "R"]:
        P, CIW = phase_grid(rows, sname)
        results[sname] = (P, CIW)
        label = "Set O (v1-draft params)" if sname == "O" else "Set R (Radu/Ostler literature)"
        plot_grid(P, CIW, f"v2 code, {label}", f"fig6_v2_{sname}_phasediagram.png")
        np.savetxt(HERE / f"phase2_full_{sname}_prob.csv", P, delimiter=",",
                  header=",".join(f"{d:g}" for d in DMULT), comments="")

    # summary stats for comparison doc
    def summary(sname):
        P, CIW = results[sname]
        imax = np.unravel_index(np.argmax(P), P.shape)
        return dict(max_p=P[imax], max_te=PEAK_TE[imax[0]], max_d=DMULT[imax[1]],
                    mean_p=P.mean())

    sO, sR = summary("O"), summary("R")
    print(f"Set O: max P={sO['max_p']:.2f} at Te={sO['max_te']:g}, d={sO['max_d']:g}, mean={sO['mean_p']:.3f}")
    print(f"Set R: max P={sR['max_p']:.2f} at Te={sR['max_te']:g}, d={sR['max_d']:g}, mean={sR['mean_p']:.3f}")

    # tau and attrib summaries
    for stage in ["tau", "attrib_v1"]:
        print(f"--- {stage} ---")
        for sname in ["O", "R"]:
            sub = [r for r in rows if r["stage"] == stage and r["set"] == sname]
            if stage == "tau":
                for alpha in sorted(set(r["alpha"] for r in sub)):
                    cell = [r for r in sub if r["alpha"] == alpha]
                    k = sum(int(r["switched"]) for r in cell)
                    n = len(cell)
                    p, lo, hi = wilson(k, n)
                    print(f"  {sname} alpha={alpha}: P={p:.2f} [{lo:.2f},{hi:.2f}] ({k}/{n})")
            else:
                k = sum(int(r["switched"]) for r in sub)
                n = len(sub)
                p, lo, hi = wilson(k, n)
                print(f"  {sname}: P={p:.2f} [{lo:.2f},{hi:.2f}] ({k}/{n})")

    return results


if __name__ == "__main__":
    main()
