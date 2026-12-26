"""Figures for the EQ campaign: main GdFeCo studies from a 300 K pre-equilibrated start
(JMMM revision, plan ../revision/longtail/EQ_PLAN_2026-12-19.md, results commit 2bf6eb0).

Inputs (CSV only):
  ../revision/longtail/results/eq_ledger_w*.csv     EQ runs (PD, S, C, Z, F)
  ../revision/longtail/results/r8_ledger_w*.csv     R8 runs = EQ PD runs of 5 cells (same builder)
  ../revision/longtail/results/eq_dc.csv            d_c(T_e0) with bootstrap intervals (eq_analyze.py)
  ../revision/longtail/results/lt_dc.csv            d_c, T = 0 start, 20-ps re-runs (comparison)
  ../revision/longtail/results/lt_merged.csv        campaign A (T = 0 start, 20 ps), 1100 K d 6
  ../revision/longtail/results/scan_ledger_w*.csv   T = 0 start S and C scans (comparison)
  ../revision/longtail/runs_r8_local/runs_r8/r8_eq_T1100_d6_r*/magz_all.csv
                                                    m_z(t) of the 20 headline runs (copied from iREMB)
Read-outs: sign criterion at 20 ps (primary, filled), production criterion at t_end = 0.8 d ps (open).
Outputs (this folder): fig_sublattice_eq.png, fig6_phase_eq.png, figS5_dc_eq.png,
  fig_composition_eq.png, figS2_sensitivity_eq.png, figS3_size_eq.png, fig_field_eq.png
  (the field figure also reads results/ctrl_ledger_w*.csv: -z field and pulse-free backgrounds),
  eq_headline_stats.txt
"""
import csv
import glob
import math
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt   # noqa: E402
from scipy.optimize import curve_fit   # noqa: E402

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent
LT = PAPER / "revision" / "longtail"
RES = LT / "results"
MOM_FE, MOM_GD = 1.92, 7.63
DT = 0.0002                        # ps per step (gdfeco_switching.DT)
N_PULSE = int(round(7.0 / DT))     # 5 ps alpha 0.1 + 2 ps alpha 0.01 at 300 K before the pulse
TES = [800, 1100, 1400, 1700, 2000, 2300, 2600, 2900]
DS = [1, 2, 3, 4, 5, 6, 7, 8]
plt.rcParams.update({"font.size": 8, "axes.labelsize": 9, "axes.titlesize": 9,
                     "legend.fontsize": 7, "xtick.labelsize": 8, "ytick.labelsize": 8})


def wilson(k, n, z=1.959964):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, p - (c - h)), max(0.0, (c + h) - p)


def load(pattern):
    return [r for f in sorted(glob.glob(str(RES / pattern))) for r in csv.DictReader(open(f, newline=""))]


EQ = load("eq_ledger_w*.csv")
for r in load("r8_ledger_w*.csv"):
    EQ.append(dict(r, campaign="PD", param="", scale="1", xgd="0.25", nside="13", bz="0"))
SC0 = load("scan_ledger_w*.csv")
A0 = [r for r in csv.DictReader(open(RES / "lt_merged.csv", newline="")) if r["campaign"] == "A"]


def sel(rows, **kw):
    return [r for r in rows if all(float(r[k]) == v for k, v in kw.items())]


def sel_c(rows, camp, **kw):
    return sel([r for r in rows if r["campaign"] == camp], **kw)


def pk(rows, col):
    k = sum(int(r[col]) for r in rows)
    return wilson(k, len(rows)), k, len(rows)


def errplot(ax, xs, rows_list, col, **kw):
    v = [pk(r, col)[0] for r in rows_list]
    ax.errorbar(xs, [a[0] for a in v], yerr=[[a[1] for a in v], [a[2] for a in v]], capsize=2.5, **kw)


def finish(ax, path, top=1.08):
    ax.set_ylabel("switching probability")
    ax.set_ylim(-0.04, top)
    ax.figure.tight_layout()
    ax.figure.savefig(path, dpi=300)
    print(path)


# ------------------------------------------------------------ headline trajectories
def exp_decay(t, m0, tau):
    return m0 * np.exp(-t / tau)


