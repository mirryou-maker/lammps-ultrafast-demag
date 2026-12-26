"""Fig. S10: E3, GdFeCo switching driven by a self-consistent 2TM source term.

Main data: the repeat with the exchange cutoff at 3.0 A (e3c_cells.csv, written by
`e3_analyze.py c30`; per-run series in paper/revision/longtail/runs_scans/E3c/).
Panel (a) also shows the first version (cutoff 3.4 A, e3_cells.csv) as open grey markers.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt   # noqa: E402

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "revision" / "e3" / "results"
RUNS = HERE.parent / "revision" / "longtail" / "runs_scans" / "E3c"
STEP0, DT = 35000, 0.0002
plt.rcParams.update({"font.size": 8, "axes.labelsize": 9, "axes.titlesize": 9,
                     "legend.fontsize": 7, "xtick.labelsize": 8, "ytick.labelsize": 8})
COL = {"JA22": "#1f77b4", "VAMP": "#d62728"}


def rows(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def cols(path):
    out = []
    for line in Path(path).read_text().splitlines():
        if line.strip() and line[0] != "#" and not line[0].isalpha():
            out.append([float(x) for x in line.replace(",", " ").split()])
    return out


def label(ts, e, rep):
    return RUNS / f"e3_{ts}_E{e:g}_eta0_B100_r{rep}"


def mean_series(ts, e, fname, col):
    acc = {}
    for rep in range(8):
        for r in cols(label(ts, e, rep) / fname):
            s = int(r[0])
            if s >= STEP0:
                acc.setdefault(s, []).append(r[col])
    ks = sorted(acc)
    return [(k - STEP0) * DT for k in ks], [sum(acc[k]) / len(acc[k]) for k in ks]


def main():
    cells = rows(RES / "e3c_cells.csv")
    old = rows(RES / "e3_cells.csv")
    fig, ax = plt.subplots(1, 3, figsize=(7.5, 3.0), constrained_layout=True)

    a = ax[0]
    for ts in ("JA22", "VAMP"):
        c = [r for r in cells if r["tset"] == ts]
        e = [float(r["e_abs"]) / 1e8 for r in c]
        for key, ls, mk, lab in (("P_sign", "-", "o", "sign reversed"), ("P_prod", ":", "s", r"$|m_z|>0.2$")):
            p = [float(r[key]) for r in c]
            lo = [float(r[key]) - float(r[key + "_lo"]) for r in c]
            hi = [float(r[key + "_hi"]) - float(r[key]) for r in c]
            off = 0.06 if key == "P_prod" else 0.0
            a.errorbar([x + off for x in e], p, yerr=[lo, hi], color=COL[ts], ls=ls, marker=mk, ms=3.5,
                       capsize=2, lw=1, label=f"{ts}, {lab}")
        o = [r for r in old if r["tset"] == ts]
        a.plot([float(r["e_abs"]) / 1e8 - 0.06 for r in o], [float(r["P_sign"]) for r in o], ls="none",
               marker="o" if ts == "JA22" else "D", mfc="none", mec="0.55", ms=3.5, mew=0.8,
               label=f"{ts}, sign, cutoff 3.4 Å")
    a.set_xlabel(r"$E_\mathrm{abs}$ ($10^8$ J m$^{-3}$)")
    a.set_ylabel("switching probability")
    a.set_ylim(-0.05, 1.45)
    a.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    a.legend(loc="upper center", frameon=False, ncol=2, fontsize=6, handlelength=1.6, columnspacing=0.8)
    a.set_title("(a)", loc="left")

    b = ax[1]
    for e, ls in ((3e8, ":"), (5e8, "-"), (8e8, "--")):
        t, te = mean_series("JA22", e, "te_t.csv", 1)
        b.plot(t, te, color=COL["JA22"], ls=ls, lw=1, label=rf"$T_e$, {e/1e8:g}")
        t, tl = mean_series("JA22", e, "tl.txt", 1)
        b.plot(t, tl, color="0.4", ls=ls, lw=1, label=rf"$T_l$, {e/1e8:g}")
    b.set_xlim(0, 10)
    b.set_xlabel("time after pulse onset (ps)")
    b.set_ylabel("temperature (K)")
    b.legend(ncol=2, frameon=False, title=r"JA22, $E_\mathrm{abs}$ ($10^8$ J m$^{-3}$)", title_fontsize=7)
    b.set_title("(b)", loc="left")

    c = ax[2]
    m = cols(label("JA22", 5e8, 0) / "magz.csv")
    t = [(r[0] - STEP0) * DT for r in m]
    fe = [r[1] for r in m]
    gd = [r[2] for r in m]
    c.plot(t, fe, color="tab:orange", lw=1, label=r"$m_z$ Fe")
    c.plot(t, gd, color="tab:purple", lw=1, label=r"$m_z$ Gd")
    c.fill_between(t, -0.8, 0.8, where=[f * g > 0 and abs(f) > 0.02 and abs(g) > 0.02 for f, g in zip(fe, gd)],
                   color="0.85", step="mid", label="same sign")
    c.axhline(0, color="k", lw=0.5)
    c.set_xlim(0, 10)
    c.set_ylim(-0.8, 0.8)
    c.set_xlabel("time after pulse onset (ps)")
    c.set_ylabel(r"$m_z$")
    c.legend(frameon=False, loc="upper right")
    c.set_title(r"(c) JA22, $5\times10^8$ J m$^{-3}$, rep 0", loc="left")

    out = HERE / "figS10_e3_2tm.png"
    fig.savefig(out, dpi=300)
    print(out)


if __name__ == "__main__":
    main()
