"""Analyze all v2 (FDT-consistent noise, set R literature params, alpha_t=0.01,
headline condition Te0=1100K/d=6) recomputation data and produce final figures
for the revised main.tex / supplementary.tex."""
import csv
import glob
import math
from pathlib import Path

import numpy as np
from scipy.optimize import curve_fit
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
plt.rcParams.update({"font.size": 13, "axes.labelsize": 14, "axes.titlesize": 13})


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return p, (c - h) / d, (c + h) / d


def load_dedup(pattern):
    rows, seen = [], set()
    for f in glob.glob(str(HERE / pattern)):
        for r in csv.DictReader(open(f)):
            k = tuple(r.items())
            if k not in seen:
                seen.add(k)
                rows.append(r)
    return rows


# ---------- (A) sublattice tau ----------
def exp_decay(t, m0, tau):
    return m0 * np.exp(-t / tau)


def analyze_tau():
    files = sorted(glob.glob(str(HERE / "tau_trajectories" / "tau_traj_*.csv")))
    taus_fe, taus_gd = [], []
    switched_count = 0
    ferro_intervals = []  # (rep, duration_ps) of same-sign Fe/Gd window
    for f in files:
        rows = list(csv.DictReader(open(f)))
        t = np.array([float(r["time_ps"]) for r in rows])
        mfe = np.array([float(r["magz_fe"]) for r in rows])
        mgd = np.array([float(r["magz_gd"]) for r in rows])
        # fit only the initial collapse (first 0.5 ps) with single exponential
        mask = t <= 0.5
        try:
            pfe, _ = curve_fit(exp_decay, t[mask], np.abs(mfe[mask]), p0=[1.0, 0.1], maxfev=5000)
            pgd, _ = curve_fit(exp_decay, t[mask], np.abs(mgd[mask]), p0=[1.0, 0.3], maxfev=5000)
            if 0 < pfe[1] < 5 and 0 < pgd[1] < 5:
                taus_fe.append(pfe[1])
                taus_gd.append(pgd[1])
        except Exception:
            pass
        if mfe[-1] * mfe[0] < 0 and mgd[-1] * mgd[0] < 0:
            switched_count += 1
        # S4: transient ferromagnetic-like state -- same-sign Fe/Gd interval
        same_sign = (np.sign(mfe) == np.sign(mgd)) & (np.abs(mfe) > 0.05) & (np.abs(mgd) > 0.05)
        if same_sign.any():
            idx = np.where(same_sign)[0]
            # longest contiguous run
            splits = np.where(np.diff(idx) > 1)[0]
            runs = np.split(idx, splits + 1)
            longest = max(runs, key=len)
            duration = t[longest[-1]] - t[longest[0]]
            ferro_intervals.append(duration)
        else:
            ferro_intervals.append(0.0)

    tau_fe_mean, tau_fe_std = np.mean(taus_fe), np.std(taus_fe)
    tau_gd_mean, tau_gd_std = np.mean(taus_gd), np.std(taus_gd)
    ratio = tau_gd_mean / tau_fe_mean
    n_ferro = sum(1 for d in ferro_intervals if d > 0.008)  # > 1 sample interval
    print(f"tau_Fe = {tau_fe_mean:.3f} +/- {tau_fe_std:.3f} ps (n={len(taus_fe)})")
    print(f"tau_Gd = {tau_gd_mean:.3f} +/- {tau_gd_std:.3f} ps (n={len(taus_gd)})")
    print(f"tau_Gd/tau_Fe = {ratio:.2f}  (mu_Gd/mu_Fe = {7.63/1.92:.2f})")
    print(f"switched: {switched_count}/{len(files)}")
    print(f"transient same-sign (ferro-like) interval seen in {n_ferro}/{len(files)} "
          f"trajectories, median duration {np.median([d for d in ferro_intervals if d>0]):.3f} ps"
          if n_ferro else "no transient same-sign interval found")

    # plot: representative trajectory (median tau_Gd run) overlay
    fig, ax = plt.subplots(figsize=(7, 5))
    for f, c, lab in [(files[0], "tab:orange", "Fe"), ]:
        pass
    rows = list(csv.DictReader(open(files[0])))
    t = np.array([float(r["time_ps"]) for r in rows])
    mfe = np.array([float(r["magz_fe"]) for r in rows])
    mgd = np.array([float(r["magz_gd"]) for r in rows])
    same_sign = (np.sign(mfe) == np.sign(mgd)) & (np.abs(mfe) > 0.05) & (np.abs(mgd) > 0.05)
    if same_sign.any():
        idx = np.where(same_sign)[0]
        splits = np.where(np.diff(idx) > 1)[0]
        runs = np.split(idx, splits + 1)
        longest = max(runs, key=len)
        ax.axvspan(t[longest[0]], t[longest[-1]], color="gold", alpha=0.35, zorder=0,
                   label="transient ferromagnetic-like state")
    ax.plot(t, mfe, color="tab:orange", lw=1.8, label=f"Fe ($\\tau$={tau_fe_mean:.2f} ps)")
    ax.plot(t, mgd, color="tab:purple", lw=1.8, label=f"Gd ($\\tau$={tau_gd_mean:.2f} ps)")
    ax.axhline(0, color="gray", lw=0.8)
    ax.set_xlabel("time (ps)")
    ax.set_ylabel(r"$m_z$ per sublattice")
    ax.legend()
    fig.tight_layout()
    fig.savefig(HERE / "fig5b_v2_sublattice_tau.png", dpi=200)
    return dict(tau_fe=tau_fe_mean, tau_fe_std=tau_fe_std, tau_gd=tau_gd_mean,
                tau_gd_std=tau_gd_std, ratio=ratio, switched=switched_count, n=len(files),
                n_ferro=n_ferro)


