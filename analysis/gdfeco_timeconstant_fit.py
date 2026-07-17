"""Demagnetization time-constant fitting (PAPER_STRATEGY.md 5.1 item 4):
extract tau_Fe, tau_Gd from the early-time exponential decay of |m_z| for
each sublattice, separately, across the n=20 replica ensemble already
computed for the (T_e=1400K, duration_mult=2.0) cell of the 8x8 phase
diagram (STRATEGY.md 9.54) -- no new LAMMPS runs, pure re-analysis of
existing log files (gdfeco_grid8_Te1400_d2p0_r*.log).

Physical motivation (STRATEGY.md 9.32): Ostler et al.'s model predicts
differential Fe/Gd relaxation from the 1/mu_i LLG prefactor alone (same
damping alpha_t for both) -- i.e. tau_i proportional to mu_i, so
tau_Gd/tau_Fe should be of order mu_Gd/mu_Fe = 7.63/2.217 = 3.44. This
script tests that prediction quantitatively against the simulated
trajectories for the first time in this project (previously only
described qualitatively, e.g. in the representative spin map).

Fitting window: only the peak-pulse stage (steps 0 to `base`, T_e=1400K
held constant) is used, and only up to each trajectory's first zero
crossing (beyond which a single decaying exponential is no longer a
meaningful model) -- ln|m(t)| = ln(m0) - t/tau via linear regression.
"""

import re
import glob
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
RUN_DIR = HERE / "gdfeco"
DT = 0.0002  # ps

MOM_FE = 2.217
MOM_GD = 7.63

# schedule for Te=1400K, duration_mult=2.0 (gdfeco_phasediagram_8x8.py):
# base = int(1000*2.0) = 2000 steps of peak T_e=1400K
PEAK_STAGE_STEPS = 2000


def parse_thermo(text):
    lines = text.splitlines()
    rows = []
    in_table = False
    for line in lines:
        if re.match(r"\s*Step\s+v_magz_fe\s+v_magz_gd", line):
            in_table = True
            continue
        if in_table:
            parts = line.split()
            if len(parts) == 3 and re.match(r"^-?\d+$", parts[0]):
                step, mfe, mgd = parts
                rows.append((int(step), float(mfe), float(mgd)))
            elif parts and parts[0] == "Loop":
                in_table = False
    return rows


def fit_tau(steps, m):
    """Fit ln|m| = ln(m0) - t/tau using only points before the first sign
    change (relative to m[0]) and within the peak-pulse window. Returns
    (tau_ps, r2) or (None, None) if not enough usable points."""
    sign0 = np.sign(m[0]) if m[0] != 0 else 1.0
    t = np.array(steps) * DT
    absm = np.abs(m)

    # cut at first sign flip (exclusive) or end of peak stage
    cutoff_idx = len(m)
    for i in range(1, len(m)):
        if np.sign(m[i]) != sign0 and m[i] != 0:
            cutoff_idx = i
            break

    tt = t[:cutoff_idx]
    aa = absm[:cutoff_idx]
    mask = aa > 1e-3   # avoid log(~0)
    tt, aa = tt[mask], aa[mask]
    if len(tt) < 4:
        return None, None

    y = np.log(aa)
    A = np.vstack([tt, np.ones_like(tt)]).T
    slope, intercept = np.linalg.lstsq(A, y, rcond=None)[0]
    if slope >= 0:
        return None, None   # not decaying (fit failed / noise-dominated)
    tau = -1.0 / slope
    y_pred = A @ np.array([slope, intercept])
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - y.mean()) ** 2)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
    return tau, r2


