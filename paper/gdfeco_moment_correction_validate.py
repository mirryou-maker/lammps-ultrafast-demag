"""Sub-topic A validation (STRATEGY.md 9.63/9.64, PAPER_STRATEGY.md 8-A):
does the new `fix moment/scale/spin` (src/fix_moment_scale_spin.cpp/h)
restore the physically-expected Fe-fast/Gd-slow demagnetization order,
and how does it affect switching probability?

Runs two conditions at the representative (T_e=1400K, duration_mult=2.0,
literal literature J1_FeGd, re-derived radial shape) cell, n=REPLICAS each:
  (a) baseline (no correction) -- as in all prior sections
  (b) with `fix moment/scale/spin` added last, mu_ref=MOM_FE (so Fe is
      unscaled, Gd gets scaled by MOM_FE/MOM_GD =~0.291, i.e. its
      effective torque -- both deterministic and stochastic -- is reduced
      to what the 1/mu_i LLG prefactor would predict)

For each condition: (1) switching probability with Wilson CI, (2) tau_Fe,
tau_Gd fit from the peak-pulse stage (reusing the STRATEGY.md 9.61
methodology), (3) tau_Gd/tau_Fe ratio vs the mu_Gd/mu_Fe=3.44 prediction.

Requires a rebuilt lmp.exe with fix_moment_scale_spin compiled in
(STRATEGY.md 9.63) -- run gdfeco_switching.py's LMP_EXE build first.
"""

import math
import re
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import gdfeco_switching as gfc

HERE = Path(__file__).resolve().parent
RUN_DIR = gfc.RUN_DIR
DT = gfc.DT

assert gfc.N_SIDE == 13
assert gfc.J1_FEGD == -0.006803
assert abs(gfc.J2_COMMON - 0.4050) < 1e-6 and abs(gfc.J3_COMMON - 3.1677) < 1e-6

PEAK_TE = 1400.0
DURATION_MULT = 2.0
N_REPLICAS = 20
MU_REF = gfc.MOM_FE   # Fe left unscaled; Gd scaled down by MOM_FE/MOM_GD


def make_schedule(peak_te, duration_mult):
    base = int(1000 * duration_mult)
    hold = int(2000 * duration_mult)
    mid = peak_te / 2.0
    return [(peak_te, base), (mid, base), (300.0, hold)]


def make_input(data_path, schedule, seed_base, use_correction):
    header = f"""units metal
dimension 3
boundary p p p
atom_style spin
atom_modify map array

read_data {data_path}

pair_style spin/exchange {gfc.CUTOFF}
pair_coeff 1 1 exchange {gfc.CUTOFF} {gfc.J1_FEFE} {gfc.J2_COMMON} {gfc.J3_COMMON}
pair_coeff 2 2 exchange {gfc.CUTOFF} {gfc.J1_GDGD} {gfc.J2_COMMON} {gfc.J3_COMMON}
pair_coeff 1 2 exchange {gfc.CUTOFF} {gfc.J1_FEGD} {gfc.J2_COMMON} {gfc.J3_COMMON}

group fe type 1
group gd type 2

fix 1 all precession/spin zeeman 0.0 0.0 0.0 1.0 anisotropy {gfc.ANISO_K} 0.0 0.0 1.0
fix 2 all nve/spin lattice frozen

timestep {DT}

fix 4a fe langevin/spin/ttm {gfc.ALPHA_FE} {seed_base+1} 3
fix 4b gd langevin/spin/ttm {gfc.ALPHA_GD} {seed_base+2} 3
"""
    if use_correction:
        header += f"fix 5 all moment/scale/spin {MU_REF}\n"

    header += """
compute mag_fe fe spin
compute mag_gd gd spin
variable magz_fe equal c_mag_fe[3]
variable magz_gd equal c_mag_gd[3]

thermo_style custom step v_magz_fe v_magz_gd
thermo 40
"""
    stages = []
    for i, (Te, nsteps) in enumerate(schedule):
        unfix_line = "unfix 3\n" if i > 0 else ""
        stages.append(
            f"{unfix_line}fix 3 all ttm {seed_base+3} 3.5 1.0 1.0 1.0 0.0 100.0 2 2 2 set {Te}\n"
            f"run {nsteps}\n"
        )
    return header + "\n".join(stages)


def run_case(data_path, schedule, label, seed_base, use_correction):
    import subprocess
    in_path = RUN_DIR / f"gdfeco_{label}.in"
    log_path = RUN_DIR / f"gdfeco_{label}.log"
    in_path.write_text(make_input(data_path, schedule, seed_base, use_correction))
    result = subprocess.run([str(gfc.LMP_EXE), "-in", str(in_path)], cwd=str(RUN_DIR),
                             capture_output=True, text=True)
    log_path.write_text(result.stdout + "\n=== STDERR ===\n" + result.stderr)
    if result.returncode != 0:
        raise RuntimeError(f"LAMMPS failed for {label}, see {log_path}\n{result.stdout[-2000:]}")
    return gfc.parse_thermo(result.stdout)


def wilson_interval(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0, 0.0
    p = k / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))) / denom
    return p, max(0.0, center - half), min(1.0, center + half)


def fit_tau(steps, m):
    sign0 = np.sign(m[0]) if m[0] != 0 else 1.0
    t = np.array(steps) * DT
    absm = np.abs(m)
    cutoff_idx = len(m)
    for i in range(1, len(m)):
        if np.sign(m[i]) != sign0 and m[i] != 0:
            cutoff_idx = i
            break
    tt, aa = t[:cutoff_idx], absm[:cutoff_idx]
    mask = aa > 1e-3
    tt, aa = tt[mask], aa[mask]
    if len(tt) < 4:
        return None, None
    y = np.log(aa)
    A = np.vstack([tt, np.ones_like(tt)]).T
    slope, intercept = np.linalg.lstsq(A, y, rcond=None)[0]
    if slope >= 0:
        return None, None
    tau = -1.0 / slope
    y_pred = A @ np.array([slope, intercept])
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - y.mean()) ** 2)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
    return tau, r2