# ---------- (B) composition sweep ----------
def analyze_comp():
    rows = load_dedup("raw_h98/comp_ledger_w*.csv") + load_dedup("raw_iremb/comp_ledger_w*.csv")
    xs = sorted(set(float(r["x"]) for r in rows))
    ps, los, his, ns = [], [], [], []
    for x in xs:
        cell = [r for r in rows if abs(float(r["x"]) - x) < 1e-6]
        k = sum(int(r["switched"]) for r in cell)
        n = len(cell)
        p, lo, hi = wilson(k, n)
        ps.append(p); los.append(max(0, p - lo)); his.append(max(0, hi - p)); ns.append(n)
        print(f"  x={x:g}: P={p:.2f} [{lo:.2f},{hi:.2f}] ({k}/{n})")
    imax = int(np.argmax(ps))
    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    ax.errorbar(xs, ps, yerr=[los, his], marker="o", ms=7, capsize=4, lw=2, color="tab:blue")
    ax.axvspan(0.20, 0.24, color="gold", alpha=0.2, label="near ang.-mom. compensation")
    ax.set_xlabel("Gd fraction $x$")
    ax.set_ylabel("switching probability")
    ax.set_ylim(-0.03, 1.05)
    ax.legend()
    fig.tight_layout()
    fig.savefig(HERE / "fig_composition_v2.png", dpi=200)
    return dict(xs=xs, ps=ps, ns=ns, x_max=xs[imax], p_max=ps[imax])


# ---------- (C) S2 sensitivity ----------
def analyze_s2():
    rows = load_dedup("raw_h98/s2_ledger_w*.csv")
    out = {}
    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    for p_name, color in [("alpha", "tab:red"), ("K", "tab:green")]:
        scales = sorted(set(float(r["scale"]) for r in rows if r["param"] == p_name))
        ps, los, his = [], [], []
        for s in scales:
            cell = [r for r in rows if r["param"] == p_name and abs(float(r["scale"]) - s) < 1e-6]
            k = sum(int(r["switched"]) for r in cell)
            n = len(cell)
            p, lo, hi = wilson(k, n)
            ps.append(p); los.append(max(0, p - lo)); his.append(max(0, hi - p))
        out[p_name] = dict(scales=scales, ps=ps)
        ax.errorbar(scales, ps, yerr=[los, his], marker="o", ms=7, capsize=4, lw=2,
                    color=color, label=("$\\alpha_t$" if p_name == "alpha" else "$K$"))
        print(f"  {p_name}: " + ", ".join(f"x{s:g}={p:.2f}" for s, p in zip(scales, ps)))
    ax.set_xlabel("scale factor (x literature value)")
    ax.set_ylabel("switching probability")
    ax.set_ylim(-0.03, 1.05)
    ax.legend()
    fig.tight_layout()
    fig.savefig(HERE / "figS2_sensitivity_v2.png", dpi=200)
    return out


# ---------- (D) S3 large-N convergence ----------
def analyze_s3():
    rows = load_dedup("raw_iremb/s3_ledger_w*.csv")
    nsides = sorted(set(int(r["nside"]) for r in rows))
    atoms = {13: 8788, 16: 16384, 18: 23328}
    ps, los, his = [], [], []
    for ns in nsides:
        cell = [r for r in rows if int(r["nside"]) == ns]
        k = sum(int(r["switched"]) for r in cell)
        n = len(cell)
        p, lo, hi = wilson(k, n)
        ps.append(p); los.append(max(0, p - lo)); his.append(max(0, hi - p))
        print(f"  N_side={ns} (N={atoms[ns]}): P={p:.2f} [{lo:.2f},{hi:.2f}] ({k}/{n})")
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.errorbar([atoms[ns] for ns in nsides], ps, yerr=[los, his], marker="o", ms=8,
                capsize=4, lw=2, color="tab:blue")
    ax.set_xlabel("system size $N$ (atoms)")
    ax.set_ylabel("switching probability")
    ax.set_ylim(-0.03, 1.05)
    fig.tight_layout()
    fig.savefig(HERE / "figS3_largeN_v2.png", dpi=200)
    return dict(nsides=nsides, atoms=[atoms[n] for n in nsides], ps=ps)


