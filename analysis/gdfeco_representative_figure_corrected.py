"""Representative spin-evolution figure regenerated with the moment-
dependent (1/mu_i) correction fix enabled (STRATEGY.md 9.65/9.66/9.67,
PAPER_STRATEGY.md follow-up item 3). Same condition as the uncorrected
version (gdfeco_representative_figure.py, STRATEGY.md 9.55: T_e=1400K,
duration_mult=2.0) -- the only change is adding
`fix 5 all moment/scale/spin {mu_ref}` after the langevin fixes. Since
STRATEGY.md 9.66 found P(switch)=0.80 at this condition with the
correction (vs 0.05 without), a switched replica should be found in very
few attempts.

Uses a dedicated data file path (not gdfeco.data) to avoid any race with
the concurrently-running gdfeco_phasediagram_8x8_corrected.py background job.
"""

import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
import numpy as np

import gdfeco_switching as gfc

HERE = Path(__file__).resolve().parent
RUN_DIR = gfc.RUN_DIR
DT = gfc.DT

assert gfc.N_SIDE == 13, f"expected N_SIDE=13 (8788 atoms), got {gfc.N_SIDE}"
assert gfc.J1_FEGD == -0.006803, "expected literal literature J1_FeGd (no inflation)"
assert abs(gfc.J2_COMMON - 0.4050) < 1e-6 and abs(gfc.J3_COMMON - 3.1677) < 1e-6, \
    "expected re-derived radial shape params (STRATEGY.md 9.49)"

J1_FEGD = gfc.J1_FEGD
PEAK_TE = 1400.0
DURATION_MULT = 2.0
MU_REF = gfc.MOM_FE


def make_schedule(peak_te, duration_mult):
    base = int(1000 * duration_mult)
    hold = int(2000 * duration_mult)
    mid = peak_te / 2.0
    return [(peak_te, base), (mid, base), (300.0, hold)]


def make_input_with_dump(data_path, schedule, seed_base, dump_path):
    header = f"""units metal
dimension 3
boundary p p p
atom_style spin
atom_modify map array

read_data {data_path}

pair_style spin/exchange {gfc.CUTOFF}
pair_coeff 1 1 exchange {gfc.CUTOFF} {gfc.J1_FEFE} {gfc.J2_COMMON} {gfc.J3_COMMON}
pair_coeff 2 2 exchange {gfc.CUTOFF} {gfc.J1_GDGD} {gfc.J2_COMMON} {gfc.J3_COMMON}
pair_coeff 1 2 exchange {gfc.CUTOFF} {J1_FEGD} {gfc.J2_COMMON} {gfc.J3_COMMON}

group fe type 1
group gd type 2

fix 1 all precession/spin zeeman 0.0 0.0 0.0 1.0 anisotropy {gfc.ANISO_K} 0.0 0.0 1.0
fix 2 all nve/spin lattice frozen

timestep {DT}

fix 4a fe langevin/spin/ttm {gfc.ALPHA_FE} {seed_base+1} 3
fix 4b gd langevin/spin/ttm {gfc.ALPHA_GD} {seed_base+2} 3
fix 5 all moment/scale/spin {MU_REF}

compute mag_fe fe spin
compute mag_gd gd spin
variable magz_fe equal c_mag_fe[3]
variable magz_gd equal c_mag_gd[3]

thermo_style custom step v_magz_fe v_magz_gd
thermo 40

compute outsp all property/atom spx spy spz
dump 1 all custom 100 {dump_path} id type x y z c_outsp[1] c_outsp[2] c_outsp[3]
dump_modify 1 sort id
"""
    stages = []
    for i, (Te, nsteps) in enumerate(schedule):
        unfix_line = "unfix 3\n" if i > 0 else ""
        stages.append(
            f"{unfix_line}fix 3 all ttm {seed_base+3} 3.5 1.0 1.0 1.0 0.0 100.0 2 2 2 set {Te}\n"
            f"run {nsteps}\n"
        )
    return header + "\n".join(stages)


def run_with_dump(data_path, seed_base, label):
    schedule = make_schedule(PEAK_TE, DURATION_MULT)
    in_path = RUN_DIR / f"gdfeco_repfigcorr_{label}.in"
    log_path = RUN_DIR / f"gdfeco_repfigcorr_{label}.log"
    dump_path = RUN_DIR / f"gdfeco_repfigcorr_{label}.dump"
    in_path.write_text(make_input_with_dump(data_path, schedule, seed_base, dump_path))
    result = subprocess.run([str(gfc.LMP_EXE), "-in", str(in_path)], cwd=str(RUN_DIR),
                             capture_output=True, text=True)
    log_path.write_text(result.stdout + "\n=== STDERR ===\n" + result.stderr)
    if result.returncode != 0:
        raise RuntimeError(f"LAMMPS failed for {label}, see {log_path}\n{result.stdout[-2000:]}")
    rows = gfc.parse_thermo(result.stdout)
    switched, mfeF, mgdF = gfc.classify_switching(rows)
    return switched, mfeF, mgdF, dump_path, schedule


