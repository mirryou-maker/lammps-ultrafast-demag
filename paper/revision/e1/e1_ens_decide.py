"""E1 ensemble decision (criterion fixed 2026-12-08 ~16:15 KST, BEFORE any
ensemble run started).

Why: the v2 single-seed test (e1_v2_decide.py) showed that seed-to-seed
variance during the laser transient is 3-5x the equilibrium sigma, so the
slope - flat difference (front max 0.051) could not be separated from seed
noise (flat_s1 - flat_s2 max 0.040). This ensemble repeats v2 exactly
(e1_slab.py defaults, fluence 1.0, nx=100, ny=6) with 8 fresh seeds per arm
(seeds 21-28), on ubuntu94 (seeds 21-27) and ubuntu98 (seed 28), both arms
on each host. The v2 pilot runs (seeds 1, 2) are NOT included.

Statistic, per region (slab = all bins, front = first FRONT coarse bins):
  y_i(t)    = <|m|> of run i, 0.5 ps running mean
  Dbar(t)   = mean_{slope} y - mean_{flat} y
  S         = max_{0 <= t <= 5 ps} |Dbar(t)|
Null: exact permutation over all C(16,8) = 12870 splits of the 16 runs into
two groups of 8 (arm labels exchangeable under "no effect").
  p = fraction of splits with S_perm >= S_obs.
Verdict (pre-registered, Bonferroni over the two regions):
  DETECTED     if p < 0.025 in either region; sign and time of the extremum
               are reported (slope deeper demag => Dbar < 0).
  NOT DETECTED otherwise; report S_obs and the 95th percentile of S_perm as
               the detectable-effect scale ("upper bound" wording in paper).
Descriptive only (not part of the verdict): Dbar(t) with a pointwise Welch
standard error, the min <|m|> and its time per arm, final values at 15 ps.

Usage: python e1_ens_decide.py <ens_dir>     (expects slope_sNN, flat_sNN)
Writes <ens_dir>/e1_ens_decision.txt and <ens_dir>/e1_ens_series.csv.

Amendment 2 (2026-12-08 20:10 KST, BEFORE any frozen run started): the same
script also decides slope vs frozen (plan arm (c): rigid lattice, spin bath
replays T_e(x,t) recorded from the slope run with the SAME seed).
  python e1_ens_decide.py ens --arms slope frozen --tmax 15 --tag frozen
A moving 300 K lattice can shift <|m|> at all times (thermal disorder and
expansion reduce the effective exchange), so the PRIMARY window is the whole
run, 0-15 ps; statistic, permutation null and threshold (p < 0.025 in either
region) are otherwise unchanged. SECONDARY (reported, Bonferroni p < 0.025):
demag depth A_i = y_i(t=0, raw first frame) - min_t y_i (smoothed, edges
excluded); statistic |mean_a A - mean_b A| with the same exact permutation.
Amendment 3 (2026-12-08 22:10 KST, BEFORE any uniform run started): does the
LOCAL (depth-resolved) T_e matter? Arm "uniform" = rigid lattice, spin bath
replays the depth average of the same slope_sNN T_e(x,t) at each time
(e1_slab.py tetable --uniform; cell weights = overlap with the slab, C_e is
constant so this conserves the electron energy). Run dir uniform_sNN uses
LAMMPS seed NN+10 (independent noise from frozen_sNN, which uses seed NN).
  python e1_ens_decide.py ens --arms frozen uniform --tmax 15 --tag uniform
Same primary (0-15 ps, p < 0.025 in either region) and secondary (demag
depth) tests as Amendment 2. Dbar = frozen(local) - uniform.
The slope/flat decision above is unchanged (defaults: --arms slope flat
--tmax 5, outputs without tag).
"""
import argparse
import itertools
import sys
from pathlib import Path

import numpy as np

from e1_analyze import load

DT = 1e-4          # ps per step
FRONT = 5          # coarse bins (~5.7 nm) on the heated side
WIN_PS = 0.5
T_MAX = 5.0
SEEDS = range(21, 29)


def smooth(y, t):
    n = max(1, int(round(WIN_PS / np.median(np.diff(t)))))
    return np.convolve(y, np.ones(n) / n, mode="same"), n