def main():
    data_path = RUN_DIR / "gdfeco.data"
    n_atoms, n_gd = gfc.build_data_file(data_path)
    print(f"Box: {n_atoms} atoms ({n_gd} Gd, {n_atoms - n_gd} Fe)")
    print(f"mu_ref = {MU_REF} (Fe unscaled, Gd scaled by {MU_REF/gfc.MOM_GD:.4f})\n")

    schedule = make_schedule(PEAK_TE, DURATION_MULT)
    results = {}

    for use_corr in [False, True]:
        label_key = "corrected" if use_corr else "baseline"
        print(f"=== {label_key} ===")
        n_switched = 0
        tau_fe_list, tau_gd_list = [], []
        for rep in range(N_REPLICAS):
            seed_base = 1200000 + rep * 467 + (500000 if use_corr else 0)
            key = f"momcorr_{label_key}_r{rep}"
            rows = run_case(data_path, schedule, key, seed_base, use_corr)
            switched, mfeF, mgdF = gfc.classify_switching(rows)
            n_switched += int(switched)

            peak_stage_steps = int(1000 * DURATION_MULT)
            peak_rows = [r for r in rows if r[0] <= peak_stage_steps]
            steps = [r[0] for r in peak_rows]
            mfe = [r[1] for r in peak_rows]
            mgd = [r[2] for r in peak_rows]
            tau_fe, r2_fe = fit_tau(steps, mfe)
            tau_gd, r2_gd = fit_tau(steps, mgd)
            if tau_fe is not None and r2_fe > 0.7:
                tau_fe_list.append(tau_fe)
            if tau_gd is not None and r2_gd > 0.7:
                tau_gd_list.append(tau_gd)

        p, lo, hi = wilson_interval(n_switched, N_REPLICAS)
        tau_fe_arr = np.array(tau_fe_list)
        tau_gd_arr = np.array(tau_gd_list)
        results[label_key] = dict(p=p, lo=lo, hi=hi, k=n_switched, n=N_REPLICAS,
                                    tau_fe=tau_fe_arr, tau_gd=tau_gd_arr)
        print(f"  P(switch) = {p:.2f} [{lo:.2f},{hi:.2f}] ({n_switched}/{N_REPLICAS})")
        print(f"  tau_Fe = {tau_fe_arr.mean():.4f}+/-{tau_fe_arr.std():.4f} ps (n={len(tau_fe_arr)})")
        print(f"  tau_Gd = {tau_gd_arr.mean():.4f}+/-{tau_gd_arr.std():.4f} ps (n={len(tau_gd_arr)})")
        ratio = tau_gd_arr.mean() / tau_fe_arr.mean() if len(tau_fe_arr) and len(tau_gd_arr) else float("nan")
        print(f"  tau_Gd/tau_Fe = {ratio:.3f}  (mu_Gd/mu_Fe prediction = {gfc.MOM_GD/gfc.MOM_FE:.3f})\n")

    # summary figure
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    labels = ["baseline\n(no correction)", "corrected\n(moment/scale/spin)"]
    ps = [results["baseline"]["p"], results["corrected"]["p"]]
    los = [results["baseline"]["p"] - results["baseline"]["lo"],
           results["corrected"]["p"] - results["corrected"]["lo"]]
    his = [results["baseline"]["hi"] - results["baseline"]["p"],
           results["corrected"]["hi"] - results["corrected"]["p"]]
    axes[0].bar(labels, ps, yerr=[los, his], capsize=6, color=["tab:gray", "tab:green"])
    axes[0].set_ylabel("switching probability")
    axes[0].set_title("Switching probability: baseline vs. moment-corrected")
    axes[0].set_ylim(0, 1)
    axes[0].grid(alpha=0.3, axis="y")

    x = np.arange(2)
    w = 0.35
    fe_means = [results["baseline"]["tau_fe"].mean(), results["corrected"]["tau_fe"].mean()]
    gd_means = [results["baseline"]["tau_gd"].mean(), results["corrected"]["tau_gd"].mean()]
    fe_std = [results["baseline"]["tau_fe"].std(), results["corrected"]["tau_fe"].std()]
    gd_std = [results["baseline"]["tau_gd"].std(), results["corrected"]["tau_gd"].std()]
    axes[1].bar(x - w/2, fe_means, w, yerr=fe_std, label="Fe", color="tab:orange", capsize=4)
    axes[1].bar(x + w/2, gd_means, w, yerr=gd_std, label="Gd", color="tab:purple", capsize=4)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(["baseline", "corrected"])
    axes[1].set_ylabel(r"fitted $\tau$ [ps]")
    axes[1].set_title(r"$\tau_{Fe}$ vs $\tau_{Gd}$: baseline vs. moment-corrected"
                       "\n(correct physics: Fe should be faster, i.e. smaller $\\tau$)")
    axes[1].legend()
    axes[1].grid(alpha=0.3, axis="y")

    fig.suptitle("Sub-topic A validation: effect of the moment-dependent (1/mu_i) "
                 "correction fix\n(T_e=1400K, duration_mult=2.0 -- STRATEGY.md 9.64)")
    fig.tight_layout()
    png_path = HERE / "gdfeco_moment_correction_validate_plot.png"
    fig.savefig(png_path, dpi=150)
    print(f"Saved {png_path}")
    print("\nAll done.")


if __name__ == "__main__":
    main()
