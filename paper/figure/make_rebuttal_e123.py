"""Summary figure of the three new tests (E1, E2, E3) for the JMMM response letter.

Inputs (CSV only):
  ../revision/e1/ens_results/e1_raw_means.csv     ensemble-mean <|m|>(t), 8 seeds per arm
  ../revision/e2/results/e2_merged.csv            E2, cutoff 3.4 A, production criterion at t_end
  ../revision/longtail/results/lt_merged.csv      campaign B, cutoff 3.0 A, sign criterion at 20 ps
  ../revision/longtail/results/scan_ledger_w*.csv campaign B2 (boundary cells, cutoff 3.0 A, 20 ps)
  ../revision/e3/results/e3c_cells.csv            E3 repeated with cutoff 3.0 A, sign criterion
Output: rebuttal_e123_summary.png (this folder)
"""
import csv
import math
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
REV = HERE.parent / "revision"
Z = 1.959964

plt.rcParams.update({"font.size": 8, "axes.labelsize": 9, "axes.titlesize": 9,
                     "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 7})


def paired_dp(pairs):
    """pairs: (frozen, live) 0/1 -> dP = P_live - P_frozen with Wald 95% CI (as lt_analyze.py)."""
    n = len(pairs)
    b = sum(1 for f, l in pairs if f and not l)
    c = sum(1 for f, l in pairs if l and not f)
    dp = (c - b) / n
    h = Z * math.sqrt(max(((b + c) / n - dp * dp) / n, 0.0))
    return dp, dp - h, dp + h, n


def e2_pairs(rows, key_sw, eta, arm_live="live"):
    fz = {(r["peak_Te"], r["dmult"], r["rep"]): int(r[key_sw]) for r in rows if r["arm"] == "frozen"}
    lv = {(r["peak_Te"], r["dmult"], r["rep"]): int(r[key_sw]) for r in rows
          if r["arm"].startswith(arm_live) and r["eta"] not in ("", None) and float(r["eta"]) == eta}
    return [(fz[k], lv[k]) for k in lv if k in fz]


def panel_e1(ax):
    rows = list(csv.DictReader(open(REV / "e1" / "ens_results" / "e1_raw_means.csv")))
    t = np.array([float(r["t_ps"]) for r in rows])
    m = t <= 6.0
    style = [("front_slope_raw", "moving lattice, $J(r)$", "tab:blue", "-"),
             ("front_flat_raw", "moving lattice, flat $J$", "tab:cyan", "--"),
             ("front_frozen_raw", "frozen lattice, local $T_e(x,t)$", "black", ":"),
             ("front_uniform_raw", "frozen lattice, depth-averaged $T_e$", "tab:red", "-")]
    for col, lab, c, ls in style:
        y = np.array([float(r[col]) for r in rows])
        ax.plot(t[m], y[m], color=c, ls=ls, lw=1.3, label=lab)
    ax.set_xlabel("time (ps)")
    ax.set_ylabel(r"$\langle|m|\rangle$, front 0.9–6.6 nm")
    ax.set_title("(a) E1: laser-heated Fe film (28.7 nm)", loc="left")
    ax.set_ylim(0.15, 0.9)
    ax.legend(loc="lower right", frameon=False, handlelength=2.2)
    fz = np.array([float(r["front_frozen_raw"]) for r in rows])
    un = np.array([float(r["front_uniform_raw"]) for r in rows])
    tz, tu = t[np.argmin(fz)], t[np.argmin(un)]
    tx = 0.5 * (tz + tu) + 0.05
    ax.annotate("", xy=(tx, fz.min()), xytext=(tx, un.min()),
                arrowprops=dict(arrowstyle="<|-|>", lw=1.0, color="0.15", shrinkA=0, shrinkB=0,
                                mutation_scale=7), zorder=5)
    print(f"E1 front minima: local {fz.min():.3f} at {tz:.2f} ps, uniform {un.min():.3f} at {tu:.2f} ps")
    ax.text(1.25, 0.45,
            rf"$\Delta\langle|m|\rangle_\mathrm{{min}}\approx{un.min() - fz.min():.2f}$" "\n"
            "effect of local vs\ndepth-averaged $T_e$\n($p=0.0002$, 8 seeds/arm)", fontsize=7, va="center")
    ax.text(2.3, 0.62, "lattice motion and $J(r)$:\nnot detected", fontsize=7, color="tab:blue")


def panel_e2(ax):
    e2 = list(csv.DictReader(open(REV / "e2" / "results" / "e2_merged.csv")))
    e2 = [r for r in e2 if r["bulk"] in ("", "100") and r["gp"] in ("", "20")]  # main grid only
    lt = [r for r in csv.DictReader(open(REV / "longtail" / "results" / "lt_merged.csv")) if r["campaign"] == "B"]
    b2 = [r for f in sorted((REV / "longtail" / "results").glob("scan_ledger_w*.csv"))
          for r in csv.DictReader(open(f)) if r["campaign"] == "B2"]
    etas = [0, 3, 6]
    x = np.arange(len(etas))
    sets = [(e2, "switched", r"3.4 Å, $t_\mathrm{end}$, 300 pairs", "0.55", "s", -0.2),
            (lt, "sw_sign_last2", "3.0 Å, 20 ps, 300 pairs (mostly saturated)", "tab:green", "o", 0.0),
            (b2, "sw_sign_last2", "3.0 Å, 20 ps, 100 pairs at boundary cells", "tab:blue", "D", 0.2)]
    for rows, key, lab, c, mk, off in sets:
        vals = [paired_dp(e2_pairs(rows, key, e)) for e in etas]
        for e, v in zip(etas, vals):
            print(f"E2 {lab[:20]:20s} eta={e}: dP={v[0]:+.3f} [{v[1]:+.3f},{v[2]:+.3f}] n={v[3]}")
        ax.errorbar(x + off, [v[0] for v in vals], yerr=[[v[0] - v[1] for v in vals], [v[2] - v[0] for v in vals]],
                    fmt=mk, color=c, ms=4.5, capsize=2.5, lw=1.2, label=lab)
    ax.axhline(0, color="0.3", lw=0.7)
    ax.set_xticks(x, [rf"$\eta={e}$" for e in etas])
    ax.set_xlim(-0.6, 2.6)
    ax.set_ylim(-0.33, 0.22)
    ax.set_ylabel(r"$\Delta P = P_\mathrm{moving} - P_\mathrm{frozen}$")
    ax.set_title("(b) E2: GdFeCo, moving model lattice", loc="left")
    ax.legend(loc="lower center", frameon=False)
    ax.axhspan(-0.10, 0.10, color="0.92", zorder=0)
    ax.text(0.02, 0.97, "grey band: ±0.10 (pre-stated adequacy margin)", transform=ax.transAxes, va="top",
            fontsize=7, color="0.3")


def panel_e3(ax):
    rows = list(csv.DictReader(open(REV / "e3" / "results" / "e3c_cells.csv")))
    lab = {"JA22": r"JA22 ($\gamma_e=600$)", "VAMP": r"VAMPIRE ($\gamma_e=222$)"}
    for ts, c, mk, off in [("JA22", "tab:purple", "o", -0.04), ("VAMP", "tab:orange", "s", 0.04)]:
        r = sorted([q for q in rows if q["tset"] == ts], key=lambda q: float(q["e_abs"]))
        e = np.array([float(q["e_abs"]) for q in r]) / 1e8
        p = np.array([float(q["P_sign"]) for q in r])
        lo = np.array([float(q["P_sign_lo"]) for q in r])
        hi = np.array([float(q["P_sign_hi"]) for q in r])
        ax.errorbar(e + off, p, yerr=[p - lo, hi - p], fmt=mk + "-", color=c, ms=4, capsize=2, lw=1.1, label=lab[ts])
    ax.axvline(5, color="0.5", ls="--", lw=0.8)
    ax.text(5.08, 0.06, "estimate for\nexperiment", fontsize=7, color="0.35")
    ax.set_xlabel(r"absorbed energy ($10^8$ J m$^{-3}$)")
    ax.set_ylabel("switching probability (sign, 20 ps)")
    ax.text(0.98, 0.97, "exchange cutoff 3.0 Å", transform=ax.transAxes, va="top", ha="right", fontsize=7, color="0.3")
    ax.set_ylim(-0.05, 1.08)
    ax.set_title("(c) E3: GdFeCo, self-consistent 2TM pulse", loc="left")
    ax.legend(loc="lower center", bbox_to_anchor=(0.62, 0.2), frameon=False, title="8 runs per point",
              title_fontsize=7)


# ------------------------------------------------------------ concept row
def load_te(path):
    lines = [l for l in open(path) if not l.startswith("#")]
    ng, xlo, xhi = lines[0].split()
    ng, xlo, xhi = int(ng), float(xlo), float(xhi)
    tab = np.array([[float(v) for v in l.split()] for l in lines[1:]])
    xc = xlo + (np.arange(ng) + 0.5) * (xhi - xlo) / ng
    return tab[:, 0], xc, tab[:, 1:]


def concept_e1(ax):
    d = REV / "e1" / "ens_results"
    t, xc, Tl = load_te(d / "te_table_slope_s21.txt")
    _, _, Tu = load_te(d / "te_table_uniform_s21.txt")
    i = int(np.argmin(abs(t - 0.10)))
    film = Tl[0] > 0
    x0 = xc[film][0] - 0.5 * (xc[1] - xc[0])
    depth = (xc - x0) / 10.0                      # nm from the front surface
    m = film & (depth <= 28.7)
    ax.axvspan(0, 28.7, color="0.92", zorder=0)
    ax.axvspan(0.9, 6.6, color="tab:orange", alpha=0.15, zorder=0)
    ax.text(3.75, 2450, "front\nregion", ha="center", fontsize=7, color="tab:orange")
    ax.plot(depth[m], Tl[i][m], color="black", lw=1.4)
    ax.plot(depth[m], Tu[i][m], color="tab:red", lw=1.4)
    ax.annotate("", xy=(0.2, 1200), xytext=(-5.5, 1200), arrowprops=dict(arrowstyle="-|>", color="tab:purple", lw=1.5))
    ax.text(-5.3, 1270, "laser\n0.1 ps", fontsize=7, color="tab:purple")
    ax.set_xlim(-6, 31)
    ax.set_ylim(250, 2800)
    ax.set_xlabel("depth from front surface (nm)")
    ax.set_ylabel(r"$T_e$ at $t=0.1$ ps (K)")
    ax.set_title("(a) E1 model: bcc-Fe film, 7200 atoms", loc="left")
    ax.text(1.0, 330, "black: local $T_e(x)$ (slope;\nfrozen replays it; flat\ncomputes its own likewise)",
            fontsize=6.5, color="black", va="bottom")
    ax.text(28.5, 790, "red: uniform\n(depth average of black)", fontsize=6.5, color="tab:red", ha="right",
            va="bottom")
    # four simulation arms: which ingredient is on (Y) or off (N); "-" = not applicable
    cells = [["slope", "Y", "Y", "black"], ["flat", "Y", "N", "black"],
             ["frozen", "N", "-", "black"], ["uniform", "N", "-", "red"]]
    mark = {"Y": "\u2713", "N": "\u2717", "-": "\u2013", "black": "black", "red": "red"}
    tb = ax.table(cellText=[[c[0]] + [mark[v] for v in c[1:]] for c in cells],
                  colLabels=["arm", "lattice\nmoves", "$J$ varies\nwith $r$", "$T_e$\ncurve"],
                  cellLoc="center", bbox=[0.40, 0.60, 0.59, 0.38])
    tb.auto_set_font_size(False)
    tb.set_fontsize(6.3)
    for (rr, cc), cell in tb.get_celld().items():
        cell.set_linewidth(0.4)
        cell.set_edgecolor("0.6")
        if rr == 0:
            cell.set_facecolor("0.93")
        txt = cell.get_text().get_text()
        if txt == "\u2717":
            cell.get_text().set_color("tab:red")
        elif txt == "\u2713":
            cell.get_text().set_color("tab:green")
        elif txt == "red":
            cell.get_text().set_color("tab:red")
    ax.text(0.985, 0.575, "pairs differing in one item:\nslope vs flat: $J(r)$\nslope vs frozen: lattice motion\n"
            "frozen vs uniform: local $T_e$", transform=ax.transAxes, ha="right", va="top", fontsize=6.0,
            color="0.25")


def concept_e2(ax):
    import sys
    sys.path.insert(0, str(REV / "e2"))
    from jshape import shape, g, R1
    r = np.linspace(2.2, 4.0, 300)
    for eta, c in [(0, "tab:blue"), (3, "tab:green"), (6, "tab:red")]:
        J3, _ = shape(eta)
        ax.plot(r, g(r, J3) / g(R1, J3), color=c, lw=1.4, label=rf"$\eta={eta}$")
    ax.axhline(0, color="0.4", lw=0.6)
    ax.plot([R1], [1.0], "o", ms=6, mfc="black", mec="white", mew=0.8, zorder=6)
    ax.text(2.53, 0.93, "frozen\narm", fontsize=6.5, ha="right", va="top", fontweight="bold")
    for rs, lab in [(R1, "1st shell\n2.55 Å"), (3.6, "2nd shell\n3.6 Å")]:
        ax.axvline(rs, color="0.6", lw=0.8, ls=":")
        ax.text(rs + 0.02, 1.72, lab, fontsize=6.5, color="0.35", va="top")
    ax.axvline(3.4, color="0.45", lw=1.0, ls="--")
    ax.axvline(3.0, color="tab:green", lw=1.0)
    ax.text(3.42, 1.38, "cutoff 3.4 Å\n(first version)", fontsize=6.5, color="0.35", va="top")
    ax.text(2.98, 1.38, "cutoff 3.0 Å\n(corrected)", fontsize=6.5, color="tab:green", ha="right", va="top")
    ax.set_xlim(2.2, 4.0)
    ax.set_ylim(-1.45, 1.78)
    ax.set_xlabel("pair distance $r$ (Å)")
    ax.set_ylabel(r"$J(r)/J(r_1)$")
    ax.set_title("(b) E2 model: GdFeCo, frozen vs moving lattice", loc="left")
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.47), ncol=3, frameon=False, fontsize=6.5,
              columnspacing=0.8, handlelength=1.2, handletextpad=0.4,
              title=r"$\eta=-d\ln J/d\ln r$ at $r_1$", title_fontsize=6.5, alignment="left")
    ax.text(0.02, 0.03, r"$\eta$ = how steeply $J$ changes with $r$ ($J(r_1)$ fixed)," "\n"
            "not the amount of motion.\n"
            r"frozen arm ($\bullet$) = production: atoms fixed, all pairs" "\n"
            r"stay at $r_1$, so only $J(r_1)$ is used (same for every $\eta$)." "\n"
            "moving arms: Morse lattice ($a$ = 3.6 Å, $E_c$ = 4.2 eV,\n"
            "$B$ = 100 GPa), real masses. Same alloy and seeds (paired).", transform=ax.transAxes, fontsize=6.2, color="0.25",
            va="bottom", zorder=2.4, bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.0))


