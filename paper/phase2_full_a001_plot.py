"""8x8 (Te x d) switching-probability phase diagram at literature alpha=0.01
(stage 'full_a001'), plotted per set as data becomes available.
d-grid is [1..8] (re-scoped from the alpha=0.05 'full' stage's [0.5..2.25],
since extd showed d<3 is empty at alpha=0.01)."""
import csv
import math
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
PEAK_TE = [800.0, 1100.0, 1400.0, 1700.0, 2000.0, 2300.0, 2600.0, 2900.0]
DMULT = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]

plt.rcParams.update({"font.size": 15, "axes.labelsize": 16, "axes.titlesize": 15})


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0, 0.0
    p = k / n
    dd = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return p, (c - h) / dd, (c + h) / dd


def load_rows(ledger_files):
    rows, seen = [], set()
    for f in ledger_files:
        f = Path(f)
        if not f.exists():
            continue
        for r in csv.DictReader(open(f)):
            k = (r["stage"], r["set"], r["alpha"], r["peak_Te"], r["dmult"],
                 r["nside"], r["rep"])
            if k not in seen:
                seen.add(k)
                rows.append(r)
    return rows


def phase_grid(rows, sname):
    P = np.zeros((len(PEAK_TE), len(DMULT)))
    CIW = np.zeros_like(P)
    N = np.zeros_like(P)
    for i, te in enumerate(PEAK_TE):
        for j, d in enumerate(DMULT):
            cell = [r for r in rows if r["stage"] == "full_a001" and r["set"] == sname
                    and abs(float(r["alpha"]) - 0.01) < 1e-6
                    and abs(float(r["peak_Te"]) - te) < 1e-6
                    and abs(float(r["dmult"]) - d) < 1e-6]
            k = sum(int(r["switched"]) for r in cell)
            n = len(cell)
            p, lo, hi = wilson(k, n)
            P[i, j] = p
            CIW[i, j] = (hi - lo) / 2
            N[i, j] = n
    return P, CIW, N


def plot_grid(P, CIW, N, title, fname):
    fig, ax = plt.subplots(figsize=(12.5, 9.5))
    im = ax.imshow(P, origin="lower", cmap="viridis", vmin=0, vmax=1, aspect="auto")
    for i in range(len(PEAK_TE)):
        for j in range(len(DMULT)):
            if N[i, j] == 0:
                label = "n/a"
            else:
                label = f"{P[i, j]:.2f}\n±{CIW[i, j]:.2f}"
            ax.text(j, i, label, ha="center", va="center", fontsize=13,
                     color="white" if P[i, j] < 0.6 else "black")
    ax.set_xticks(range(len(DMULT)), [f"{d:g}" for d in DMULT])
    ax.set_yticks(range(len(PEAK_TE)), [f"{t:g}" for t in PEAK_TE])
    ax.set_xlabel("cooling duration multiplier $d$")
    ax.set_ylabel("peak electron temperature $T_e^{\\,0}$ (K)")
    cb = fig.colorbar(im, ax=ax, pad=0.02)
    cb.set_label("switching probability")
    fig.tight_layout()
    fig.savefig(HERE / fname, dpi=200)
    print("saved", fname)


def main():
    sets = sys.argv[1:] or ["R"]
    ledger_files = [HERE / "phase2_ledger.csv", HERE / "phase2_ledger_h98.csv",
                     HERE / "phase2_ledger_h94.csv"]
    rows = load_rows(ledger_files)
    for sname in sets:
        P, CIW, N = phase_grid(rows, sname)
        n_done = int(N.sum())
        label = "Set O (v1-draft params)" if sname == "O" else "Set R (Radu/Ostler literature)"
        title = f"$\\alpha_t$=0.01 (literature), {label}\n({n_done}/{8*8*20} runs done)"
        plot_grid(P, CIW, N, title, f"fig7_full_a001_{sname}_phasediagram.png")
        np.savetxt(HERE / f"phase2_full_a001_{sname}_prob.csv", P, delimiter=",",
                   header=",".join(f"{d:g}" for d in DMULT), comments="")
        imax = np.unravel_index(np.argmax(P), P.shape)
        print(f"Set {sname}: max P={P[imax]:.2f} at Te={PEAK_TE[imax[0]]:g}, "
              f"d={DMULT[imax[1]]:g}, mean={P.mean():.3f}, n_done={n_done}")


if __name__ == "__main__":
    main()