def main(ens, arm_a="slope", arm_b="flat", t_max=T_MAX, tag=""):
    ens = Path(ens)
    runs, labels, missing = [], [], []
    for arm in (arm_a, arm_b):
        for s in SEEDS:
            p = ens / f"{arm}_s{s}" / "prof.txt"
            try:
                d = load(p)
            except (OSError, ValueError, IndexError):
                missing.append(p.parent.name)
                continue
            runs.append(d)
            labels.append(arm)
    if missing:
        print("MISSING/UNREADABLE:", ", ".join(missing))
    nt = min(len(d["t"]) for d in runs)
    t = runs[0]["t"][:nt] * DT
    lab = np.array(labels)
    out = [f"runs: {arm_a}={np.sum(lab == arm_a)}, {arm_b}={np.sum(lab == arm_b)}, "
           f"t_end={t[-1]:.2f} ps, window 0-{t_max:g} ps, Dbar = {arm_a} - {arm_b}"]
    cols = {"t_ps": t}
    for name, sl in (("slab", slice(None)), ("front", slice(0, FRONT))):
        Y, Y0 = [], []
        for d in runs:
            raw = d["m"][:nt, sl].mean(1)
            y, n = smooth(raw, t)
            Y.append(y)
            Y0.append(raw[0])
        Y, Y0 = np.array(Y), np.array(Y0)
        w = (t <= t_max)
        w[:n] = False
        w[nt - n:] = False
        a, b = Y[lab == arm_a], Y[lab == arm_b]
        dbar = a.mean(0) - b.mean(0)
        se = np.sqrt(a.var(0, ddof=1) / len(a) + b.var(0, ddof=1) / len(b))
        k = np.argmax(np.abs(dbar) * w)
        s_obs = np.abs(dbar[w]).max()
        idx = np.arange(len(Y))
        na = len(a)
        s_perm = []
        for g in itertools.combinations(idx, na):
            m = np.zeros(len(Y), bool)
            m[list(g)] = True
            s_perm.append(np.abs(Y[m].mean(0)[w] - Y[~m].mean(0)[w]).max())
        s_perm = np.array(s_perm)
        pval = np.mean(s_perm >= s_obs - 1e-15)
        q95 = np.quantile(s_perm, 0.95)
        verdict = "DETECTED" if pval < 0.025 else "NOT DETECTED"
        out.append(f"{name:5s}: S_obs=max|Dbar|={s_obs:.4f} at t={t[k]:.2f} ps "
                   f"(Dbar={dbar[k]:+.4f}, pointwise SE={se[k]:.4f}); "
                   f"perm p={pval:.4f} ({len(s_perm)} splits), null q95={q95:.4f} -> {verdict}")
        depth = Y0 - Y[:, n:nt - n].min(1)
        da = depth[lab == arm_a].mean() - depth[lab == arm_b].mean()
        d_perm = []
        for g in itertools.combinations(idx, na):
            m = np.zeros(len(Y), bool)
            m[list(g)] = True
            d_perm.append(abs(depth[m].mean() - depth[~m].mean()))
        p_d = np.mean(np.array(d_perm) >= abs(da) - 1e-15)
        if tag:
            out.append(f"       SECONDARY demag depth: {arm_a}-{arm_b} = {da:+.4f} "
                       f"({arm_a} {depth[lab == arm_a].mean():.3f}, {arm_b} {depth[lab == arm_b].mean():.3f}); "
                       f"perm p={p_d:.4f} -> {'DETECTED' if p_d < 0.025 else 'NOT DETECTED'}")
        for arm, A in ((arm_a, a), (arm_b, b)):
            mins = A[:, n:nt - n].min(1)   # exclude zero-padded smoothing edges
            out.append(f"       {arm:5s} min<|m|> mean={mins.mean():.3f} sd={mins.std(ddof=1):.3f}; "
                       f"final mean={A[:, nt - n - 1].mean():.3f}")
        edge = np.ones(nt, bool)
        edge[n:nt - n] = False
        for arr in (dbar, se, a, b):
            arr[..., edge] = np.nan
        cols[f"{name}_dbar"] = dbar
        cols[f"{name}_se"] = se
        cols[f"{name}_{arm_a}_mean"] = a.mean(0)
        cols[f"{name}_{arm_b}_mean"] = b.mean(0)
    txt = "\n".join(out)
    print(txt)
    sfx = f"_{tag}" if tag else ""
    (ens / f"e1_ens_decision{sfx}.txt").write_text(txt + "\n")
    keys = list(cols)
    np.savetxt(ens / f"e1_ens_series{sfx}.csv", np.column_stack([cols[c] for c in keys]),
               delimiter=",", header=",".join(keys), comments="", fmt="%.6g")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ens", nargs="?", default=".")
    ap.add_argument("--arms", nargs=2, default=["slope", "flat"])
    ap.add_argument("--tmax", type=float, default=T_MAX)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    main(a.ens, a.arms[0], a.arms[1], a.tmax, a.tag)
