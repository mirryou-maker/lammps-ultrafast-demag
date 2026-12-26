"""GdFeCo all-optical switching demo (STRATEGY.md section 9.27) -- reproduces
the qualitative mechanism of Ostler et al., "Ultrafast heating as a
sufficient stimulus for magnetization reversal in a ferrimagnet",
Nat. Commun. 3, 666 (2012), DOI 10.1038/ncomms1666 (the flagship VAMPIRE
paper on this project's demagnetization literature list, see
SPIN_Package_Research.md).

PHYSICAL MECHANISM BEING REPRODUCED:
GdFeCo is a two-sublattice ferrimagnet: Fe moments (itinerant 3d electrons,
smaller moment ~2.2 uB, couple strongly/quickly to a hot electron bath) and
Gd moments (localized 4f electrons, larger moment ~7.63 uB, couple weakly/
slowly to the electron bath), antiferromagnetically exchange-coupled to
each other so the ground state is ferrimagnetic (net moments antiparallel).
When a laser pulse suddenly heats the electron bath, Fe demagnetizes much
faster than Gd (different damping/coupling rates) -- for a brief window
both sublattices' z-projections can have the SAME sign (a "transient
ferromagnetic-like state", the key experimental discovery of Radu et al.,
Nature 472, 205 (2011)), and the whole system can relax into the REVERSED
ferrimagnetic state -- magnetization switching with no external field and
no light helicity dependence, driven by heat alone.

HOW THIS IS BUILT IN LAMMPS (all reused, no new C++ this time):
  - Two atom types (1=Fe, 2=Gd) randomly placed on a bcc lattice at a
    Gd25Fe75-like composition.
  - `pair_style spin/exchange`, three pair_coeff entries: Fe-Fe and Gd-Gd
    ferromagnetic (positive J1), Fe-Gd ANTIFERROMAGNETIC (negative J1) --
    this is what makes the ground state ferrimagnetic.
  - Different magnetic moments (2.2 vs 7.63 uB) via `set`.
  - Differential coupling to the electron bath: TWO separate
    `fix langevin/spin/ttm` instances, one scoped to the Fe group with a
    larger alpha_t (fast damping) and one scoped to the Gd group with a
    smaller alpha_t (slow damping) -- both reference the SAME `fix ttm`
    electron-temperature grid. No new C++ was needed: fix_nve_spin.cpp's
    prefix-match lookup (STRATEGY.md 9.26) picks up both instances, and
    each only affects atoms in its own group (fix group-ID scoping).
  - "lattice frozen" (spin-only dynamics): matches VAMPIRE/Ostler et al.'s
    own methodology exactly (no lattice mechanics in the original either),
    and avoids needing an Fe-Gd binary EAM potential this project does not
    have verified parameters for (STRATEGY.md 9.26.7's EAM fix was for the
    single-species Fe "lattice moving" demo; this GdFeCo demo intentionally
    stays spin-only, which is also the more directly literature-comparable
    choice).

STRATEGY.md 9.32 UPDATE -- REAL LITERATURE PARAMETERS: the exchange
constants, moments, damping, and anisotropy below are now taken DIRECTLY
from Ostler, Evans, Chantrell, et al., "Crystallographically amorphous
ferrimagnetic alloys: Comparing a localized atomistic spin model with
experiments", Phys. Rev. B 84, 024407 (2011), DOI 10.1103/PhysRevB.84.024407
-- read via page-image OCR after installing/locating a working `pdftoppm`
(poppler) in this environment (a first attempt without a working PDF
renderer had failed; see STRATEGY.md 9.31 for that failed attempt, and
9.32 for this successful one). Specifically (paper's Eq. 1 and Sec. III):

    J_TM-TM (Fe-Fe) =  4.5e-21 J   = 0.028087 eV
    J_RE-RE (Gd-Gd) =  1.26e-21 J  = 0.007864 eV
    J_TM-RE (Fe-Gd) = -1.09e-21 J  = -0.006803 eV   (antiferromagnetic)
    mu_TM (Fe) = 2.217 uB,  mu_RE (Gd) = 7.63 uB
    lambda_TM = lambda_RE = 0.1   (SAME Gilbert damping for both species!)
    uniaxial anisotropy K = 8.07246e-24 J/atom = 5.0384e-5 eV, easy axis z
    lattice: fcc, random TM/RE site occupancy
    common Curie temperature (measured, Gd23.4Fe73.3Co3.3): 540 +/- 10 K

IMPORTANT CORRECTION vs the previous (9.27-9.31) version of this script:
the paper uses the SAME damping constant for both sublattices and states
explicitly "the actual choice of the parameter lambda is not important for
calculation of the static processes" -- the differential Fe/Gd relaxation
RATE in their model comes not from different damping, but from the 1/mu_i
prefactor built into the LLG equation of motion itself (Eq. 2: dS_i/dt has
an overall 1/mu_i factor) -- a species with a larger moment (Gd, 7.63 uB)
responds proportionally slower to the same effective field and damping
than a smaller-moment species (Fe, 2.217 uB), with NO extra fix parameter
needed. This project's earlier use of two different alpha_t values
(0.10 for Fe, 0.02 for Gd) was based on an incorrect physical picture and
has been corrected here to a single shared alpha_t=0.1, exactly matching
the paper -- the differential rate should now emerge automatically from
fix_nve_spin's own moment-dependent integration, not from an artificial
per-species knob.

REMAINING SIMPLIFICATIONS (honestly flagged): (1) the paper's Hamiltonian
uses a flat nearest-neighbor J with no radial dependence, whereas LAMMPS's
`pair_style spin/exchange` always applies a Bethe-Slater-like radial shape
function (J2, J3 parameters) on top of the amplitude J1 -- reused as-is
from the validated bcc-Fe example (J2=0.2171, J3=1.841) rather than
re-derived, since the paper gives no radial form to match. (2) Real GdFeCo
is amorphous with random dense packing (not a stoichiometric fcc lattice);
this demo places Fe/Gd randomly on an fcc lattice as the closest
LAMMPS-native approximation. (3) The paper's Co content (GdFeCo, not GdFe)
is folded into the Fe/TM sublattice, exactly as the paper itself justifies
doing ("FeCo forms a single sublattice", Sec. III) -- not an extra
approximation introduced here.
"""

