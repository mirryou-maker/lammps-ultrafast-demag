"""Fig. 6 (main) and Fig. S5 (SI) of the JMMM revision: switching phase diagram
judged at the production run end versus at 20 ps (post-hoc long-tail re-runs).

Inputs (CSV only):
  ../phase2_ledger{,_h98,_w0..w3}.csv            production runs, stage full_a001, set R,
                                                  alpha 0.01, N_side 13 (criterion at t_end = 0.8 d ps)
  ../revision/longtail/results/lt_cells.csv       campaign A cells (20 ps re-runs, same seeds)
  ../revision/longtail/results/lt_dc.csv          d_c(T_e0) with bootstrap intervals
Outputs: fig6_phase_tend_vs_20ps.png, figS5_dc_tend_vs_20ps.png (this folder)
"""
import csv
import math
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent
LT = PAPER / "revision" / "longtail" / "results"
TES = [800, 1100, 1400, 1700, 2000, 2300, 2600, 2900]
DS = [1, 2, 3, 4, 5, 6, 7, 8]

plt.rcParams.update({"font.size": 8, "axes.labelsize": 9, "axes.titlesize": 9,
                     "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8})


def production_grid():
    seen = {}
    for f in ["phase2_ledger.csv", "phase2_ledger_h98.csv"] + [f"phase2_ledger_w{k}.csv" for k in range(4)]:
        fp = PAPER / f
        if not fp.exists():
            continue
        for r in csv.DictReader(open(fp, newline="")):
            if (r["stage"], r["set"], r["alpha"], r["nside"]) == ("full_a001", "R", "0.01", "13"):
                seen[(int(float(r["peak_Te"])), int(float(r["dmult"])), int(r["rep"]))] = int(r["switched"])
    P = np.full((len(TES), len(DS)), np.nan)
    N = np.zeros_like(P)
    for i, te in enumerate(TES):
        for j, d in enumerate(DS):
            v = [s for (t, dd, _), s in seen.items() if t == te and dd == d]
            if v:
                P[i, j], N[i, j] = sum(v) / len(v), len(v)
    return P, N


def longtail_grid(criterion):
    P = np.full((len(TES), len(DS)), np.nan)
    N = np.zeros_like(P)
    for r in csv.DictReader(open(LT / "lt_cells.csv", newline="")):
        if r["campaign"] == "A" and r["criterion"] == criterion:
            i, j = TES.index(int(r["peak_Te"])), DS.index(int(float(r["d"])))
            P[i, j], N[i, j] = float(r["P"]), int(r["n"])
    return P, N


def draw(ax, P, title):
    im = ax.imshow(np.nan_to_num(P, nan=0.0), origin="lower", cmap="viridis", vmin=0, vmax=1,
                   aspect="auto")
    for i in range(len(TES)):
        for j in range(len(DS)):
            if np.isnan(P[i, j]):
                ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor="0.85",
                                           edgecolor="none"))
                ax.text(j, i, "n/a", ha="center", va="center", fontsize=7, color="0.3")
            else:
                ax.text(j, i, f"{P[i, j]:.2f}", ha="center", va="center", fontsize=7,
                        color="white" if P[i, j] < 0.6 else "black")
    ax.set_xticks(range(len(DS)), [str(d) for d in DS])
    ax.set_yticks(range(len(TES)), [str(t) for t in TES])
    ax.set_xlabel("cooling-duration multiplier $d$")
    ax.set_title(title)
    return im


def fig6():
    Pp, Np = production_grid()
    Pl, Nl = longtail_grid("sign")
    print(f"production runs: {int(Np.sum())}; max P {np.nanmax(Pp):.2f}; 20-ps runs: {int(Nl.sum())}")
    fig, axs = plt.subplots(1, 2, figsize=(7.5, 3.6), sharey=True)
    draw(axs[0], Pp, r"(a) judged at $t_\mathrm{end}=0.8d$ ps (production)")
    im = draw(axs[1], Pl, "(b) judged at 20 ps (re-run, same seeds)")
    axs[0].set_ylabel(r"peak electron temperature $T_e^{0}$ (K)")
    cb = fig.colorbar(im, ax=axs, pad=0.02, fraction=0.04)
    cb.set_label("switching probability $P$")
    fig.savefig(HERE / "fig6_phase_tend_vs_20ps.png", dpi=350, bbox_inches="tight")
    np.savetxt(HERE / "fig6_phase_tend_vs_20ps_values.csv",
               np.hstack([np.array(TES)[:, None], Pp, Pl]), delimiter=",", fmt="%.3f",
               header="Te0," + ",".join(f"tend_d{d}" for d in DS) + "," + ",".join(f"20ps_d{d}" for d in DS),
               comments="")


def figS5():
    rows = [r for r in csv.DictReader(open(LT / "lt_dc.csv", newline="")) if r["campaign"] == "A"]
    fig, ax = plt.subplots(figsize=(3.5, 2.8))
    style = {"prod_tend": ("tab:red", "o", r"judged at $t_\mathrm{end}=0.8d$ ps"),
             "sign": ("tab:blue", "s", "judged at 20 ps (sign)")}
    for crit, (c, mk, lab) in style.items():
        xs, ys, lo, hi, xn = [], [], [], [], []
        for r in rows:
            if r["criterion"] != crit:
                continue
            te = int(r["peak_Te"])
            if r["dc_interp"] == ">8":
                xn.append(te)
                continue
            y = 2.0 if r["dc_interp"] == "<=2" else float(r["dc_interp"])
            bl = float(r["boot_lo"])
            bh = float(r["boot_hi"]) if r["boot_hi"] != "inf" else 8.6
            xs.append(te); ys.append(y); lo.append(y - bl); hi.append(bh - y)
        ax.errorbar(xs, ys, yerr=[lo, hi], color=c, marker=mk, ms=4, lw=1.2, capsize=2, label=lab)
        if xn:
            ax.scatter(xn, [8.6] * len(xn), marker="^", color=c, s=22)
    ax.axhline(2.0, color="0.6", lw=0.6, ls=":")
    ax.text(2900, 2.1, "smallest $d$ re-run", ha="right", va="bottom", fontsize=7, color="0.4")
    ax.text(2900, 8.05, r"$\blacktriangle$: $P<0.5$ for all $d\leq8$", ha="right", va="bottom",
            fontsize=7, color="0.3")
    ax.set_ylim(1.5, 10.2)
    ax.set_xlabel(r"peak electron temperature $T_e^{0}$ (K)")
    ax.set_ylabel(r"critical multiplier $d_c$ ($P=0.5$)")
    ax.legend(loc="upper left", frameon=False, borderaxespad=0.3)
    fig.tight_layout()
    fig.savefig(HERE / "figS5_dc_tend_vs_20ps.png", dpi=350)


if __name__ == "__main__":
    fig6()
    figS5()
