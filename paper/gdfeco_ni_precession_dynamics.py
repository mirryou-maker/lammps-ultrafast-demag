"""Review2 response (DH-1, DH-5, JW-1): single-species Ni (not Fe) continuous
demag -> remag -> explicit, field-driven collective precession, in one
trajectory, with the field geometry and magnitude stated explicitly.

Ni parameters (fcc, a=3.524 A, r1=2.4921 A):
  mu_Ni = 0.606 muB (bulk experimental value)
  J1 mean-field-calibrated to the experimental Curie temperature (627 K),
    using the same classical mean-field relation and the ~0.7x
    (actual/mean-field) correction factor empirically found for our bcc-Fe
    calibration (kB*Tc_MF = z*J1/3, z=12 for fcc; Tc_MF_target = 627/0.7 K)
    -- NOTE: this correction factor was validated on bcc (z=8); its transfer
    to fcc (z=12) is a first-pass estimate, not independently re-validated
    here. Flagged for the paper as a stated approximation.
  Radial shape (J2, J3): same universal (x1, J2) = (0.6458, 0.4050) as the
    fcc GdFeCo re-derivation (these two numbers are lattice-constant
    independent -- only J3 = r1/sqrt(x1) scales with the lattice), giving
    J3 = 2.4921/sqrt(0.6458) = 3.101 A for Ni's r1.
  Anisotropy: illustrative uniaxial K along z (Ni's real anisotropy is weak
    and cubic; not attempting a literature-accurate anisotropy here, same
    qualitative-demo scope as the original Fe benchmark).

Protocol: (i) pulse Te0=1500K -> 750K -> 300K (demag + remag, as before);
(ii) hold at 300K to let remag settle; (iii) apply an explicit transverse
Zeeman field (Bx, stated below) for a fixed duration to tilt the
magnetization away from the easy axis; (iv) remove the field and track the
free precession/ringdown about the anisotropy axis under the ambient 300K
bath -- this is the "field geometry and magnitude" both reviewers asked us
to state explicitly.
"""
import re
import subprocess
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import gdfeco_switching as gfc

HERE = Path(__file__).resolve().parent
DT = 0.0002
ALPHA = 0.01

# --- Ni parameters ---
MU_NI = 0.606
A_NI = 3.524
R1_NI = A_NI / (2 ** 0.5)
X1, J2_UNIV = 0.6458, 0.4050
J3_NI = R1_NI / (X1 ** 0.5)
TC_TARGET, MFT_CORRECTION, Z_FCC = 627.0, 0.7, 12
KB_EV = 8.617333e-5
J1_NI = KB_EV * (TC_TARGET / MFT_CORRECTION) * 3.0 / Z_FCC
ANISO_K_NI = 5.0384e-5  # illustrative, same order as the Fe demo (see docstring)

TILT_BX = 5.0     # Tesla-equivalent (LAMMPS SPIN zeeman convention), along +x
TILT_STEPS = 2000  # 0.4 ps field-on duration


def build_input(data_path, seed_base):
    header = f"""units metal
dimension 3
boundary p p p
atom_style spin
atom_modify map array

read_data {data_path}

pair_style spin/exchange {gfc.CUTOFF}
pair_coeff 1 1 exchange {gfc.CUTOFF} {J1_NI} {J2_UNIV} {J3_NI}
pair_coeff 1 2 exchange {gfc.CUTOFF} {J1_NI} {J2_UNIV} {J3_NI}
pair_coeff 2 2 exchange {gfc.CUTOFF} {J1_NI} {J2_UNIV} {J3_NI}

fix 1 all precession/spin anisotropy {ANISO_K_NI} 0.0 0.0 1.0
fix 2 all nve/spin lattice frozen
timestep {DT}

fix 4 all langevin/spin/ttm {ALPHA} {seed_base+1} 3

compute mag all spin
variable magx equal c_mag[1]
variable magy equal c_mag[2]
variable magz equal c_mag[3]
variable magnorm equal c_mag[4]

thermo_style custom step v_magx v_magy v_magz v_magnorm
thermo 100
"""
    # stage 1: precession/anisotropy only (no transverse field, defined in
    # the header above) during the thermal pulse + remag hold
    stages = [(1500.0, 1000), (750.0, 1000), (300.0, 2000), (300.0, 20000)]
    parts = []
    for i, (Te, nsteps) in enumerate(stages):
        unfix = "unfix 3\n" if i > 0 else ""
        parts.append(f"{unfix}fix 3 all ttm {seed_base+3} 3.5 1.0 1.0 1.0 0.0 100.0 2 2 2 set {Te}\n"
                     f"run {nsteps}\n")
    # stage 2: apply explicit transverse field (Bx) for TILT_STEPS, still
    # thermostatted at 300K, then remove field and continue free precession
    # re-declaring fix 1 (precession) after fix 4 (langevin) already exists
    # would place it AFTER fix 4 in the fix-creation order, violating
    # "langevin/spin must come after all other spin fixes" -- so fix 4 must
    # be unfixed and redeclared last every time fix 1 changes.
    parts.append(
        f"unfix 1\n"
        f"fix 1 all precession/spin zeeman {TILT_BX} 1.0 0.0 0.0 anisotropy {ANISO_K_NI} 0.0 0.0 1.0\n"
        f"unfix 4\n"
        f"fix 4 all langevin/spin/ttm {ALPHA} {seed_base+1} 3\n"
        f"run {TILT_STEPS}\n"
        f"unfix 1\n"
        f"fix 1 all precession/spin anisotropy {ANISO_K_NI} 0.0 0.0 1.0\n"
        f"unfix 4\n"
        f"fix 4 all langevin/spin/ttm {ALPHA} {seed_base+1} 3\n"
        f"run 400000\n"  # 80 ps free precession/ringdown under the 300K bath
    )
    return header + "\n".join(parts)


