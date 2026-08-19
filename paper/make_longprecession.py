"""C5 (collaborator comment 5): long-timescale precession of an
exchange-coupled ferromagnet.

Small bcc-Fe block (128 spins, spin-only), magnetization tilted 20 deg from
the uniaxial easy axis, weak damping (alpha = 0.01 via a T=0 Langevin fix),
propagated to 1 ns. The uniform (Kittel) mode of the aligned block precesses
about the easy axis at the anisotropy-driven frequency; exchange drops out
of the uniform mode. LAMMPS convention: omega = (2K/hbar) * cos(theta).
Validates that the framework keeps a clean, correctly-damped precession
signal over ~25 periods at the ns scale.
"""
import math
import re
import subprocess
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import gdfeco_switching as gfc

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
    t = d[:, 0] * DT / 1000.0  # ns
    mx, my, mz = d[:, 1], d[:, 2], d[:, 3]
    mperp = np.hypot(mx, my)

    # frequency via zero crossings of mx over the first half
    half = t < 0.5
    zc = np.where(np.diff(np.sign(mx[half])))[0]
    tps = t * 1000
    w_meas = math.pi * (len(zc) - 1) / (tps[zc[-1]] - tps[zc[0]])
    w_ref = 2 * K_ANISO / HBAR * np.mean(mz[:20])   # cos(theta) correction
    # damping envelope of m_perp
    sel = mperp > 0.02
    rate = -np.polyfit(tps[sel], np.log(mperp[sel]), 1)[0]
    rate_ref = ALPHA * w_ref / (1 + ALPHA ** 2)
    print(f"C5 precession: omega = {w_meas:.5f} rad/ps, Kittel/LLG ref "
          f"{w_ref:.5f} (rel err {abs(w_meas-w_ref)/w_ref:.2e})")
    print(f"C5 damping: rate = {rate:.5f} /ps, ref {rate_ref:.5f} "
          f"(rel err {abs(rate-rate_ref)/rate_ref:.2e})")

    fig, axes = plt.subplots(2, 1, figsize=(10, 7.5), sharex=True)
    axes[0].plot(t, mx, lw=0.6)
    env = mperp[0] * np.exp(-rate_ref * tps)
    axes[0].plot(t, env, "--", color="tab:red", lw=1.8, label="LLG envelope")
    axes[0].plot(t, -env, "--", color="tab:red", lw=1.8)
    axes[0].set_ylabel("$m_x$", fontsize=15)
    axes[0].legend(fontsize=12)
    axes[0].set_title(
        f"128-spin bcc Fe, 1 ns precession: $\\omega$ err "
        f"{abs(w_meas-w_ref)/w_ref:.1e}, damping err "
        f"{abs(rate-rate_ref)/rate_ref:.1e}", fontsize=14)
    axes[1].plot(t, mz, lw=1)
    axes[1].set_ylabel("$m_z$", fontsize=15)
    axes[1].set_xlabel("time (ns)", fontsize=15)
    for ax in axes:
        ax.tick_params(labelsize=12)
    fig.tight_layout()
    fig.savefig(HERE / "fig_longprecession.png", dpi=200)
    print("saved fig_longprecession.png")


if __name__ == "__main__":
    main()