def concept_e3(ax):
    from matplotlib.patches import FancyBboxPatch
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("(c) E3 model: GdFeCo, self-consistent 2TM", loc="left")

    def box(x, y, w, h, txt, fc):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15", fc=fc, ec="0.3", lw=0.8))
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=7)

    def arrow(x1, y1, x2, y2, txt="", dx=0.0, dy=0.0):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", lw=1.2, color="0.2"))
        if txt:
            ax.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, txt, fontsize=6.5, ha="center", va="center")

    box(0.2, 7.3, 2.6, 1.9, "laser source\n50–55 fs\n$E_\\mathrm{abs}$ = 3–8\n$\\times10^8$ J m$^{-3}$", "#e8dff5")
    box(3.7, 7.3, 2.6, 1.9, "electrons\n$T_e(t)$, $C_e=\\gamma_e T_e$\nfix ttm/mod", "#fde2c8")
    box(7.2, 7.3, 2.6, 1.9, "spins Fe, Gd\nfix langevin/\nspin/ttm\n$\\alpha_t$ = 0.01", "#d9f0dc")
    box(3.7, 3.7, 2.6, 1.9, "lattice $T_l$\nmoving Morse\nlattice", "#dde8f5")
    arrow(2.95, 8.25, 3.6, 8.25)
    arrow(6.45, 8.25, 7.1, 8.25)
    arrow(5.0, 7.2, 5.0, 5.7, "$G_{ep}$", dx=0.45)
    ax.text(5.0, 3.1, "no heat sink (closed cell)", ha="center", fontsize=6.5, color="tab:red")
    tab = ("parameter sets (literature, not measured):\n"
           "JA22: $\\gamma_e$ = 600 J m$^{-3}$K$^{-2}$, $G_{ep}$ = 7.0$\\times10^{17}$ W m$^{-3}$K$^{-1}$\n"
           "VAMPIRE: $\\gamma_e$ = 222, $G_{ep}$ = 6.6$\\times10^{17}$\n"
           "replaces the prescribed step profile of the production runs")
    ax.text(0.2, 0.4, tab, fontsize=6.3, color="0.25", va="bottom")


def main():
    fig, axs = plt.subplots(2, 3, figsize=(11.0, 6.8), gridspec_kw={"height_ratios": [1, 1]})
    concept_e1(axs[0, 0])
    concept_e2(axs[0, 1])
    concept_e3(axs[0, 2])
    panel_e1(axs[1, 0])
    panel_e2(axs[1, 1])
    panel_e3(axs[1, 2])
    for ax, lab in zip(axs[1], "def"):
        ax.set_title(ax.get_title(loc="left").replace("(a)", "(d)").replace("(b)", "(e)").replace("(c)", "(f)"), loc="left")
    fig.text(0.005, 0.985, "Model", fontsize=10, weight="bold", va="top")
    fig.text(0.005, 0.49, "Result", fontsize=10, weight="bold", va="top")
    fig.tight_layout(w_pad=1.5, h_pad=2.0, rect=(0.02, 0, 1, 1))
    fig.savefig(HERE / "rebuttal_e123_summary.png", dpi=350)
    print("saved rebuttal_e123_summary.png")


if __name__ == "__main__":
    main()
