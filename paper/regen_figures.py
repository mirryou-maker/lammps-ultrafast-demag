"""Regenerate paper figures with >=150% larger fonts and non-overlapping
label placement.

Two mechanisms:
1. Existing figure scripts (concept flow, TTM schematic, radial exchange,
   Ostler comparison) are re-executed with every explicit `fontsize=N`
   scaled x1.5 and `figsize=(a, b)` enlarged x1.3 so text has room.
2. Data figures (fig4, fig6a/b, fig7a/b, fig8, figS1-S3) are replotted
   here directly from their CSVs with large rcParams fonts.
"""
import csv
import math
import re
import runpy
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
DT = 0.0002  # ps/step (production timestep)

BIG = {
    "font.size": 22, "axes.labelsize": 24, "axes.titlesize": 23,
    "xtick.labelsize": 19, "ytick.labelsize": 19, "legend.fontsize": 19,
}


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return p, (c - h) / d, (c + h) / d


# ---------------------------------------------------------------- mechanism 1
def scale_and_run(script, produced, target, fscale=2.5, cscale=1.4,
                  extra_subs=()):
    src = (HERE / script).read_text(encoding="utf-8")
    if fscale != 1:
        src = re.sub(r"fontsize=(\d+(?:\.\d+)?)",
                     lambda m: f"fontsize={float(m.group(1)) * fscale:g}", src)
    if cscale != 1:
        src = re.sub(r"figsize=\((\d+(?:\.\d+)?),\s*(\d+(?:\.\d+)?)\)",
                     lambda m: f"figsize=({float(m.group(1)) * cscale:g}, "
                               f"{float(m.group(2)) * cscale:g})", src)
    for pat, rep in extra_subs:
        src = re.sub(pat, rep, src)
    tmp = HERE / f"_tmp_scaled_{script}"
    tmp.write_text(src, encoding="utf-8")
    try:
        runpy.run_path(str(tmp), run_name="__main__")
    finally:
        tmp.unlink()
    if produced != target:
        shutil.copyfile(HERE / produced, HERE / target)
    print(f"regenerated {target}")


# ---------------------------------------------------------------- mechanism 2
def read_rows(name):
    with open(HERE / name, newline="") as f:
        return list(csv.DictReader(f))


def fig4():
    rows = read_rows("ttm_spin_demag_results.csv")
    fig, ax = plt.subplots(figsize=(9, 6))
    for case, label, color in [("control", "control ($T_e^0$ = 4.2 K)", "tab:gray"),
                               ("hot", "pulse ($T_e^0$ = 1500 K)", "tab:red")]:
        sel = [r for r in rows if r["case"] == case]
        ax.plot([float(r["time_ps"]) for r in sel],
                [float(r["magz"]) for r in sel], lw=2.2, color=color, label=label)
    ax.set_xlabel("time (ps)")
    ax.set_ylabel(r"$m_z$")
    ax.legend(loc="center right")
    fig.tight_layout()
    fig.savefig(HERE / "fig4_fe_demag_validation.png", dpi=200)
    print("regenerated fig4")


def phase_heatmap(csv_name, out_name, title):
    rows = read_rows(csv_name)
    tes = sorted({float(r["peak_Te"]) for r in rows})
    ds = sorted({float(r["duration_mult"]) for r in rows})
    P = np.zeros((len(tes), len(ds)))
    CI = np.zeros_like(P)
    for r in rows:
        i = tes.index(float(r["peak_Te"])); j = ds.index(float(r["duration_mult"]))
        P[i, j] = float(r["p_hat"]); CI[i, j] = float(r["ci_width"]) / 2
    fig, ax = plt.subplots(figsize=(12.5, 9.5))
    im = ax.imshow(P, origin="lower", cmap="viridis", vmin=0, vmax=1, aspect="auto")
    for i in range(len(tes)):
        for j in range(len(ds)):
            ax.text(j, i, f"{P[i, j]:.2f}\n±{CI[i, j]:.2f}", ha="center",
                    va="center", fontsize=16,
                    color="white" if P[i, j] < 0.6 else "black")
    ax.set_xticks(range(len(ds)), [f"{d:g}" for d in ds])
    ax.set_yticks(range(len(tes)), [f"{t:g}" for t in tes])
    ax.set_xlabel("cooling duration multiplier $d$")
    ax.set_ylabel("peak electron temperature $T_e^{\\,0}$ (K)")
    ax.set_title(title, pad=14)
    cb = fig.colorbar(im, ax=ax, pad=0.02)
    cb.set_label("switching probability")
    fig.tight_layout()
    fig.savefig(HERE / out_name, dpi=200)
    print(f"regenerated {out_name}")