def traj(path):
    seen, t, fe, gd = set(), [], [], []
    for r in csv.DictReader(open(path, newline="")):
        st = int(r["step"])
        if st in seen:
            continue
        seen.add(st)
        t.append((st - N_PULSE) * DT)
        fe.append(float(r["mz_fe"]))
        gd.append(float(r["mz_gd"]))
    o = np.argsort(t)
    return np.array(t)[o], np.array(fe)[o], np.array(gd)[o]


def same_sign_runs(t, fe, gd):
    """Same criterion as v2_final_analysis.py: sign(Fe) = sign(Gd), both |m_z| > 0.05; pulse stage only."""
    m = (t >= 0) & (np.sign(fe) == np.sign(gd)) & (np.abs(fe) > 0.05) & (np.abs(gd) > 0.05)
    idx = np.where(m)[0]
    if not idx.size:
        return None
    runs = np.split(idx, np.where(np.diff(idx) > 1)[0] + 1)
    return max(runs, key=len)


def pd_transitions():
    rows = [r for r in EQ if r["campaign"] == "PD"]
    a = sum(1 for r in rows if r["sw_sign_last2"] == "1" and r["sw_prod_tend"] == "0")
    b = sum(1 for r in rows if r["sw_sign_last2"] == "0" and r["sw_prod_tend"] == "1")
    ks = sum(int(r["sw_sign_last2"]) for r in rows)
    kt = sum(int(r["sw_prod_tend"]) for r in rows)
    return (f"PD (n = {len(rows)}): switched at 20 ps (sign) {ks}, at t_end {kt}; "
            f"switched at 20 ps but not at t_end {a}; switched at t_end but not at 20 ps {b}")