import random
import re
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
# LAMMPS executable: set the LMP_EXE environment variable to the full path of
# your patched lmp binary, or make sure `lmp` is on PATH. Other gdfeco_*
# scripts import this constant (as gfc.LMP_EXE), so configuring it here
# configures the whole study.
import os, shutil
LMP_EXE = Path(os.environ.get("LMP_EXE") or shutil.which("lmp") or "lmp")
if not (LMP_EXE.is_file() or shutil.which(str(LMP_EXE))):
    raise SystemExit(
        "LAMMPS executable not found. Set the LMP_EXE environment variable to "
        "your lmp binary (built with the fixes from this repo), or add it to PATH."
    )
RUN_DIR = HERE / "gdfeco"
RUN_DIR.mkdir(exist_ok=True)

DT = 0.0002
N_SIDE = 13           # fcc: 4 atoms/cell -> 4*N_SIDE^3 atoms (STRATEGY.md 9.35/9.36: N_SIDE=13 -> 8788 atoms, ~17.6x the original 500-atom system, requested to approach 8000 atoms)
LATTICE_A = 3.6      # Angstrom, generic fcc constant (paper doesn't fix a real lattice -- amorphous)
GD_FRACTION = 0.25   # within the paper's studied Gd23.4-29% range
SEED = 20260710

# literature values, Ostler et al. 2011 (PRB 84, 024407) -- see module
# docstring for the exact conversion and page references
MOM_FE = 2.217    # muB
MOM_GD = 7.63     # muB

J1_FEFE = 0.028087    #  4.5e-21 J
J1_GDGD = 0.007864    #  1.26e-21 J
J1_FEGD = -0.006803   # -1.09e-21 J (antiferromagnetic) -- literal literature value,
                       # no empirical inflation needed with the re-derived shape below
                       # (STRATEGY.md 9.49)

# STRATEGY.md 9.49: re-derived radial-shape parameters (J2, J3) replacing the
# bcc-Fe example's reused values. pair_style spin/exchange evaluates
# J(r) = 4*J1*ra*(1-J2*ra)*exp(-ra), ra=(r/J3)^2 -- J3 sets the length scale,
# J2 the dimensionless shape. The old (bcc-Fe) J2=0.2171/J3=1.841 pair placed
# this fcc lattice's actual nearest-neighbor distance (a/sqrt(2)=2.546 A for
# LATTICE_A=3.6) well off the curve's peak, so the EFFECTIVE coupling at the
# real NN distance was only ~66% of the nominal J1 amplitude -- part of why
# STRATEGY.md 9.42/9.44 needed literature J1 inflated ~2-3x to see switching
# revive at N=8788. Re-solving J2, J3 so the curve's PEAK (dJ/dr=0, flattest
# point -- best local approximation of the paper's "no radial dependence"
# assumption) sits exactly at r=2.546 A with g(peak)=1 gives J2=0.4050,
# J3=3.1677 -- now the literal literature J1 values are used directly with
# no manual inflation factor. CUTOFF=3.4 A is unchanged: it already sits
# strictly between the fcc first-neighbor shell (2.546 A) and second-neighbor
# shell (3.6 A = LATTICE_A itself), so it already correctly restricts
# coupling to nearest-neighbors only -- no change needed there.
J2_COMMON = 0.4050
J3_COMMON = 3.1677
CUTOFF = 3.4