def convergence(csv_name, out_name, title):
    rows = read_rows(csv_name)
    sizes = sorted({int(r["N_atoms"]) for r in rows})
    xs, ps, lo, hi = [], [], [], []
    for N in sizes:
        sel = [int(r["switched"]) for r in rows if int(r["N_atoms"]) == N]
        p, l, h = wilson(sum(sel), len(sel))
        xs.append(N); ps.append(p); lo.append(p - l); hi.append(h - p)
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.errorbar(xs, ps, yerr=[lo, hi], marker="o", ms=9, capsize=5, lw=2)
    ax.set_xscale("log")
    ax.set_xlabel("system size $N$ (atoms)")
    ax.set_ylabel("switching probability")
    ax.set_ylim(0, 1)
    ax.set_title(title, pad=12)
    fig.tight_layout()
    fig.savefig(HERE / out_name, dpi=200)
    print(f"regenerated {out_name}")


def fig8():
    rows = read_rows("gdfeco_critical_cooling_rate.csv")
    tes = [float(r["peak_Te"]) for r in rows]
    rc = [float(r["R_critical_K_per_ps"]) for r in rows]
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.plot(tes, rc, marker="s", ms=9, lw=2, color="tab:purple")
    ax.set_xlabel("peak electron temperature $T_e^{\\,0}$ (K)")
    ax.set_ylabel("critical cooling rate (K/ps)")
    fig.tight_layout()
    fig.savefig(HERE / "fig8_critical_cooling_rate.png", dpi=200)
    print("regenerated fig8")


def figS1():
    rows = read_rows("gdfeco_energy_conservation.csv")
    conds = sorted({r["condition"] for r in rows})
    fig, axes = plt.subplots(2, 1, figsize=(9.5, 9), sharex=True)
    for cond in conds:
        sel = [r for r in rows if r["condition"] == cond]
        t = [int(r["step"]) * DT for r in sel]
        axes[0].plot(t, [float(r["emag_eV"]) for r in sel], lw=2, label=cond)
        axes[1].plot(t, [float(r["tspin_K"]) for r in sel], lw=2, label=cond)
    n_thermo = 6000 * DT
    for ax in axes:
        ax.axvline(n_thermo, color="0.5", ls="--", lw=1.2)
        ax.legend()
    axes[0].set_ylabel("magnetic energy (eV)")
    axes[1].set_ylabel("spin temperature (K)")
    axes[1].set_xlabel("time (ps)")
    axes[0].set_title("thermostatted → adiabatic (right of dashed line)", pad=12)
    fig.tight_layout()
    fig.savefig(HERE / "figS1_energy_conservation.png", dpi=200)
    print("regenerated figS1")


def figS2():
    rows = [(r["param"], float(r["scale"]), float(r["p_hat"]),
             float(r["wilson_lo"]), float(r["wilson_hi"]))
            for r in read_rows("gdfeco_sensitivity_scan.csv")]
    fig, ax = plt.subplots(figsize=(9, 6))
    for param, marker, label in [("alpha_t", "o", r"$\alpha_t$"), ("K", "s", "$K$")]:
        pts = [r for r in rows if r[0] == param]
        if param == "K":
            pts += [("K", 1.0, *r[2:]) for r in rows
                    if r[0] == "alpha_t" and r[1] == 1.0]
        pts.sort(key=lambda r: r[1])
        xs = [r[1] for r in pts]; ps = [r[2] for r in pts]
        err = [[max(0.0, r[2] - r[3]) for r in pts],
               [max(0.0, r[4] - r[2]) for r in pts]]
        ax.errorbar(xs, ps, yerr=err, marker=marker, ms=9, capsize=5, lw=2,
                    label=label)
    ax.set_xlabel("parameter scale factor (× literature value)")
    ax.set_ylabel("switching probability")
    ax.set_ylim(0, 1.08)
    ax.legend(loc="lower left")
    fig.tight_layout()
    fig.savefig(HERE / "figS2_sensitivity_scan.png", dpi=200)
    print("regenerated figS2")