def fig_sublattice():
    files = sorted(glob.glob(str(LT / "runs_r8_local" / "runs_r8" / "r8_eq_T1100_d6_r*" / "magz_all.csv")),
                   key=lambda f: int(Path(f).parent.name.rsplit("_r", 1)[1]))
    assert len(files) == 20, len(files)
    led = {int(r["rep"]): r for r in sel(EQ, peak_Te=1100.0, dmult=6.0) if r["campaign"] == "PD"}
    tf, tg, dur, out, cross = [], [], [], [], []  # tf, tg become arrays below
    for f in files:
        rep = int(Path(f).parent.name.rsplit("_r", 1)[1])
        t, fe, gd = traj(f)
        mask = (t >= 0) & (t <= 0.5)
        pfe, _ = curve_fit(exp_decay, t[mask], np.abs(fe[mask]), p0=[0.7, 0.1], maxfev=5000)
        pgd, _ = curve_fit(exp_decay, t[mask], np.abs(gd[mask]), p0=[0.5, 0.3], maxfev=5000)
        ok = 0 < pfe[1] < 5 and 0 < pgd[1] < 5
        if ok:
            tf.append(pfe[1]); tg.append(pgd[1])
        run = same_sign_runs(t, fe, gd)
        d = 0.0 if run is None else t[run[-1]] - t[run[0]]
        dur.append(d)
        if led[rep]["sw_sign_last2"] == "1":   # first time each sublattice is past zero by 0.02
            pos = t >= 0
            cross.append((t[pos][np.argmax(fe[pos] < -0.02)], t[pos][np.argmax(gd[pos] > 0.02)]))
        out.append(f"rep {rep:2d}: sign {led[rep]['sw_sign_last2']} tend {led[rep]['sw_prod_tend']} "
                   f"tau_Fe {pfe[1]:.3f} tau_Gd {pgd[1]:.3f}{'' if ok else ' (excluded)'} "
                   f"same-sign {d:.3f} ps" + ("" if run is None else f" [{t[run[0]]:.2f},{t[run[-1]]:.2f}]"))
    ks = sum(int(led[r]["sw_sign_last2"]) for r in led)
    kt = sum(int(led[r]["sw_prod_tend"]) for r in led)
    nff = sum(1 for d in dur if d > 0.008)
    sw_reps = [r for r in sorted(led) if led[r]["sw_sign_last2"] == "1"]
    nff_sw = sum(1 for r, d in zip(sorted(led), dur) if d > 0.008 and r in sw_reps)
    med = float(np.median([d for d in dur if d > 0.008]))
    med_sw = float(np.median([d for r, d in zip(sorted(led), dur) if d > 0.008 and r in sw_reps]))
    tf, tg = np.array(tf), np.array(tg)
    s = [f"headline 1100 K d6, 300 K start (R8 runs = EQ PD), n = {len(files)}",
         f"switched: sign {ks}/20, t_end {kt}/20",
         f"tau_Fe = {np.mean(tf):.3f} +/- {np.std(tf):.3f} ps, tau_Gd = {np.mean(tg):.3f} +/- {np.std(tg):.3f} ps "
         f"(n = {len(tf)}; fit |m_z| = m0 exp(-t/tau), 0-0.5 ps), ratio {np.mean(tg)/np.mean(tf):.2f}",
         "ratio of means, bootstrap over reps (20000, seed 20261222): 95%% CI [%.2f, %.2f]" % tuple(
             np.percentile([np.mean(tg[i]) / np.mean(tf[i]) for i in
                            [np.random.default_rng(20261222 + b).integers(0, len(tf), len(tf)) for b in range(20000)]],
                           [2.5, 97.5])),
         f"same-sign interval (> 1 sample) in {nff}/20 runs, median {med:.3f} ps; "
         f"among the {len(sw_reps)} sign-switched runs: {nff_sw}/{len(sw_reps)}, median {med_sw:.3f} ps",
         f"pulse-start m_z (mean): Fe {np.mean([float(led[r]['fe_start']) for r in led]):+.3f}, "
         f"Gd {np.mean([float(led[r]['gd_start']) for r in led]):+.3f}",
         f"sign-switched runs: first m_Fe < -0.02 at median {np.median([a for a, _ in cross]):.2f} ps "
         f"[{min(a for a, _ in cross):.2f}, {max(a for a, _ in cross):.2f}], first m_Gd > +0.02 at median "
         f"{np.median([b for _, b in cross]):.2f} ps [{min(b for _, b in cross):.2f}, {max(b for _, b in cross):.2f}]; "
         f"Gd later than Fe in {sum(1 for a, b in cross if b > a)}/{len(cross)}",
         pd_transitions(), ""] + out
    (HERE / "eq_headline_stats.txt").write_text("\n".join(s) + "\n")
    print("\n".join(s[:5]))

    rep = 0 if led[0]["sw_sign_last2"] == "1" else min(sw_reps)
    t, fe, gd = traj(files[[int(Path(f).parent.name.rsplit("_r", 1)[1]) for f in files].index(rep)])
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw={"width_ratios": [1.0, 1.3]})
    for ax, (lo, hi) in zip(axs, [(-1.0, 5.0), (-1.0, 20.0)]):
        m = (t >= lo) & (t <= hi)
        ss = (t >= 0) & (np.sign(fe) == np.sign(gd)) & (np.abs(fe) > 0.02) & (np.abs(gd) > 0.02)
        ax.fill_between(t, -0.85, 0.85, where=ss, color="gold", alpha=0.45, lw=0, zorder=0,
                        label=r"same sign, both $|m_z|>0.02$" if ax is axs[0] else None)
        ax.axvline(0, color="0.5", lw=0.6, ls=":")
        ax.plot(t[m], fe[m], color="tab:orange", lw=1.1, label="Fe")
        ax.plot(t[m], gd[m], color="tab:purple", lw=1.1, label="Gd")
        ax.axhline(0, color="gray", lw=0.6)
        ax.set_xlim(lo, hi)
        ax.set_ylim(-0.85, 0.85)
        ax.set_xlabel("time after pulse start (ps)")
    for x, lab in [(0.6, "$T_e^0$"), (1.8, "$T_e^0/2$"), (3.7, "300 K")]:
        axs[0].text(x, 0.76, lab, fontsize=7, color="0.3", ha="center")
    for ax in axs:
        ax.axvline(1.2, color="0.6", lw=0.6, ls=":")
        ax.axvline(2.4, color="0.6", lw=0.6, ls=":")
    axs[0].set_ylabel(r"sublattice $m_z$")
    axs[0].legend(loc="lower left", frameon=False)
    axs[0].set_title(f"(a) first 5 ps, rep {rep}", loc="left", fontsize=8)
    axs[1].set_title("(b) whole run (20 ps after the pulse start)", loc="left", fontsize=8)
    fig.tight_layout()
    fig.savefig(HERE / "fig_sublattice_eq.png", dpi=300)
    plt.close(fig)
    ss = (t >= 0) & (np.sign(fe) == np.sign(gd)) & (np.abs(fe) > 0.02) & (np.abs(gd) > 0.02)
    msg = (f"figure run rep {rep}: same-sign total (both > 0.02) {ss.sum() * (t[1] - t[0]):.2f} ps, "
           f"from {t[ss].min():.2f} to {t[ss].max():.2f} ps; with 0.05: "
           f"{0 if same_sign_runs(t, fe, gd) is None else len(same_sign_runs(t, fe, gd))} samples")
    with open(HERE / "eq_headline_stats.txt", "a") as f:
        f.write(msg + "\n")
    print(HERE / "fig_sublattice_eq.png", msg)