# ---------- (E) Ostler field comparison ----------
def analyze_ostler():
    rows = load_dedup("raw_h98/ostler_ledger_w*.csv")
    k = sum(int(r["switched"]) for r in rows)
    n = len(rows)
    p, lo, hi = wilson(k, n)
    print(f"  Ostler 10T opposing field: P={p:.2f} [{lo:.2f},{hi:.2f}] ({k}/{n})")
    return dict(k=k, n=n, p=p, lo=lo, hi=hi)


# ---------- (F) critical cooling boundary (from already-complete full_a001 R) ----------
def analyze_critical_cooling():
    rows, seen = [], set()
    for f in [HERE / "phase2_ledger_h98.csv"]:
        for r in csv.DictReader(open(f)):
            key = (r["stage"], r["set"], r["alpha"], r["peak_Te"], r["dmult"], r["nside"], r["rep"])
            if key not in seen:
                seen.add(key)
                rows.append(r)
    rows = [r for r in rows if r["stage"] == "full_a001" and r["set"] == "R"]
    tes = sorted(set(float(r["peak_Te"]) for r in rows))
    thresh = {}
    for te in tes:
        ds = sorted(set(float(r["dmult"]) for r in rows if abs(float(r["peak_Te"]) - te) < 1e-6))
        for d in ds:
            cell = [r for r in rows if abs(float(r["peak_Te"]) - te) < 1e-6
                    and abs(float(r["dmult"]) - d) < 1e-6]
            k = sum(int(r["switched"]) for r in cell)
            n = len(cell)
            if n and k / n >= 0.5:
                thresh[te] = d
                break
    fig, ax = plt.subplots(figsize=(7, 5))
    tes_with = sorted(thresh.keys())
    ax.plot(tes_with, [thresh[t] for t in tes_with], "o-", ms=8, lw=2, color="tab:red")
    tes_without = [t for t in tes if t not in thresh]
    if tes_without:
        ax.scatter(tes_without, [8.5] * len(tes_without), marker="x", s=60, color="gray",
                   label="no threshold found up to $d$=8")
    ax.set_xlabel("peak electron temperature $T_e^0$ (K)")
    ax.set_ylabel("critical cooling-duration multiplier $d_c$\n(smallest $d$ with $P \\geq 0.5$)")
    if tes_without:
        ax.legend()
    fig.tight_layout()
    fig.savefig(HERE / "fig_critical_cooling_v2.png", dpi=200)
    print(f"  critical d_c(Te): {thresh}")
    return dict(thresh=thresh, tes_without=tes_without)


# ---------- (G) field (in)dependence comparison ----------
def analyze_field_comparison(zero_field_k, zero_field_n):
    radu_rows = load_dedup("raw_h98/radu_ledger_w*.csv")
    ostler_rows = load_dedup("raw_h98/ostler_ledger_w*.csv")
    conditions = [
        ("zero field\n(headline)", zero_field_k, zero_field_n, "tab:blue"),
        ("Radu\n0.5 T", sum(int(r["switched"]) for r in radu_rows), len(radu_rows), "tab:green"),
        ("Ostler\n10 T (opposing)", sum(int(r["switched"]) for r in ostler_rows), len(ostler_rows), "tab:red"),
    ]
    fig, ax = plt.subplots(figsize=(6.5, 5))
    for i, (label, k, n, color) in enumerate(conditions):
        p, lo, hi = wilson(k, n)
        ax.bar(i, p, yerr=[[max(0, p - lo)], [max(0, hi - p)]], color=color, capsize=6, width=0.6)
        ax.text(i, p + 0.05, f"{p:.2f}\n({k}/{n})", ha="center", fontsize=11)
    ax.set_xticks(range(len(conditions)), [c[0] for c in conditions])
    ax.set_ylabel("switching probability")
    ax.set_ylim(0, 1.15)
    fig.tight_layout()
    fig.savefig(HERE / "fig_field_comparison_v2.png", dpi=200)
    print("saved fig_field_comparison_v2.png")


if __name__ == "__main__":
    print("=== (A) sublattice tau ==="); r_tau = analyze_tau()
    print("=== (B) composition sweep ==="); r_comp = analyze_comp()
    print("=== (C) S2 sensitivity ==="); r_s2 = analyze_s2()
    print("=== (D) S3 large-N ==="); r_s3 = analyze_s3()
    print("=== (E) Ostler field ==="); r_ostler = analyze_ostler()
    print("=== (F) critical cooling ==="); r_crit = analyze_critical_cooling()
    print("=== (G) field comparison ==="); analyze_field_comparison(r_tau["switched"], r_tau["n"])
    print("\nAll figures saved.")