def figS3():
    rows = read_rows("gdfeco_convergence_recheck_largeN.csv")
    xs = [int(r["N_atoms"]) for r in rows]
    ps = [float(r["p_hat"]) for r in rows]
    lo = [float(r["p_hat"]) - float(r["wilson_lo"]) for r in rows]
    hi = [float(r["wilson_hi"]) - float(r["p_hat"]) for r in rows]
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.errorbar(xs, ps, yerr=[lo, hi], marker="o", ms=9, capsize=5, lw=2)
    ax.set_xlabel("system size $N$ (atoms)")
    ax.set_ylabel("switching probability")
    ax.set_ylim(0, 1)
    fig.tight_layout()
    fig.savefig(HERE / "figS3_largeN_convergence.png", dpi=200)
    print("regenerated figS3")


if __name__ == "__main__":
    plt.rcParams.update(BIG)
    # fig1 script has natively large fonts -- run unscaled
    scale_and_run("make_concept_figure.py",
                  "fig1_concept_flow.png", "fig1_concept_flow.png",
                  fscale=1, cscale=1)
    # fig2: rewritten clean schematic with natively fitted fonts
    scale_and_run("make_fig2_schematic.py",
                  "fig2_ttm_spin_schematic.png", "fig2_ttm_spin_schematic.png",
                  fscale=1, cscale=1)
    # fig3: moderate scaling; legend shrunk to ~80% and moved off the curves
    scale_and_run("gdfeco_radial_shape_figure.py",
                  "gdfeco_radial_shape_comparison.png",
                  "fig3_radial_exchange_rederivation.png",
                  fscale=1.8, cscale=1.5,
                  extra_subs=[(r'ax\.legend\(loc="upper right", fontsize=[\d.]+\)',
                               'ax.legend(loc="lower left", fontsize=13)'),
                              (r'ax\.set_title\("pair_style[^\n]*\n\s*"[^\n]*\)',
                               'ax.set_title("Radial shape function: bcc-reused vs re-derived")')])
    # fig5a: refit/replot from the archived replica logs, fonts x1.2
    scale_and_run("gdfeco_timeconstant_fit.py",
                  "gdfeco_timeconstants_plot.png",
                  "fig5a_sublattice_timeconstants.png",
                  fscale=1.2, cscale=1.15,
                  extra_subs=[(r"RUN_DIR\.glob\(",
                               r"Path(r'D:\\Claude-Code-R\\LAMMPS-Ultfafast-Demag\\analysis\\gdfeco').glob("),
                              # drop the long suptitle (caption lives in the paper)
                              (r'fig\.suptitle\("Sublattice[^\n]*\n\s*"[^\n]*\)',
                               "pass"),
                              # shorten both panel titles so they fit
                              # (function repls: backslashes pass through verbatim)
                              (r'axes\[0\]\.set_title\("[^"]*"\)',
                               lambda m: 'axes[0].set_title("Example replica: exponential fit")'),
                              (r'axes\[1\]\.set_title\(f"\$\\\\tau[^\n]*"\n\s*f"[^\n]*"\n\s*f"[^\n]*"\)',
                               lambda m: 'axes[1].set_title(f"$\\\\tau_{{Gd}}/\\\\tau_{{Fe}}$'
                                         ' = {ratio:.2f} (prediction {mu_ratio:.2f})")')])
    scale_and_run("make_ostler_comparison.py",
                  "fig5c_ostler_comparison.png", "fig5c_ostler_comparison.png")
    fig4()
    phase_heatmap("gdfeco_prob_phasediagram_8x8_with_CI.csv",
                  "fig6a_phasediagram_uncorrected.png",
                  "(a) without (1/$\\mu_i$) correction")
    phase_heatmap("gdfeco_prob_phasediagram_8x8_with_CI_corrected.csv",
                  "fig6b_phasediagram_corrected.png",
                  "(b) with (1/$\\mu_i$) correction")
    convergence("gdfeco_convergence_study.csv",
                "fig7a_convergence_uncorrected.png",
                "(a) without (1/$\\mu_i$) correction")
    convergence("gdfeco_convergence_study_corrected.csv",
                "fig7b_convergence_corrected.png",
                "(b) with (1/$\\mu_i$) correction")
    fig8()
    figS1()
    figS2()
    figS3()
    print("all done")
