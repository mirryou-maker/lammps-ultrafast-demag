"""Single-species (Fe) continuous demag -> remag -> long-timescale precession
demonstration, requested by co-authors (D.-H. Kim, J. Kim) as a prerequisite
sanity check before the two-sublattice GdFeCo AOS benchmark: does the
corrected LAMMPS SPIN framework reproduce, in one continuous trajectory,
(i) sub-ps ultrafast demagnetization under a laser-like Te pulse,
(ii) ps-scale remagnetization as the electron bath recools to 300K, and
(iii) the expected long-timescale (ns) precessional ringdown once the
system re-equilibrates?

Reuses the validated fcc exchange parameterization (gdfeco_switching.py,
GD_FRACTION=0 -> pure Fe) rather than the bcc single-spin toy model of
make_longprecession.py, so the SAME exchange/thermostat code path used for
the GdFeCo production runs is exercised here (moment correction is a no-op
for a single species: mu_ref = mu_Fe).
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
DT = 0.0002  # ps
ALPHA = 0.01  # literature-consistent weak damping


def build_input(data_path, seed_base):
    header = f"""units metal
dimension 3
boundary p p p
atom_style spin
atom_modify map array

read_data {data_path}

pair_style spin/exchange {gfc.CUTOFF}
pair_coeff 1 1 exchange {gfc.CUTOFF} {gfc.J1_FEFE} {gfc.J2_COMMON} {gfc.J3_COMMON}
pair_coeff 1 2 exchange {gfc.CUTOFF} {gfc.J1_FEFE} {gfc.J2_COMMON} {gfc.J3_COMMON}
pair_coeff 2 2 exchange {gfc.CUTOFF} {gfc.J1_FEFE} {gfc.J2_COMMON} {gfc.J3_COMMON}

fix 1 all precession/spin anisotropy {gfc.ANISO_K} 0.0 0.0 1.0
fix 2 all nve/spin lattice frozen

timestep {DT}

fix 4 all langevin/spin/ttm {ALPHA} {seed_base+1} 3

compute mag all spin
variable magz equal c_mag[3]
variable magnorm equal c_mag[4]

thermo_style custom step v_magz v_magnorm
thermo 200
"""
    stages = [
        # pulse: Te0=1500K -> 750K -> 300K (same shape as the Fe live-lattice
        # benchmark), then a long isothermal 300K segment to resolve
        # remagnetization followed by the residual precessional ringdown
        (1500.0, 1000),
        (750.0, 1000),
        (300.0, 2000),
        (300.0, 4_000_000),  # 0.8 ns at 300K: remag + long-timescale tail
    ]
    parts = []
    for i, (Te, nsteps) in enumerate(stages):
        unfix = "unfix 3\n" if i > 0 else ""
        parts.append(f"{unfix}fix 3 all ttm {seed_base+3} 3.5 1.0 1.0 1.0 0.0 100.0 2 2 2 set {Te}\n"
                     f"run {nsteps}\n")
    return header + "\n".join(parts)


def parse(stdout):
    rows, on = [], False
    for line in stdout.splitlines():
        if re.match(r"\s*Step\s+v_magz\s+v_magnorm", line):
            on = True
            continue
        if on:
            p = line.split()
            if len(p) == 3 and re.match(r"^-?\d+$", p[0]):
                rows.append((int(p[0]), float(p[1]), float(p[2])))
            elif p and p[0] == "Loop":
                on = False
    return rows


def main():
    gfc.RUN_DIR.mkdir(exist_ok=True)
    gfc.N_SIDE = 6           # 4*6^3 = 864 Fe atoms
    gfc.GD_FRACTION = 0.0    # pure Fe
    gfc.J1_FEFE = 0.028087
    gfc.ALPHA_FE = gfc.ALPHA_GD = ALPHA
    seed = 90_000_001
    data_path = gfc.RUN_DIR / "single_fe.data"
    gfc.build_data_file(data_path, seed=seed + 7)
    in_text = build_input(data_path, seed)
    label = "single_fe_dynamics"
    (gfc.RUN_DIR / f"gdfeco_{label}.in").write_text(in_text)
    r = subprocess.run([str(gfc.LMP_EXE), "-in", str(gfc.RUN_DIR / f"gdfeco_{label}.in")],
                        cwd=str(gfc.RUN_DIR), capture_output=True, text=True)
    (gfc.RUN_DIR / f"gdfeco_{label}.log").write_text(r.stdout[-2_000_000:] + "\n=== STDERR ===\n" + r.stderr)
    if r.returncode != 0:
        raise RuntimeError(r.stdout[-2000:])
    rows = parse(r.stdout)
    d = np.array(rows)
    t_ps = d[:, 0] * DT
    mz = d[:, 1]
    mnorm = d[:, 2]
    np.savetxt(HERE / "single_fe_dynamics.csv", np.column_stack([t_ps, mz, mnorm]),
               delimiter=",", header="time_ps,magz,magnorm", comments="")

    fig, axes = plt.subplots(2, 1, figsize=(10, 7.5))
    early = t_ps <= 5.0
    axes[0].plot(t_ps[early], mz[early], lw=1.2, color="tab:blue")
    axes[0].axvspan(0, 0.2, color="tab:red", alpha=0.12, label="pulse (ultrafast demag)")
    axes[0].axvspan(0.2, 1.0, color="tab:green", alpha=0.12, label="remagnetization")
    axes[0].set_xlabel("time (ps)")
    axes[0].set_ylabel("$m_z$")
    axes[0].text(-0.08, 1.05, "(a)", transform=axes[0].transAxes, fontsize=15, fontweight="bold")
    axes[0].legend(fontsize=9)

    axes[1].plot(t_ps / 1000.0, mz, lw=0.5, color="tab:blue")
    axes[1].set_xlabel("time (ns)")
    axes[1].set_ylabel("$m_z$")
    axes[1].text(-0.08, 1.05, "(b)", transform=axes[1].transAxes, fontsize=15, fontweight="bold")
    fig.tight_layout()
    # Quick-look only. The manuscript figure is figure/fig_single_fe_dynamics.png,
    # made by gdfeco_merge_fig2_precession.py from single_fe_dynamics.csv. Writing the
    # old name here would shadow it in pdflatex (paper/ root is searched first).
    fig.savefig(HERE / "quicklook_single_fe_dynamics.png", dpi=200)
    print(f"saved single_fe_dynamics.csv, quicklook_single_fe_dynamics.png "
          f"(n={len(rows)} rows, final mz={mz[-1]:.3f}, final |m|={mnorm[-1]:.3f})")


if __name__ == "__main__":
    main()
