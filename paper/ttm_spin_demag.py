"""Ultrafast demagnetization demo (STRATEGY.md section 9.26.7 -- final,
validated version): fix_ttm + fix langevin/spin/ttm coupling, bcc-Fe spin
lattice, "no pulse" control vs "laser pulse just absorbed" case, WITH
lattice mechanics enabled ("lattice moving").

WHY THIS VERSION LOOKS DIFFERENT FROM EARLIER ONES (STRATEGY.md 9.26.4-9.26.7):
Earlier versions of this demo used `pair_style spin/exchange` ALONE (no base
interatomic potential) and ran with "lattice moving", which produced a
severe, unphysical lattice-temperature runaway. A 5-step ablation traced
this to the missing EAM potential -- `pair_style spin/exchange` was never
meant to be the SOLE force field holding the crystal together; it is meant
to sit on top of a real interatomic potential (as in every official LAMMPS
SPIN example). Fetching examples/SPIN/iron/in.spin.iron confirmed this: the
official recipe uses `pair_style hybrid/overlay eam/alloy spin/exchange`
with Fe_Mishin2006.eam.alloy providing lattice cohesion, plus a DIFFERENT,
literature-validated exchange parameter set (cutoff 3.4, J1=0.02726,
J2=0.2171, J3=1.841, offset yes) instead of the ad hoc numbers used earlier.
Reproducing that recipe (with the MANYBODY package's eam/alloy enabled) gave
PERFECT energy conservation with "lattice moving" -- confirmed both with the
official example verbatim and with our own smaller box. This version uses
that corrected setup throughout, so lattice mechanics (LAMMPS's genuine
differentiator over VAMPIRE, which has no lattice dynamics at all) can
finally be trusted.

INITIAL SPIN STATE (per user request, STRATEGY.md 9.26.7): instead of an
artificial T=0 fully-aligned spin state, the system is pre-equilibrated at
T=4.2K (lattice AND spin bath together, via `fix langevin/spin`) starting
from full alignment, for 4000 steps, before the production (control/pulse)
comparison begins. This is a much more physically realistic "before the
laser pulse" reference state (a real ferromagnet at liquid-helium
temperature is very close to, but not exactly, fully ordered) than either
T=0 alignment or a fully randomized paramagnetic-like state.

HOW THE "PULSE" CASE REPRESENTS LASER HEATING: same simplified
initial-condition trick as the VAMPIRE literature (Ostler et al. 2012,
Nat. Commun. 3, 666): the electron temperature grid (`fix ttm ... set <Te>`)
is assumed to already be thermalized to Te at t=0 (electrons equilibrate
in ~10s of fs, much faster than the ps-scale lattice/spin response), while
the lattice/spin system is still at its pre-pulse temperature (4.2K). The
"control" case sets Te = 4.2K too (matching, i.e. no pulse / true
equilibrium); the "pulse" case sets Te = 1500K.
"""

import re
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
# LAMMPS executable: set the LMP_EXE environment variable to the full path of
# your patched lmp binary, or make sure `lmp` is on PATH.
import os, shutil
LMP_EXE = Path(os.environ.get("LMP_EXE") or shutil.which("lmp") or "lmp")
if not (LMP_EXE.is_file() or shutil.which(str(LMP_EXE))):
    raise SystemExit(
        "LAMMPS executable not found. Set the LMP_EXE environment variable to "
        "your lmp binary (built with the fixes from this repo), or add it to PATH."
    )
RUN_DIR = HERE / "ttm_spin_demag"
RUN_DIR.mkdir(exist_ok=True)
EAM_FILE = HERE / "Fe_Mishin2006.eam.alloy"

DT = 0.0002       # ps
T_PRE_PULSE = 4.2  # K -- pre-pulse equilibrium temperature (lattice + spin bath)
N_EQUIL = 4000
N_PROD = 4000


def make_input(Te, label):
    return f"""units metal
dimension 3
boundary p p p
atom_style spin
atom_modify map array

lattice bcc 2.8665
region box block 0 6 0 6 0 6
create_box 1 box
create_atoms 1 box

mass 1 55.845

set group all spin 2.2 0.0 0.0 1.0

# official LAMMPS SPIN bcc-iron recipe (examples/SPIN/iron/in.spin.iron):
# EAM provides lattice cohesion, spin/exchange adds the magnetic coupling
# on top -- spin/exchange alone (no EAM) was the root cause of the earlier
# lattice-temperature runaway (STRATEGY.md 9.26.4/9.26.6).
pair_style hybrid/overlay eam/alloy spin/exchange 3.5
pair_coeff * * eam/alloy {EAM_FILE} Fe
pair_coeff * * spin/exchange exchange 3.4 0.02726 0.2171 1.841 offset yes

fix 1 all precession/spin zeeman 0.001 0.0 0.0 1.0
fix 2 all nve/spin lattice moving

velocity all create {T_PRE_PULSE} 4928459 rot yes dist gaussian

timestep {DT}

# --- pre-pulse equilibration: reach genuine joint spin+lattice equilibrium
# at T_PRE_PULSE, starting from full alignment (STRATEGY.md 9.26.7) ---
fix eq all langevin/spin {T_PRE_PULSE} 0.05 12345
thermo_style custom step temp
thermo 1000
run {N_EQUIL}
unfix eq

# --- production: ttm-coupled control/pulse comparison starts here ---
fix 3 all ttm 12345 3.5 1.0 1.0 1.0 0.0 100.0 2 2 2 set {Te}
fix 4 all langevin/spin/ttm 0.05 12345 3

compute out_mag all spin
variable magz equal c_out_mag[3]
variable magtot equal c_out_mag[4]

thermo_style custom step temp v_magz v_magtot
thermo 40

run {N_PROD}
"""