def main():
    logs = sorted(RUN_DIR.glob("gdfeco_grid8_Te1400_d2p0_r*.log"))
    print(f"Found {len(logs)} replica logs")

    tau_fe_list, tau_gd_list = [], []
    example_traj = None

    for log in logs:
        rows = parse_thermo(log.read_text(errors="replace"))
        rows = [r for r in rows if r[0] <= PEAK_STAGE_STEPS]
        if len(rows) < 5:
            continue
        steps = [r[0] for r in rows]
        mfe = [r[1] for r in rows]
        mgd = [r[2] for r in rows]

        tau_fe, r2_fe = fit_tau(steps, mfe)
        tau_gd, r2_gd = fit_tau(steps, mgd)

        if tau_fe is not None and r2_fe > 0.7:
            tau_fe_list.append(tau_fe)
        if tau_gd is not None and r2_gd > 0.7:
            tau_gd_list.append(tau_gd)

        if example_traj is None and tau_fe is not None and tau_gd is not None:
            example_traj = (steps, mfe, mgd, tau_fe, tau_gd)

    tau_fe_arr = np.array(tau_fe_list)
    tau_gd_arr = np.array(tau_gd_list)

    print(f"\nUsable fits: Fe {len(tau_fe_arr)}/{len(logs)}, Gd {len(tau_gd_arr)}/{len(logs)}")
    print(f"tau_Fe = {tau_fe_arr.mean():.4f} +/- {tau_fe_arr.std():.4f} ps  (n={len(tau_fe_arr)})")
    print(f"tau_Gd = {tau_gd_arr.mean():.4f} +/- {tau_gd_arr.std():.4f} ps  (n={len(tau_gd_arr)})")
    ratio = tau_gd_arr.mean() / tau_fe_arr.mean()
    mu_ratio = MOM_GD / MOM_FE
    print(f"tau_Gd/tau_Fe = {ratio:.3f}  (predicted from mu_Gd/mu_Fe = {mu_ratio:.3f})")

    # save raw values
    csv_path = HERE / "gdfeco_timeconstants.csv"
    with open(csv_path, "w") as f:
        f.write("species,tau_ps\n")
        for v in tau_fe_arr:
            f.write(f"Fe,{v:.6f}\n")
        for v in tau_gd_arr:
            f.write(f"Gd,{v:.6f}\n")
    print(f"Saved {csv_path}")

    # figure: (a) example trajectory with fits, (b) tau distributions
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    if example_traj:
        steps, mfe, mgd, tau_fe_ex, tau_gd_ex = example_traj
        t = np.array(steps) * DT
        axes[0].plot(t, mfe, "o-", color="tab:orange", ms=3, lw=1, label="Fe (simulated)")
        axes[0].plot(t, mgd, "o-", color="tab:purple", ms=3, lw=1, label="Gd (simulated)")
        t_fit = np.linspace(0, t[-1], 50)
        axes[0].plot(t_fit, mfe[0] * np.exp(-t_fit / tau_fe_ex), "--", color="tab:orange",
                     lw=1.5, label=f"Fe fit: $\\tau$={tau_fe_ex:.3f} ps")
        axes[0].plot(t_fit, mgd[0] * np.exp(-t_fit / tau_gd_ex), "--", color="tab:purple",
                     lw=1.5, label=f"Gd fit: $\\tau$={tau_gd_ex:.3f} ps")
        axes[0].axhline(0, color="gray", lw=0.6)
        axes[0].set_xlabel("time [ps]")
        axes[0].set_ylabel(r"$m_z$")
        axes[0].set_title("Example replica: early-time exponential decay fit")
        axes[0].legend(fontsize=8)
        axes[0].grid(alpha=0.3)

    axes[1].boxplot([tau_fe_arr, tau_gd_arr], tick_labels=["Fe", "Gd"])
    axes[1].set_ylabel(r"fitted $\tau$ [ps]")
    axes[1].set_title(f"$\\tau_{{Gd}}/\\tau_{{Fe}}$ = {ratio:.2f}  "
                       f"(predicted from $\\mu_{{Gd}}/\\mu_{{Fe}}$ = {mu_ratio:.2f})\n"
                       f"n={len(tau_fe_arr)} (Fe), n={len(tau_gd_arr)} (Gd) replicas")
    axes[1].grid(alpha=0.3)

    fig.suptitle("Sublattice-resolved demagnetization time constants, "
                 "T_e=1400K peak-pulse stage (STRATEGY.md 9.61)")
    fig.tight_layout()
    png_path = HERE / "gdfeco_timeconstants_plot.png"
    fig.savefig(png_path, dpi=150)
    print(f"Saved {png_path}")


if __name__ == "__main__":
    main()