# ------------------------------------------------------------ phase diagram
def grid(col):
    P = np.full((len(TES), len(DS)), np.nan)
    for i, te in enumerate(TES):
        for j, d in enumerate(DS):
            rows = [r for r in sel(EQ, peak_Te=float(te), dmult=float(d)) if r["campaign"] == "PD"]
            assert len(rows) == 20, (te, d, len(rows))
            P[i, j] = sum(int(r[col]) for r in rows) / 20
    return P


def draw(ax, P, title):
    im = ax.imshow(P, origin="lower", cmap="viridis", vmin=0, vmax=1, aspect="auto")
    for i in range(len(TES)):
        for j in range(len(DS)):
            ax.text(j, i, f"{P[i, j]:.2f}", ha="center", va="center", fontsize=7,
                    color="white" if P[i, j] < 0.6 else "black")
    ax.set_xticks(range(len(DS)), [str(d) for d in DS])
    ax.set_yticks(range(len(TES)), [str(t) for t in TES])
    ax.set_xlabel("cooling-duration multiplier $d$")
    ax.set_title(title)
    return im


def fig6():
    Ps, Pt = grid("sw_sign_last2"), grid("sw_prod_tend")
    fig, axs = plt.subplots(1, 2, figsize=(7.5, 3.6), sharey=True)
    draw(axs[0], Ps, "(a) judged at 20 ps (sign criterion)")
    im = draw(axs[1], Pt, r"(b) same runs judged at $t_\mathrm{end}=0.8d$ ps")
    axs[0].set_ylabel(r"peak electron temperature $T_e^{0}$ (K)")
    cb = fig.colorbar(im, ax=axs, pad=0.02, fraction=0.04)
    cb.set_label("switching probability $P$")
    fig.savefig(HERE / "fig6_phase_eq.png", dpi=350, bbox_inches="tight")
    np.savetxt(HERE / "fig6_phase_eq_values.csv", np.hstack([np.array(TES)[:, None], Ps, Pt]),
               delimiter=",", fmt="%.3f",
               header="Te0," + ",".join(f"20ps_d{d}" for d in DS) + "," + ",".join(f"tend_d{d}" for d in DS),
               comments="")
    i, j = int(np.nanargmax(Ps) // 8), int(np.nanargmax(Ps) % 8)
    print(HERE / "fig6_phase_eq.png", f"runs {20 * 64}; cells with P_sign = 1.00: {int((Ps == 1).sum())}")


def figS5():
    fig, ax = plt.subplots(figsize=(3.6, 2.9))
    sets = [(RES / "eq_dc.csv", None, "sign", "tab:blue", "s", "-", "300 K start, 20 ps (sign)"),
            (RES / "eq_dc.csv", None, "tend", "tab:red", "o", "-", r"300 K start, $t_\mathrm{end}$"),
            (RES / "lt_dc.csv", "A", "sign", "tab:blue", "s", "--", "$T=0$ start, 20 ps (sign)")]
    for f, camp, crit, c, mk, ls, lab in sets:
        xs, ys, lo, hi, xn, xl = [], [], [], [], [], []
        for r in csv.DictReader(open(f, newline="")):
            if r["criterion"] != crit or (camp and r["campaign"] != camp):
                continue
            te = int(float(r["peak_Te"]))
            v = r["dc_interp"]
            if v == ">8":
                xn.append(te)
                continue
            if v.startswith("<="):
                xl.append((te, float(v[2:])))
                continue
            y = float(v)
            bl = float(r["boot_lo"])
            bh = 8.6 if r["boot_hi"] in ("inf", ">8") else float(r["boot_hi"])
            xs.append(te); ys.append(y); lo.append(y - bl); hi.append(bh - y)
        mfc = c if ls == "-" else "white"
        ax.errorbar(xs, ys, yerr=[lo, hi], color=c, marker=mk, mfc=mfc, ms=4, lw=1.1, ls=ls, capsize=2,
                    label=lab)
        if xn:
            ax.scatter(xn, [8.6] * len(xn), marker="^", color=c, s=20)
        if xl:
            ax.scatter([a for a, _ in xl], [b - 0.25 for _, b in xl], marker="v", facecolor=mfc, edgecolor=c, s=20)
    ax.text(2950, 8.05, r"$\blacktriangle$: $P<0.5$ for all $d\leq8$", ha="right", va="bottom", fontsize=6.5,
            color="0.3")
    ax.text(2950, 1.05, r"$\blacktriangledown$: $d_c\leq$ smallest $d$ run", ha="right", va="bottom",
            fontsize=6.5, color="0.3")
    ax.set_ylim(0.4, 10.4)
    ax.set_xlabel(r"peak electron temperature $T_e^{0}$ (K)")
    ax.set_ylabel(r"critical multiplier $d_c$ ($P=0.5$)")
    ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.55), frameon=False, borderaxespad=0.3)
    fig.tight_layout()
    fig.savefig(HERE / "figS5_dc_eq.png", dpi=350)
    plt.close(fig)
    print(HERE / "figS5_dc_eq.png")


