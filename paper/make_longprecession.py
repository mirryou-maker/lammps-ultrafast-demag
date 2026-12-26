"""C5 (collaborator comment 5): long-timescale precession of an
exchange-coupled ferromagnet.

Small bcc-Fe block (128 spins, spin-only), magnetization tilted 20 deg from
the uniaxial easy axis, weak damping (alpha = 0.01 via a T=0 Langevin fix),
propagated to 1 ns. The uniform (Kittel) mode of the aligned block precesses
about the easy axis at the anisotropy-driven frequency; exchange drops out
of the uniform mode. LAMMPS convention: omega = (2K/hbar) * cos(theta).
Validates that the framework keeps a clean, correctly-damped precession
signal over ~24 periods at the ns scale (23.9; theta(t)-following
references, see theta_following_analysis). Re-analysis only:
  python make_longprecession.py --from-csv
"""
import math
import re
import subprocess
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
RUN = HERE / "threetemp_runs"
RUN.mkdir(exist_ok=True)
DT = 0.0002
NSTEP = 5_000_000          # 1 ns
K_ANISO = 5.0384e-5        # eV/atom (same value as the GdFeCo model)
ALPHA = 0.01
TILT = 20.0                # deg
HBAR = 6.582119569e-4      # eV.ps

sx, sz = math.sin(math.radians(TILT)), math.cos(math.radians(TILT))
SCRIPT = f"""units metal
atom_style spin
atom_modify map array
boundary p p p
lattice bcc 2.8665
region box block 0 4 0 4 0 4
create_box 1 box
create_atoms 1 box
mass 1 55.845
set group all spin 2.2 {sx:.6f} 0.0 {sz:.6f}
pair_style spin/exchange 3.4
pair_coeff * * exchange 3.4 0.02726 0.2171 1.841
fix 1 all precession/spin anisotropy {K_ANISO} 0.0 0.0 1.0
fix 2 all nve/spin lattice frozen
fix 3 all langevin/spin 0.0 {ALPHA} 88771
timestep {DT}
compute s all spin
variable mx equal c_s[1]
variable my equal c_s[2]
variable mz equal c_s[3]
thermo_style custom step v_mx v_my v_mz
thermo 500
run {NSTEP}
"""


def main():
    import gdfeco_switching as gfc   # needs the LAMMPS binary; not needed for --from-csv
    (RUN / "longprec.in").write_text(SCRIPT)
    r = subprocess.run([str(gfc.LMP_EXE), "-in", "longprec.in"], cwd=str(RUN),
                       capture_output=True, text=True)
    # NOTE: keep the FULL stdout in the log this time (not r.stdout[-200000:])
    # -- a previous truncated version of this log cost us the ability to
    # redo this fit later without rerunning LAMMPS. Also save the parsed
    # (t, mx, my, mz) series to CSV so future figure edits never need a rerun.
    (RUN / "longprec.log").write_text(r.stdout + "\n=== STDERR ===\n" + r.stderr)
    if r.returncode != 0:
        raise RuntimeError(r.stdout[-2000:])

    rows, on = [], False
    for line in r.stdout.splitlines():
        if re.match(r"\s*Step\s+v_mx", line):
            on = True
            continue
        if on:
            p = line.split()
            if len(p) == 4 and re.match(r"^-?\d+$", p[0]):
                rows.append([float(v) for v in p])
            elif p and p[0] == "Loop":
                on = False
    d = np.array(rows)
    np.savetxt(HERE / "longprecession.csv", d, delimiter=",",
               header="step,mx,my,mz", comments="")
    analyse_and_plot(d)