ANISO_K = 5.0384e-5   # eV/atom, uniaxial easy-axis anisotropy along z (paper Sec. III)

# SAME damping for both species (paper: lambda_TM = lambda_RE = 0.1) --
# differential relaxation rate now comes from the moment-dependent (1/mu_i)
# LLG prefactor alone, not from an artificial per-species alpha_t
ALPHA_FE = 0.10
ALPHA_GD = 0.10


FCC_BASIS = [(0.0, 0.0, 0.0), (0.5, 0.5, 0.0), (0.5, 0.0, 0.5), (0.0, 0.5, 0.5)]


def build_data_file(path, seed=None):
    """seed=None keeps the historical fixed alloy configuration (SEED);
    pass a per-replica seed to randomize the Gd placement per run
    (REVISION_PLAN_v2 Phase 0.3)."""
    rng = random.Random(SEED if seed is None else seed)
    n_atoms = len(FCC_BASIS) * N_SIDE ** 3   # fcc: 4 atoms/cell
    sites = []
    for ix in range(N_SIDE):
        for iy in range(N_SIDE):
            for iz in range(N_SIDE):
                for ox, oy, oz in FCC_BASIS:
                    sites.append((ix, iy, iz, ox, oy, oz))

    n_gd = int(round(len(sites) * GD_FRACTION))
    gd_idx = set(rng.sample(range(len(sites)), n_gd))

    with open(path, "w") as f:
        f.write("GdFeCo-like two-sublattice ferrimagnet, generated by gdfeco_switching.py\n\n")
        f.write(f"{len(sites)} atoms\n\n2 atom types\n\n")
        L = N_SIDE * LATTICE_A
        f.write(f"0.0 {L:.6f} xlo xhi\n0.0 {L:.6f} ylo yhi\n0.0 {L:.6f} zlo zhi\n\n")
        f.write(f"Masses\n\n1 55.845\n2 157.25\n\n")
        f.write("Atoms # spin\n\n")
        # column order verified by round-tripping a probe box through
        # LAMMPS's own `write_data` (fields_data_atom = {id, type, x, sp}
        # in atom_vec_spin.cpp expands to: id type x y z spx spy spz sp_norm)
        for i, (ix, iy, iz, ox, oy, oz) in enumerate(sites):
            aid = i + 1
            atype = 2 if i in gd_idx else 1
            x = (ix + ox) * LATTICE_A
            y = (iy + oy) * LATTICE_A
            z = (iz + oz) * LATTICE_A
            mom = MOM_GD if atype == 2 else MOM_FE
            sz = -1.0 if atype == 2 else 1.0   # antiparallel ferrimagnetic ground state
            f.write(f"{aid} {atype} {x:.6f} {y:.6f} {z:.6f} 0.0 0.0 {sz:.1f} {mom}\n")
    return len(sites), n_gd


# cooling schedule (STRATEGY.md 9.29): (T_electron_K, n_steps) stages after
# the initial pulse -- represents the electron bath cooling back down via
# electron-phonon/electron-spin relaxation following real ultrafast-pulse
# experiments, instead of holding T_e fixed forever (which is what
# section 9.27's implementation did, and which was diagnosed there as the
# reason full switching/re-ordering was never reached).
COOLING_SCHEDULE_PULSE = [(1500.0, 1000), (800.0, 1000), (400.0, 1000), (300.0, 2000)]
COOLING_SCHEDULE_CONTROL = [(300.0, 5000)]   # no pulse: constant ambient Te

# STRATEGY.md 9.63/9.65/9.66: optional moment-dependent (1/mu_i) correction
# fix, added last so FixNVESpin's ComputeInteractionsSpin() hook sees it
# (requires the patched fix_nve_spin.h/cpp + fix_moment_scale_spin.h/cpp,
# STRATEGY.md 9.65). Off by default so all pre-9.63 scripts/results are
# reproduced unchanged; set gfc.MOMENT_CORRECTION = True before calling
# build_data_file()/run_case() to enable it in new scripts.
MOMENT_CORRECTION = False
MOMENT_CORRECTION_MU_REF = MOM_FE   # Fe left unscaled, Gd scaled by MOM_FE/MOM_GD
# v2 (REVISION_PLAN_v2 Phase 0.1): FDT-consistent noise scaling. Adds
# `mu_fdt mu_ref` to the langevin/spin/ttm fixes so the stochastic field is
# pre-scaled by sqrt(mu_i/mu_ref); combined with moment/scale/spin this nets
# noise ~ 1/sqrt(mu_i) while deterministic precession keeps 1/mu_i.
# Only meaningful together with MOMENT_CORRECTION = True.
MOMENT_FDT = False