# ------------------------------------------------------------ composition
def fig_composition():
    xs = sorted({float(r["xgd"]) for r in EQ if r["campaign"] == "C"})
    rows = [sel_c(EQ, "C", xgd=x) for x in xs]
    rows0 = [sel_c(SC0, "C", xgd=x) for x in xs]
    fig, ax = plt.subplots(figsize=(4.8, 3.4))
    errplot(ax, xs, rows, "sw_sign_last2", fmt="o-", color="tab:blue", ms=4.5, lw=1.3,
            label="300 K start, 20 ps, sign")
    errplot(ax, [x + 0.002 for x in xs], rows, "sw_prod_tend", fmt="s--", color="0.45", mfc="white", ms=4,
            lw=1.0, label=r"300 K start, $t_\mathrm{end}=4.8$ ps")
    ax.plot([x - 0.002 for x in xs], [pk(r, "sw_sign_last2")[0][0] for r in rows0], "x:", color="0.6", ms=4,
            lw=0.8, label="$T=0$ start, 20 ps, sign")
    x0 = MOM_FE / (MOM_FE + MOM_GD)
    net = []
    for x, rr in zip(xs, rows):      # net moment at the pulse start (300 K equilibrium), as eq_analyze.py
        mfe = sum(abs(float(r["fe_start"])) for r in rr) / len(rr)
        mgd = sum(abs(float(r["gd_start"])) for r in rr) / len(rr)
        net.append((1 - x) * MOM_FE * mfe - x * MOM_GD * mgd)
    xc = next(xa + na * (xb - xa) / (na - nb) for xa, xb, na, nb in zip(xs, xs[1:], net, net[1:]) if na > 0 >= nb)
    ax.axvline(x0, color="tab:orange", ls=":", lw=1.0)
    ax.axvline(xc, color="tab:red", ls=":", lw=1.0)
    ax.text(x0, 1.10, f"compensation, $T=0$: {x0:.3f}", color="tab:orange", fontsize=7, ha="center")
    ax.text(xc + 0.01, 1.10, f"compensation, 300 K: {xc:.3f}", color="tab:red", fontsize=7, ha="center")
    ax.set_xlabel("Gd fraction $x$")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, frameon=False, columnspacing=1.0)
    ax.set_title(r"1100 K, $d=6$, $n=20$ per point", loc="left", fontsize=8, pad=14)
    finish(ax, HERE / "fig_composition_eq.png", top=1.18)
    plt.close(fig)
    return x0, xc