def run_case(Te, label):
    in_path = RUN_DIR / f"demag_{label}.in"
    log_path = RUN_DIR / f"demag_{label}.log"
    in_path.write_text(make_input(Te, label))
    result = subprocess.run([str(LMP_EXE), "-in", str(in_path)], cwd=str(RUN_DIR),
                             capture_output=True, text=True)
    log_path.write_text(result.stdout + "\n=== STDERR ===\n" + result.stderr)
    if result.returncode != 0:
        raise RuntimeError(f"LAMMPS failed for {label}, see {log_path}")
    return parse_thermo(result.stdout)


def parse_thermo(stdout):
    """Only parse the SECOND thermo table (production stage, 4 columns:
    step temp magz magtot) -- the first table (equilibration, 2 columns)
    is skipped."""
    lines = stdout.splitlines()
    rows = []
    in_table = False
    for line in lines:
        if re.match(r"\s*Step\s+Temp\s+v_magz\s+v_magtot", line):
            in_table = True
            continue
        if in_table:
            parts = line.split()
            if len(parts) == 4 and re.match(r"^-?\d+$", parts[0]):
                step, temp, magz, magtot = parts
                rows.append((int(step), float(temp), float(magz), float(magtot)))
            elif parts and parts[0] == "Loop":
                in_table = False
    return rows


def main():
    cases = {"control (T_e=4.2K, matches pre-pulse)": T_PRE_PULSE,
             "pulse (T_e=1500K, lattice still 4.2K)": 1500.0}
    results = {}
    for label, Te in cases.items():
        key = "control" if "control" in label else "hot"
        print(f"Running {label} ...")
        rows = run_case(Te, key)
        results[label] = rows
        print(f"  {len(rows)} thermo samples, final temp={rows[-1][1]:.2f}K, "
              f"final magz={rows[-1][2]:.4f}")

    csv_path = HERE / "ttm_spin_demag_results.csv"
    with open(csv_path, "w") as f:
        f.write("case,T_electron_init_K,step,time_ps,lattice_temp_K,magz,magtot\n")
        for label, rows in results.items():
            Te = cases[label]
            case_key = "control" if "control" in label else "hot"
            for step, temp, magz, magtot in rows:
                f.write(f"{case_key},{Te},{step},{step*DT:.4f},{temp:.4f},{magz:.6f},{magtot:.6f}\n")
    print(f"Saved {csv_path}")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    colors = {"control (T_e=4.2K, matches pre-pulse)": "tab:blue",
              "pulse (T_e=1500K, lattice still 4.2K)": "tab:red"}
    for label, rows in results.items():
        t = [r[0] * DT for r in rows]
        magz = [r[2] for r in rows]
        temp = [r[1] for r in rows]
        ax1.plot(t, magz, label=label, color=colors[label], lw=2)
        ax2.plot(t, temp, label=label, color=colors[label], lw=2)

    ax1.set_xlabel("time [ps]")
    ax1.set_ylabel(r"$m_z$ (normalized magnetization)")
    ax1.set_title("Spin demagnetization: no-pulse control vs. laser pulse\n"
                   "EAM+spin/exchange, lattice MOVING (validated), 4.2K pre-equilibrated")
    ax1.axhline(0, color="gray", lw=0.8, ls="--")
    ax1.legend()
    ax1.grid(alpha=0.3)

    ax2.set_xlabel("time [ps]")
    ax2.set_ylabel("lattice temperature [K]")
    ax2.set_title("Lattice temperature (mechanically coupled, lattice MOVING)\n"
                   "-- should stay bounded/physical now that EAM is included")
    ax2.legend()
    ax2.grid(alpha=0.3)

    fig.tight_layout()
    png_path = HERE / "ttm_spin_demag_plot.png"
    fig.savefig(png_path, dpi=150)
    print(f"Saved {png_path}")


if __name__ == "__main__":
    main()
