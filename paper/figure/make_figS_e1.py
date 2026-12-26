"""Fig. S9 (JMMM revision, E1): live-lattice / local-T_e controls in a
laser-heated bcc-Fe slab.

Reads only the committed E1 outputs in paper/revision/e1/ens_results/:
  e1_ens_series{,_frozen,_uniform}.csv     ensemble means and Dbar(t)
  e1_raw_means.csv                         raw 8-seed means (e1_early_posthoc.py)
  e1_ens_decision{,_frozen,_uniform}.txt   null q95 (detectable-effect scale)
  te_table_{slope,uniform}_s21.txt         T_e(x,t) of one recording run
Writes figS9_e1_controls.png next to this script.
"""
import re
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ENS = HERE.parent / "revision" / "e1" / "ens_results"
A = 2.8665
NX = 100                                   # slab thickness, lattice constants

plt.rcParams.update({"font.size": 8, "axes.labelsize": 9, "axes.titlesize": 9,
                     "legend.fontsize": 7, "xtick.labelsize": 8, "ytick.labelsize": 8})

COL = {"slope": "#1f5fa8", "flat": "#e08a1e", "frozen": "#3a9a4a", "uniform": "#c0392b"}
LAB = {"slope": "slope (live lattice, $J(r)$)", "flat": "flat (live lattice, flat $J$)",
       "frozen": "frozen (rigid, local $T_e$)", "uniform": "uniform (rigid, depth-avg. $T_e$)"}
CMP = [("", "slope", "flat"), ("_frozen", "slope", "frozen"), ("_uniform", "frozen", "uniform")]


def series(tag):
    d = np.genfromtxt(ENS / f"e1_ens_series{tag}.csv", delimiter=",", names=True)
    return d


def q95(tag, region):
    txt = (ENS / f"e1_ens_decision{tag}.txt").read_text()
    m = re.search(rf"^{region}\s*:.*?null q95=([0-9.]+)", txt, re.M)
    return float(m.group(1))


def te_table(arm):
    lines = (ENS / f"te_table_{arm}_s21.txt").read_text().split("\n")
    ng, lo, hi = lines[1].split()
    ng, lo, hi = int(ng), float(lo), float(hi)
    d = np.loadtxt(lines[2:])
    xc = lo + (np.arange(ng) + 0.5) * (hi - lo) / ng
    return d[:, 0], xc, d[:, 1:]


def main():
    fig, ax = plt.subplots(2, 2, figsize=(7.5, 5.4), constrained_layout=True)

    # (a) T_e depth profiles, recording run slope_s21 vs its depth average
    t, xc, T = te_table("slope")
    tu, _, Tu = te_table("uniform")
    film = (xc > 0) & (xc < NX * A)
    cm = plt.cm.viridis
    for i, tt in enumerate((0.1, 0.3, 1.0, 3.0)):
        c = cm(i / 3.5)
        k = np.argmin(abs(t - tt))
        ax[0, 0].plot(xc[film] / 10, T[k, film], "-", color=c, lw=1.4, label=f"{t[k]:.1f} ps")
        ax[0, 0].plot(xc[film] / 10, Tu[k, film], "--", color=c, lw=1.0)
    ax[0, 0].axvspan(0.87, 6.60, color="0.85", zorder=0)
    ax[0, 0].text(3.7, 1380, "front", ha="center", fontsize=7)
    ax[0, 0].set_xlabel("depth $x$ (nm)")
    ax[0, 0].set_ylabel("$T_e$ (K)")
    ax[0, 0].set_title("(a) $T_e(x,t)$: local (solid) vs depth average (dashed)", loc="left")
    ax[0, 0].legend(frameon=False, loc="upper right")

    # (b,c) raw (unsmoothed) 8-seed ensemble mean <|m|>(t), all four arms
    R = np.genfromtxt(ENS / "e1_raw_means.csv", delimiter=",", names=True)
    S = {tag: series(tag) for tag, _, _ in CMP}
    for region, a, lt in (("slab", ax[0, 1], "b"), ("front", ax[1, 0], "c")):
        for arm in ("slope", "flat", "frozen", "uniform"):
            a.plot(R["t_ps"], R[f"{region}_{arm}_raw"], color=COL[arm], lw=1.0, label=LAB[arm])
        a.set_xlabel("$t$ (ps)")
        a.set_ylabel(r"$\langle|m|\rangle$ (8-seed mean)")
        a.set_xscale("symlog", linthresh=1.0, linscale=1.5)
        a.set_xlim(0, 15)
        a.set_xticks([0, 0.5, 1, 2, 5, 10, 15])
        a.set_xticklabels(["0", "0.5", "1", "2", "5", "10", "15"])
        a.set_title(f"({lt}) {region}", loc="left")
    ax[1, 0].legend(frameon=False, loc="lower right")

    # (d) Dbar(t) in the front region, with the permutation-null q95 (dotted)
    for tag, aa, bb in CMP:
        d = S[tag]
        c = COL[bb]
        ax[1, 1].plot(d["t_ps"], d["front_dbar"], color=c, lw=1.2, label=f"{aa} $-$ {bb}")
        q = q95(tag, "front")
        tmax = 5.0 if tag == "" else 15.0
        ax[1, 1].hlines([q, -q], 0, tmax, colors=c, linestyles=":", lw=1.0)
    ax[1, 1].axhline(0, color="0.5", lw=0.6)
    ax[1, 1].axvspan(0, 0.5, color="0.88", zorder=0)
    ax[1, 1].set_xlim(0, 15)
    ax[1, 1].set_xlabel("$t$ (ps)")
    ax[1, 1].set_ylabel(r"$\bar D(t)$, front")
    ax[1, 1].set_title(r"(d) arm differences; dotted: $\pm$ null $q_{95}$", loc="left")
    ax[1, 1].legend(frameon=False, loc="lower right")

    out = HERE / "figS9_e1_controls.png"
    fig.savefig(out, dpi=300)
    print(out)


if __name__ == "__main__":
    main()