# ------------------------------------------------------------ sensitivity
def fig_sensitivity():
    ref = [r for r in sel(EQ, peak_Te=1100.0, dmult=6.0) if r["campaign"] == "PD"]
    ref0 = sel(A0, peak_Te=1100.0, dmult=6.0)
    fig, ax = plt.subplots(figsize=(3.6, 2.9))
    scs = [0.5, 0.75, 1.0, 1.5]
    for prm, c, mk, off, lab in [("alpha", "tab:red", "o", -0.012, r"$\alpha_t$"), ("K", "tab:green", "s", 0.012, "$K$")]:
        rows = [ref if s == 1.0 else [r for r in EQ if r["campaign"] == "S" and r["param"] == prm
                                      and float(r["scale"]) == s] for s in scs]
        rows0 = [ref0 if s == 1.0 else [r for r in SC0 if r["campaign"] == "S" and r["param"] == prm
                                        and float(r["scale"]) == s] for s in scs]
        errplot(ax, [s + off for s in scs], rows, "sw_sign_last2", fmt=mk + "-", color=c, ms=4, lw=1.2,
                label=f"{lab}, 20 ps")
        errplot(ax, [s + off for s in scs], rows, "sw_prod_tend", fmt=mk + "--", color=c, mfc="white", ms=4,
                lw=0.9, alpha=0.7, label=rf"{lab}, $t_\mathrm{{end}}$")
        ax.plot([s + 2 * off for s in scs], [pk(r, "sw_sign_last2")[0][0] for r in rows0], "x", color=c, ms=4,
                alpha=0.6, label=f"{lab}, $T=0$ start, 20 ps")
    ax.set_xlabel("scale factor (× literature value)")
    ax.set_xticks(scs)
    ax.legend(loc="lower right", frameon=False, ncol=2, columnspacing=0.8, fontsize=6.5)
    ax.set_title(r"1100 K, $d=6$, $n=20$, 300 K start", loc="left", fontsize=8)
    finish(ax, HERE / "figS2_sensitivity_eq.png")
    plt.close(fig)


# ------------------------------------------------------------ size and field (800 K, d = 5)
def ref_800_5():
    return [r for r in sel(EQ, peak_Te=800.0, dmult=5.0) if r["campaign"] == "PD"]


def fig_size():
    atoms = {13: 8788, 16: 16384, 18: 23328}
    ns = [13, 16, 18]
    rows = [ref_800_5() if n == 13 else sel_c(EQ, "Z", nside=float(n)) for n in ns]
    fig, ax = plt.subplots(figsize=(3.6, 2.9))
    xs = [atoms[n] / 1e3 for n in ns]
    errplot(ax, xs, rows, "sw_sign_last2", fmt="o-", color="tab:blue", ms=4.5, lw=1.3, label="20 ps, sign")
    errplot(ax, [x + 0.3 for x in xs], rows, "sw_prod_tend", fmt="s--", color="0.5", mfc="white", ms=4, lw=1.0,
            label=r"$t_\mathrm{end}=4$ ps")
    ax.set_xlabel(r"system size $N$ ($10^3$ atoms)")
    ax.legend(loc="upper right", frameon=False)
    ax.set_title(r"800 K, $d=5$, $n=20$, 300 K start", loc="left", fontsize=8)
    finish(ax, HERE / "figS3_size_eq.png")
    plt.close(fig)


