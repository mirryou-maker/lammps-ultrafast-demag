"""Figures for the 20-ps re-runs of the composition, sensitivity, size and field studies.

Inputs (CSV only):
  ../revision/longtail/results/scan_ledger_w*.csv   campaigns S, C, Z, F (lt_scans.py)
  ../revision/longtail/results/lt_merged.csv        campaign A, 1100 K, d = 3 and 6 (baselines)
  ../raw_iremb/s3_ledger_w*.csv, ../raw_h98/radu_ledger_w*.csv, ostler_ledger_w*.csv
                                                    original t_end runs at d = 6 (size, field)
Read-outs: sign criterion at 20 ps (primary, filled) and production criterion at t_end (open).
Outputs (this folder): fig_composition_20ps.png, figS2_sensitivity_20ps.png,
                       figS3_size_20ps.png, fig_field_20ps.png
"""
import csv
import glob
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt   # noqa: E402

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent
RES = PAPER / "revision" / "longtail" / "results"
MOM_FE, MOM_GD = 1.92, 7.63
plt.rcParams.update({"font.size": 8, "axes.labelsize": 9, "axes.titlesize": 9,
                     "legend.fontsize": 7, "xtick.labelsize": 8, "ytick.labelsize": 8})


def wilson(k, n, z=1.959964):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, p - (c - h)), max(0.0, (c + h) - p)


def load(pattern):
    return [r for f in sorted(glob.glob(str(pattern))) for r in csv.DictReader(open(f, newline=""))]


S = load(RES / "scan_ledger_w*.csv")
A = [r for r in csv.DictReader(open(RES / "lt_merged.csv", newline=""))
     if r["campaign"] == "A" and float(r["peak_Te"]) == 1100]
A3 = [r for r in A if float(r["dmult"]) == 3]
A6 = [r for r in A if float(r["dmult"]) == 6]


def pk(rows, col):
    k = sum(int(r[col]) for r in rows)
    return wilson(k, len(rows)), k, len(rows)


def errplot(ax, xs, rows_list, col, **kw):
    v = [pk(r, col)[0] for r in rows_list]
    ax.errorbar(xs, [a[0] for a in v], yerr=[[a[1] for a in v], [a[2] for a in v]], capsize=2.5, **kw)


def finish(ax, path):
    ax.set_ylabel("switching probability")
    ax.set_ylim(-0.04, 1.08)
    ax.figure.tight_layout()
    ax.figure.savefig(path, dpi=300)
    print(path)


# ------------------------------------------------------------ composition
def fig_composition():
    xs = sorted({float(r["xgd"]) for r in S if r["campaign"] == "C"})
    rows = [[r for r in S if r["campaign"] == "C" and float(r["xgd"]) == x] for x in xs]
    fig, ax = plt.subplots(figsize=(4.8, 3.0))
    errplot(ax, xs, rows, "sw_sign_last2", fmt="o-", color="tab:blue", ms=4.5, lw=1.3,
            label="20 ps, sign criterion")
    errplot(ax, [x + 0.002 for x in xs], rows, "sw_prod_tend", fmt="s--", color="0.5", mfc="white", ms=4,
            lw=1.0, label=r"$t_\mathrm{end}=4.8$ ps, $|m_z|>0.2$")
    x0 = MOM_FE / (MOM_FE + MOM_GD)
    # compensation estimate from the sublattice |m_z| over the last 2 ps of the 20-ps runs
    net = []
    for x, rr in zip(xs, rows):
        mfe = sum(abs(float(r["fe_last2"])) for r in rr) / len(rr)
        mgd = sum(abs(float(r["gd_last2"])) for r in rr) / len(rr)
        net.append((1 - x) * MOM_FE * mfe - x * MOM_GD * mgd)
    xc = next(xa + na * (xb - xa) / (na - nb) for xa, xb, na, nb in zip(xs, xs[1:], net, net[1:]) if na > 0 >= nb)
    ax.axvline(x0, color="tab:orange", ls=":", lw=1.0)
    ax.axvline(xc, color="tab:red", ls=":", lw=1.0)
    ax.text(x0 + 0.002, 0.30, f"compensation\nT = 0: {x0:.3f}", color="tab:orange", fontsize=7)
    ax.text(xc + 0.002, 0.08, f"compensation\n≈300 K: {xc:.3f}\n(estimate)", color="tab:red", fontsize=7)
    ax.set_xlabel("Gd fraction $x$")
    ax.legend(loc="lower left", frameon=False)
    ax.set_title(r"1100 K, $d=6$, $n=20$ per point", loc="left", fontsize=8)
    finish(ax, HERE / "fig_composition_20ps.png")
    plt.close(fig)
    return x0, xc