def theta_following_analysis(d):
    """Compare the trajectory with analytic uniaxial-LLG references that
    follow the instantaneous angle theta(t) (2026-12-26 correction).

    The earlier analysis (kept in paper/old/make_longprecession_backup_2026-12-26.py)
    fixed both references at the initial angle (cos theta0 from the first 20 rows,
    exponential m_perp envelope at alpha*omega(theta0)), while theta relaxes from
    20 to 4.5 deg in 1 ns; that gave 3.1e-2 / 2.8e-2. Here:
     (1) phase: phi(t)=unwrap(atan2(my,mx)) vs int_0^t (2K/hbar) cos theta(t') dt'/(1+alpha^2);
     (2) damping: the uniaxial LLG solution is tan theta(t) = tan theta0 exp(-lambda w0 t),
         lambda = alpha/(1+alpha^2), w0 = 2K/hbar; the fitted slope of ln tan theta is
         compared with lambda*w0.
    Returns a dict with the numbers and the analytic envelope sin theta(t)."""
    tps = d[:, 0] * DT                       # ps
    mx, my, mz = d[:, 1], d[:, 2], d[:, 3]
    m = np.sqrt(mx**2 + my**2 + mz**2)
    cz = mz / m
    w0 = 2 * K_ANISO / HBAR
    lam = ALPHA / (1 + ALPHA**2)
    phi = np.abs(np.unwrap(np.arctan2(my, mx)))
    phi_ref = np.concatenate([[0.0], np.cumsum(0.5 * (cz[1:] + cz[:-1]) * np.diff(tps))]) \
        * w0 / (1 + ALPHA**2)
    phase_err = abs(phi[-1] - phi_ref[-1]) / phi_ref[-1]
    y = np.log(np.hypot(mx, my) / mz)
    slope = -np.polyfit(tps, y, 1)[0]
    decay_err = abs(slope - lam * w0) / (lam * w0)
    tan0 = math.tan(math.acos(cz[0]))
    tan_t = tan0 * np.exp(-lam * w0 * tps)
    env = m[0] * tan_t / np.sqrt(1 + tan_t**2)   # analytic m_perp = |m| sin theta(t)
    return dict(tps=tps, theta0=math.degrees(math.acos(cz[0])),
                theta_end=math.degrees(math.acos(cz[-1])),
                phi=phi[-1], phi_ref=phi_ref[-1], periods=phi[-1] / (2 * math.pi),
                phase_err=phase_err, slope=slope, slope_ref=lam * w0,
                decay_err=decay_err, env=env)


def analyse_and_plot(d):
    a = theta_following_analysis(d)
    t = a["tps"] / 1000.0  # ns
    mx, mz = d[:, 1], d[:, 3]
    print(f"C5 theta: {a['theta0']:.2f} -> {a['theta_end']:.2f} deg over {a['tps'][-1]:.0f} ps")
    print(f"C5 precession phase: measured {a['phi']:.4f} rad, theta(t)-following reference "
          f"{a['phi_ref']:.4f} rad (rel err {a['phase_err']:.2e}, {a['periods']:.1f} periods)")
    print(f"C5 damping: slope of ln tan(theta) = {a['slope']:.6f} /ps, exact uniaxial LLG "
          f"lambda*w0 = {a['slope_ref']:.6f} /ps (rel err {a['decay_err']:.2e})")
    env_dev = np.abs(np.hypot(d[:, 1], d[:, 2]) - a["env"]).max()
    print(f"C5 envelope: max |m_perp - |m| sin theta_LLG(t)| = {env_dev:.2e}")

    fig, axes = plt.subplots(2, 1, figsize=(10, 7.5), sharex=True)
    axes[0].plot(t, mx, lw=0.6)
    env = a["env"]
    axes[0].plot(t, env, "--", color="tab:red", lw=1.8, label="LLG envelope")
    axes[0].plot(t, -env, "--", color="tab:red", lw=1.8)
    axes[0].set_ylabel("$m_x$", fontsize=15)
    axes[0].legend(fontsize=12)
    axes[0].set_title(
        f"128-spin bcc Fe, 1 ns precession ({a['periods']:.1f} periods): phase err "
        f"{a['phase_err']:.1e}, $\\tan\\theta$ decay err {a['decay_err']:.1e}", fontsize=14)
    axes[1].plot(t, mz, lw=1)
    axes[1].set_ylabel("$m_z$", fontsize=15)
    axes[1].set_xlabel("time (ns)", fontsize=15)
    for ax in axes:
        ax.tick_params(labelsize=12)
    fig.tight_layout()
    fig.savefig(HERE / "figure" / "fig_longprecession.png", dpi=200)
    print("saved figure/fig_longprecession.png")


if __name__ == "__main__":
    import sys
    if "--from-csv" in sys.argv:   # re-analyse the stored trajectory, no LAMMPS rerun
        analyse_and_plot(np.loadtxt(HERE / "longprecession.csv", delimiter=",", skiprows=1))
    else:
        main()