def fig_field():
    """B along z at 800 K, d = 5. +z: EQ campaign F; -z: CTRL campaign Fm (lt_ctrl.py);
    crosses: pulse-free background of the same field (CTRL campaign N, N_side 13)."""
    CT = load("ctrl_ledger_w*.csv")
    fields = [-10.0, -0.5, 0.0, 0.5, 10.0]
    rows, bg = [], []
    for b in fields:
        if b == 0:
            rows.append(ref_800_5())
        elif b > 0:
            rows.append(sel_c(EQ, "F", bz=b))
        else:
            rows.append(sel_c(CT, "Fm", bz=b))
        bg.append(sel_c(CT, "N", bz=b, nside=13.0))
    labels = ["$-10$ T", "$-0.5$ T", "0 T", "+0.5 T", "+10 T"]
    fig, ax = plt.subplots(figsize=(4.6, 2.9))
    w = 0.36
    for i in range(len(fields)):
        for col, off, color, lab in [("sw_sign_last2", -w / 2, "tab:blue", "20 ps, sign"),
                                     ("sw_prod_tend", w / 2, "0.75", r"$t_\mathrm{end}=4$ ps")]:
            (p, lo, hi), k, n = pk(rows[i], col)
            ax.bar(i + off, p, w, yerr=[[lo], [hi]], color=color, capsize=3, label=lab if i == 0 else None)
            ax.text(i + off, min(p + hi, 1.0) + 0.03, f"{k}/{n}", ha="center", fontsize=6.5)
        (p, lo, hi), k, n = pk(bg[i], "sw_sign_last2")
        ax.errorbar(i - w / 2, p, yerr=[[lo], [hi]], fmt="x", color="k", ms=5, capsize=2, lw=0.8,
                    label="no pulse, 20 ps" if i == 0 else None)
    ax.set_xticks(range(len(fields)), labels)
    ax.set_xlabel(r"applied field along $z$ (initial Fe direction: $+z$)")
    ax.legend(loc="upper center", frameon=False, ncol=3)
    ax.set_title(r"800 K, $d=5$, 300 K start", loc="left", fontsize=8)
    ax.set_ylabel("switching probability")
    ax.set_ylim(0, 1.3)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    fig.tight_layout()
    fig.savefig(HERE / "fig_field_eq.png", dpi=300)
    plt.close(fig)
    print(HERE / "fig_field_eq.png")


def fig_field2():
    """FIELD2 (lt_field2.py, FIELD2_PLAN_2026-12-22.md): target field B along z switched on at the pulse start,
    800 K, d = 5, 300 K start; n = 40 paired replicas per field (campaign P); crosses: pulse-free runs in the
    same field (campaign Q, n = 20). Replaces fig_field (first field study, withdrawn)."""
    F2 = load("field2_ledger_9[48]_w*.csv")
    fields = [-10.0, -0.5, 0.0, 0.5, 10.0]
    labels = ["$-10$ T", "$-0.5$ T", "0", "+0.5 T", "+10 T"]
    fig, ax = plt.subplots(figsize=(4.6, 2.9))
    w = 0.36
    for i, b in enumerate(fields):
        rows = [r for r in F2 if r["campaign"] == "P" and float(r["bz"]) == b]
        bg = [r for r in F2 if r["campaign"] == "Q" and float(r["bz"]) == b]
        assert len(rows) == 40 and len(bg) == 20, (b, len(rows), len(bg))
        for col, off, color, lab in [("sw_sign_last2", -w / 2, "tab:blue", "20 ps, sign"),
                                     ("sw_prod_tend", w / 2, "0.75", r"$t_\mathrm{end}=4$ ps")]:
            (p, lo, hi), k, n = pk(rows, col)
            ax.bar(i + off, p, w, yerr=[[lo], [hi]], color=color, capsize=3, label=lab if i == 0 else None)
            ax.text(i + off, min(p + hi, 1.0) + 0.03, f"{k}/{n}", ha="center", fontsize=6.5)
        (p, lo, hi), k, n = pk(bg, "sw_sign_last2")
        ax.errorbar(i - w / 2, p, yerr=[[lo], [hi]], fmt="x", color="k", ms=5, capsize=2, lw=0.8,
                    label="no pulse, 20 ps" if i == 0 else None)
    ax.set_xticks(range(len(fields)), labels)
    ax.set_xlabel(r"field along $z$, on from the pulse start ($+z$: parallel to Fe)")
    ax.legend(loc="upper center", frameon=False, ncol=3)
    ax.set_title(r"800 K, $d=5$, 300 K start", loc="left", fontsize=8)
    ax.set_ylabel("switching probability")
    ax.set_ylim(0, 1.3)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    fig.tight_layout()
    fig.savefig(HERE / "fig_field2.png", dpi=300)
    plt.close(fig)
    print(HERE / "fig_field2.png")


if __name__ == "__main__":
    fig_sublattice()
    fig6()
    figS5()
    print("compensation T=0 %.3f, 300 K %.3f" % fig_composition())
    fig_sensitivity()
    fig_size()
    fig_field()
    fig_field2()