def make_input(data_path, schedule, label, seed_base=10000):
    header = f"""units metal
dimension 3
boundary p p p
atom_style spin
atom_modify map array

read_data {data_path}

pair_style spin/exchange {CUTOFF}
pair_coeff 1 1 exchange {CUTOFF} {J1_FEFE} {J2_COMMON} {J3_COMMON}
pair_coeff 2 2 exchange {CUTOFF} {J1_GDGD} {J2_COMMON} {J3_COMMON}
pair_coeff 1 2 exchange {CUTOFF} {J1_FEGD} {J2_COMMON} {J3_COMMON}

group fe type 1
group gd type 2

fix 1 all precession/spin zeeman 0.0 0.0 0.0 1.0 anisotropy {ANISO_K} 0.0 0.0 1.0
fix 2 all nve/spin lattice frozen

timestep {DT}

# same alpha_t for both (STRATEGY.md 9.32); independent RNG streams per
# replica via seed_base so repeated runs sample independent noise histories
fix 4a fe langevin/spin/ttm {ALPHA_FE} {seed_base+1} 3{" mu_fdt " + str(MOMENT_CORRECTION_MU_REF) if MOMENT_FDT else ""}
fix 4b gd langevin/spin/ttm {ALPHA_GD} {seed_base+2} 3{" mu_fdt " + str(MOMENT_CORRECTION_MU_REF) if MOMENT_FDT else ""}
{"fix 5 all moment/scale/spin " + str(MOMENT_CORRECTION_MU_REF) if MOMENT_CORRECTION else ""}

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


def run_case(data_path, schedule, label, seed_base=10000):
    in_path = RUN_DIR / f"gdfeco_{label}.in"
    log_path = RUN_DIR / f"gdfeco_{label}.log"
    in_path.write_text(make_input(data_path, schedule, label, seed_base=seed_base))
    result = subprocess.run([str(LMP_EXE), "-in", str(in_path)], cwd=str(RUN_DIR),
                             capture_output=True, text=True)
    log_path.write_text(result.stdout + "\n=== STDERR ===\n" + result.stderr)
    if result.returncode != 0:
        raise RuntimeError(f"LAMMPS failed for {label}, see {log_path}\n{result.stdout[-2000:]}")
    return parse_thermo(result.stdout)


def parse_thermo(stdout):
    lines = stdout.splitlines()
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


# --- schedule sensitivity scan (STRATEGY.md 9.31, item 1) ---
SCHEDULES = {
    "baseline (1500-800-400-300K, 1k/1k/1k/2k steps)":
        [(1500.0, 1000), (800.0, 1000), (400.0, 1000), (300.0, 2000)],
    "fast cooling (half durations)":
        [(1500.0, 500), (800.0, 500), (400.0, 500), (300.0, 1000)],
    "slow cooling (double durations)":
        [(1500.0, 2000), (800.0, 2000), (400.0, 2000), (300.0, 4000)],
    "lower peak Te (800K)":
        [(800.0, 1000), (500.0, 1000), (350.0, 1000), (300.0, 2000)],
    "higher peak Te (2500K)":
        [(2500.0, 1000), (1200.0, 1000), (500.0, 1000), (300.0, 2000)],
    "direct quench (no intermediate steps)":
        [(1500.0, 1000), (300.0, 4000)],
}
FLIP_THRESHOLD = 0.2   # |magz| beyond this, with sign opposite to t=0, counts as "flipped"


def classify_switching(rows):
    mfe0, mgd0 = rows[0][1], rows[0][2]
    mfeF, mgdF = rows[-1][1], rows[-1][2]
    fe_flipped = (mfeF * mfe0 < 0) and (abs(mfeF) > FLIP_THRESHOLD)
    gd_flipped = (mgdF * mgd0 < 0) and (abs(mgdF) > FLIP_THRESHOLD)
    return fe_flipped and gd_flipped, mfeF, mgdF


def main():
    print("WARNING: gdfeco_switching.py run directly uses its exploratory module defaults "
          "(alpha=0.1, J_FeFe=0.028087 eV, mu_Fe=2.217 muB, FDT noise correction OFF).\n"
          "These are NOT the manuscript's production settings (set R with mu_fdt). For the "
          "manuscript model use examples/gdfeco_headline/run_headline.py or the drivers in "
          "paper/revision/longtail/ (they call phase2_campaign.apply_set('R')).\n", flush=True)
    data_path = RUN_DIR / "gdfeco.data"
    n_atoms, n_gd = build_data_file(data_path)
    print(f"Box: {n_atoms} atoms ({n_gd} Gd, {n_atoms - n_gd} Fe, "
          f"Gd fraction={n_gd/n_atoms:.3f})")
    print(f"Calibrated exchange constants: J_FeFe={J1_FEFE:.6f} eV, "
          f"J_GdGd={J1_GDGD:.6f} eV, J_FeGd={J1_FEGD:.6f} eV\n")

    # control (no pulse) with the calibrated constants, for reference
    print("Running control (no pulse) ...")
    control_rows = run_case(data_path, COOLING_SCHEDULE_CONTROL, "control")
    print(f"  t=end: magz_Fe={control_rows[-1][1]:+.3f}  magz_Gd={control_rows[-1][2]:+.3f}\n")

    csv_path = HERE / "gdfeco_switching_results.csv"
    csv_f = open(csv_path, "w")
    csv_f.write("case,step,time_ps,magz_Fe,magz_Gd,magz_net\n")
    for step, mfe, mgd in control_rows:
        csv_f.write(f"control,{step},{step*DT:.4f},{mfe:.6f},{mgd:.6f},{mfe+mgd:.6f}\n")

    scan_results = {}
    for label, schedule in SCHEDULES.items():
        key = re.sub(r"[^a-zA-Z0-9]+", "_", label)[:40]
        print(f"Running schedule: {label} ...")
        rows = run_case(data_path, schedule, key)
        scan_results[label] = rows
        switched, mfeF, mgdF = classify_switching(rows)
        print(f"  t=end: magz_Fe={mfeF:+.3f}  magz_Gd={mgdF:+.3f}  "
              f"-> {'SWITCHED' if switched else 'not switched'}")
        for step, mfe, mgd in rows:
            csv_f.write(f"{key},{step},{step*DT:.4f},{mfe:.6f},{mgd:.6f},{mfe+mgd:.6f}\n")
    csv_f.close()
    print(f"\nSaved {csv_path}")

    # --- summary table ---
    print("\n=== Schedule sensitivity summary ===")
    print(f"{'schedule':45s} {'final Fe':>10s} {'final Gd':>10s} {'switched?':>10s}")
    summary_rows = []
    for label, rows in scan_results.items():
        switched, mfeF, mgdF = classify_switching(rows)
        summary_rows.append((label, mfeF, mgdF, switched))
        print(f"{label:45s} {mfeF:10.3f} {mgdF:10.3f} {'YES' if switched else 'no':>10s}")

    # --- plot: baseline + fast + slow + one non-switching case for contrast ---
    plot_labels = list(SCHEDULES.keys())
    fig, axes = plt.subplots(2, 3, figsize=(15, 8), sharey=True)
    for ax, label in zip(axes.flat, plot_labels):
        rows = scan_results[label]
        t = [r[0] * DT for r in rows]
        mfe = [r[1] for r in rows]
        mgd = [r[2] for r in rows]
        mnet = [a + b for a, b in zip(mfe, mgd)]
        ax.plot(t, mfe, color="tab:orange", lw=1.8, label="Fe")
        ax.plot(t, mgd, color="tab:purple", lw=1.8, label="Gd")
        ax.plot(t, mnet, color="black", lw=1.5, ls="--", label="net")
        ax.axhline(0, color="gray", lw=0.8)
        switched, _, _ = classify_switching(rows)
        tag = "SWITCHED" if switched else "not switched"
        ax.set_title(f"{label}\n[{tag}]", fontsize=9)
        ax.set_xlabel("time [ps]")
        ax.grid(alpha=0.3)
    axes.flat[0].legend(fontsize=8)
    axes[0, 0].set_ylabel(r"$m_z$ per sublattice")
    axes[1, 0].set_ylabel(r"$m_z$ per sublattice")
    fig.suptitle("GdFeCo switching: cooling-schedule sensitivity scan\n"
                 "(mean-field-calibrated J_FeFe/J_GdGd, illustrative J_FeGd -- STRATEGY.md 9.31)")
    fig.tight_layout()
    png_path = HERE.parent / "gdfeco_switching_plot.png"
    fig.savefig(png_path, dpi=150)
    print(f"Saved {png_path}")


if __name__ == "__main__":
    main()