# ------------------------------------------------------------ sensitivity
def fig_sensitivity():
    fig, ax = plt.subplots(figsize=(3.6, 2.9))
    scs = [0.5, 0.75, 1.0, 1.5]
    for prm, c, mk, off, lab in [("alpha", "tab:red", "o", -0.012, r"$\alpha_t$"), ("K", "tab:green", "s", 0.012, "$K$")]:
        rows = [A6 if s == 1.0 else [r for r in S if r["campaign"] == "S" and r["param"] == prm and float(r["scale"]) == s]
                for s in scs]
        errplot(ax, [s + off for s in scs], rows, "sw_sign_last2", fmt=mk + "-", color=c, ms=4, lw=1.2,
                label=f"{lab}, 20 ps")
        errplot(ax, [s + off for s in scs], rows, "sw_prod_tend", fmt=mk + "--", color=c, mfc="white", ms=4,
                lw=0.9, alpha=0.7, label=rf"{lab}, $t_\mathrm{{end}}$")
    ax.set_xlabel("scale factor (× literature value)")
    ax.set_xticks(scs)
    ax.legend(loc="lower right", frameon=False, ncol=2, columnspacing=0.8)
    ax.set_title(r"1100 K, $d=6$, $n=20$", loc="left", fontsize=8)
    finish(ax, HERE / "figS2_sensitivity_20ps.png")
    plt.close(fig)


# ------------------------------------------------------------ size
def fig_size():
    atoms = {13: 8788, 16: 16384, 18: 23328}
    ns = [13, 16, 18]
    rows = [A3 if n == 13 else [r for r in S if r["campaign"] == "Z" and int(r["nside"]) == n] for n in ns]
    old = load(PAPER / "raw_iremb" / "s3_ledger_w*.csv")
    fig, ax = plt.subplots(figsize=(3.6, 2.9))
    xs = [atoms[n] / 1e3 for n in ns]
    errplot(ax, xs, rows, "sw_sign_last2", fmt="o-", color="tab:blue", ms=4.5, lw=1.3,
            label=r"$d=3$, 20 ps, sign")
    errplot(ax, [x + 0.3 for x in xs], rows, "sw_prod_tend", fmt="s--", color="0.5", mfc="white", ms=4, lw=1.0,
            label=r"$d=3$, $t_\mathrm{end}$")
    orow = [[r for r in old if int(r["nside"]) == n] for n in ns]
    v = [wilson(sum(int(r["switched"]) for r in o), len(o)) for o in orow]
    ax.errorbar([x - 0.3 for x in xs], [a[0] for a in v], yerr=[[a[1] for a in v], [a[2] for a in v]], fmt="^:",
                color="tab:purple", ms=4, lw=1.0, capsize=2.5, label=r"$d=6$, $t_\mathrm{end}$ (first scan)")
    ax.set_xlabel(r"system size $N$ ($10^3$ atoms)")
    ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.4), frameon=False)
    ax.set_title(r"1100 K, $n=20$ per point", loc="left", fontsize=8)
    finish(ax, HERE / "figS3_size_20ps.png")
    plt.close(fig)


# ------------------------------------------------------------ field
def fig_field():
    radu = load(PAPER / "raw_h98" / "radu_ledger_w*.csv")
    ost = load(PAPER / "raw_h98" / "ostler_ledger_w*.csv")
    new = [A3] + [[r for r in S if r["campaign"] == "F" and float(r["bz"]) == b] for b in (0.5, 10.0)]
    old = [(sum(int(r["sw_prod_tend"]) for r in A6), len(A6)),
           (sum(int(r["switched"]) for r in radu), len(radu)),
           (sum(int(r["switched"]) for r in ost), len(ost))]
    labels = ["0 T", "0.5 T", "10 T\nopposing"]
    fig, ax = plt.subplots(figsize=(3.8, 2.9))
    w = 0.38
    for i in range(3):
        p, lo, hi = wilson(*old[i])
        ax.bar(i - w / 2, p, w, yerr=[[lo], [hi]], color="0.75", capsize=3, label=r"$d=6$, $t_\mathrm{end}$" if i == 0 else None)
        ax.text(i - w / 2, min(p + hi, 1.0) + 0.03, f"{old[i][0]}/{old[i][1]}", ha="center", fontsize=6.5)
        (p, lo, hi), k, n = pk(new[i], "sw_sign_last2")
        ax.bar(i + w / 2, p, w, yerr=[[lo], [hi]], color="tab:blue", capsize=3, label=r"$d=3$, 20 ps" if i == 0 else None)
        ax.text(i + w / 2, min(p + hi, 1.0) + 0.03, f"{k}/{n}", ha="center", fontsize=6.5)
    ax.set_xticks(range(3), labels)
    ax.legend(loc="upper center", frameon=False, ncol=2)
    ax.set_title("1100 K", loc="left", fontsize=8)
    ax.set_ylabel("switching probability")
    ax.set_ylim(0, 1.3)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    fig.tight_layout()
    fig.savefig(HERE / "fig_field_20ps.png", dpi=300)
    print(HERE / "fig_field_20ps.png")
    plt.close(fig)


if __name__ == "__main__":
    print("compensation T=0 %.3f, ~300 K %.3f" % fig_composition())
    fig_sensitivity()
    fig_size()
    fig_field()