def parse_dump(dump_path):
    frames = {}
    lines = Path(dump_path).read_text().splitlines()
    i = 0
    n = len(lines)
    while i < n:
        if lines[i].startswith("ITEM: TIMESTEP"):
            step = int(lines[i + 1])
            i += 2
            assert lines[i].startswith("ITEM: NUMBER OF ATOMS")
            natoms = int(lines[i + 1])
            i += 2
            assert lines[i].startswith("ITEM: BOX BOUNDS")
            i += 4
            assert lines[i].startswith("ITEM: ATOMS")
            i += 1
            data = np.zeros((natoms, 8))
            for k in range(natoms):
                parts = lines[i + k].split()
                data[k] = [float(x) for x in parts[:8]]
            i += natoms
            frames[step] = data
        else:
            i += 1
    return frames


def main():
    data_path = RUN_DIR / "gdfeco_repfig_corrected.data"
    n_atoms, n_gd = gfc.build_data_file(data_path)
    print(f"Box: {n_atoms} atoms ({n_gd} Gd, {n_atoms - n_gd} Fe)")
    print(f"MOMENT-CORRECTED search: T_e={PEAK_TE}K, duration_mult={DURATION_MULT}, "
          f"J1_FeGd={J1_FEGD}, mu_ref={MU_REF}\n")

    chosen = None
    for attempt in range(12):
        seed_base = 1700000 + attempt * 313
        switched, mfeF, mgdF, dump_path, schedule = run_with_dump(
            data_path, seed_base, f"seed{attempt}")
        print(f"  attempt {attempt}: seed_base={seed_base}  final_Fe={mfeF:+.3f}  "
              f"final_Gd={mgdF:+.3f}  switched={switched}")
        if switched:
            chosen = (seed_base, dump_path, schedule)
            break
    if chosen is None:
        raise RuntimeError("No switched replica found in 12 attempts (unexpected given "
                            "P(switch)=0.80 at this condition, STRATEGY.md 9.66)")

    seed_base, dump_path, schedule = chosen
    print(f"\nUsing seed_base={seed_base} (switched replica) for the figure.")

    frames = parse_dump(dump_path)
    steps_sorted = sorted(frames.keys())
    print(f"Parsed {len(steps_sorted)} dump frames")

    base = int(1000 * DURATION_MULT)
    hold = int(2000 * DURATION_MULT)
    target_steps = [0, base, base + base // 2, base + base + hold]
    snap_steps = [min(steps_sorted, key=lambda s: abs(s - t)) for t in target_steps]

    stage_labels = [
        "t=0 (initial antiparallel order)",
        f"t={snap_steps[1]*DT:.3f}ps (end of peak pulse, T_e={PEAK_TE:.0f}K)",
        f"t={snap_steps[2]*DT:.3f}ps (mid-relaxation)",
        f"t={snap_steps[3]*DT:.3f}ps (final, switched state)",
    ]

    # --- 2D spin map version (the one adopted as final in STRATEGY.md 9.46) ---
    Z_SLAB = 1.0 * gfc.LATTICE_A
    L = gfc.N_SIDE * gfc.LATTICE_A
    fig, axes = plt.subplots(1, 4, figsize=(21, 5), sharex=True, sharey=True)
    for ax, step, label in zip(axes, snap_steps, stage_labels):
        data = frames[step]
        mask = data[:, 4] < Z_SLAB
        d = data[mask]
        ids, types, x, y, z, spx, spy, spz = d.T
        fe_mask = types == 1
        gd_mask = types == 2
        sc = ax.scatter(x[fe_mask], y[fe_mask], c=spz[fe_mask], cmap="RdBu_r",
                         vmin=-1, vmax=1, marker="o", s=55, edgecolors="k",
                         linewidths=0.3, label="Fe (circle)")
        ax.scatter(x[gd_mask], y[gd_mask], c=spz[gd_mask], cmap="RdBu_r",
                    vmin=-1, vmax=1, marker="^", s=75, edgecolors="k",
                    linewidths=0.3, label="Gd (triangle)")
        ax.set_title(label, fontsize=10)
        ax.set_xlabel(r"x [$\mathrm{\AA}$]")
        ax.set_aspect("equal")
        ax.grid(alpha=0.2)
    axes[0].set_ylabel(r"y [$\mathrm{\AA}$]")
    axes[0].legend(loc="upper right", fontsize=8, framealpha=0.9)
    fig.subplots_adjust(left=0.035, right=0.90, top=0.78, bottom=0.08, wspace=0.08)
    cbar = fig.colorbar(sc, ax=axes, shrink=0.85, pad=0.02)
    cbar.set_label(r"$s_z$ (spin z-projection)")
    fig.suptitle(
        "GdFeCo heat-induced magnetization switching: representative spin map\n"
        f"MOMENT-CORRECTED (N=8788 atoms; $J_{{Fe-Gd}}$={J1_FEGD} eV, peak $T_e$={PEAK_TE:.0f} K, "
        f"cooling duration $\\times${DURATION_MULT}, $\\mu_{{ref}}$={MU_REF} -- STRATEGY.md 9.67)\n"
        "Marker shape = species (Fe circle / Gd triangle), color = $s_z$",
        fontsize=11)
    png_path = HERE / "gdfeco_representative_spin_map_corrected.png"
    fig.savefig(png_path, dpi=200)
    print(f"Saved {png_path}")

    print("\nAll done.")


if __name__ == "__main__":
    main()