def parse(stdout):
    rows, on = [], False
    for line in stdout.splitlines():
        if re.match(r"\s*Step\s+v_magx\s+v_magy\s+v_magz\s+v_magnorm", line):
            on = True
            continue
        if on:
            p = line.split()
            if len(p) == 5 and re.match(r"^-?\d+$", p[0]):
                rows.append([float(v) for v in p])
            elif p and p[0] == "Loop":
                on = False
    return rows


def main():
    gfc.RUN_DIR.mkdir(exist_ok=True)
    gfc.N_SIDE = 6
    gfc.GD_FRACTION = 0.0
    gfc.J1_FEFE = J1_NI
    seed = 96_000_001
    data_path = gfc.RUN_DIR / "ni_precession.data"
    gfc.build_data_file(data_path, seed=seed + 7)
    in_text = build_input(data_path, seed)
    label = "ni_precession_dynamics"
    (gfc.RUN_DIR / f"gdfeco_{label}.in").write_text(in_text)
    r = subprocess.run([str(gfc.LMP_EXE), "-in", str(gfc.RUN_DIR / f"gdfeco_{label}.in")],
                        cwd=str(gfc.RUN_DIR), capture_output=True, text=True)
    (gfc.RUN_DIR / f"gdfeco_{label}.log").write_text(r.stdout[-2_000_000:] + "\n=== STDERR ===\n" + r.stderr)
    if r.returncode != 0:
        raise RuntimeError(r.stdout[-2000:])
    rows = parse(r.stdout)
    d = np.array(rows)
    t_ps = d[:, 0] * DT
    mx, my, mz, mn = d[:, 1], d[:, 2], d[:, 3], d[:, 4]
    np.savetxt(HERE / "ni_precession_dynamics.csv",
               np.column_stack([t_ps, mx, my, mz, mn]), delimiter=",",
               header="time_ps,magx,magy,magz,magnorm", comments="")
    print(f"J1_Ni={J1_NI:.5f} eV, J3_Ni={J3_NI:.4f} A (mean-field calibrated to Tc={TC_TARGET}K)")
    print(f"saved ni_precession_dynamics.csv (n={len(rows)} rows)")

    tilt_start_ps = (1000 + 1000 + 2000) * DT
    tilt_end_ps = tilt_start_ps + TILT_STEPS * DT

    fig, axes = plt.subplots(3, 1, figsize=(10, 10.5))
    early = t_ps <= 5.0
    axes[0].plot(t_ps[early], mz[early], color="tab:blue", label="$m_z$")
    axes[0].plot(t_ps[early], mn[early], color="tab:gray", ls="--", label="$|m|$")
    axes[0].axvspan(0, 0.2, color="tab:red", alpha=0.12, label="pulse")
    axes[0].axvspan(0.2, 1.0, color="tab:green", alpha=0.12, label="remag")
    axes[0].set_xlabel("time (ps)"); axes[0].set_ylabel("magnetization")
    axes[0].text(-0.08, 1.05, "(a)", transform=axes[0].transAxes, fontsize=15, fontweight="bold")
    axes[0].legend(fontsize=8, ncol=2)

    tilt_window = (t_ps >= tilt_start_ps - 0.5) & (t_ps <= tilt_end_ps + 10)
    axes[1].plot(t_ps[tilt_window], mx[tilt_window], color="tab:orange", label="$m_x$")
    axes[1].plot(t_ps[tilt_window], my[tilt_window], color="tab:purple", label="$m_y$")
    axes[1].plot(t_ps[tilt_window], mz[tilt_window], color="tab:blue", label="$m_z$")
    axes[1].axvspan(tilt_start_ps, tilt_end_ps, color="gold", alpha=0.3,
                     label=f"$B_x$={TILT_BX:g} T on")
    axes[1].set_xlabel("time (ps)"); axes[1].set_ylabel("magnetization")
    axes[1].text(-0.08, 1.05, "(b)", transform=axes[1].transAxes, fontsize=15, fontweight="bold")
    axes[1].legend(fontsize=8, ncol=2)

    axes[2].plot(t_ps[t_ps >= tilt_end_ps], mx[t_ps >= tilt_end_ps], color="tab:orange", lw=0.8, label="$m_x$")
    axes[2].plot(t_ps[t_ps >= tilt_end_ps], my[t_ps >= tilt_end_ps], color="tab:purple", lw=0.8, label="$m_y$")
    axes[2].set_xlabel("time (ps)"); axes[2].set_ylabel("magnetization (free precession)")
    axes[2].text(-0.08, 1.05, "(c)", transform=axes[2].transAxes, fontsize=15, fontweight="bold")
    axes[2].legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(HERE / "fig_ni_precession_dynamics.png", dpi=200)
    print("saved fig_ni_precession_dynamics.png")


if __name__ == "__main__":
    main()
