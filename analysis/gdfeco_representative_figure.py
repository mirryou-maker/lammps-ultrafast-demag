"""Publication-style representative figure: per-atom Fe/Gd spin
directions during the heat-induced switching process (STRATEGY.md 9.46
request -- "a publication-quality representative figure showing the Fe/Gd
spin directions and atomic positions changing during heating").

Uses the confirmed switching regime from STRATEGY.md 9.42/9.44 (N=8788,
J1_FeGd=-0.0200, peak T_e=2500K, cooling duration_mult=1.5, which gave a
switching probability of 0.20 in the fine/coarse grids) -- runs a handful
of seeds (same box/pair/fix construction as gdfeco_switching.py, reused
via import) with a LAMMPS `dump custom` of per-atom position + spin
components until one replica is found that switches, then renders a
multi-panel 3D quiver figure of a representative thin z-slab of atoms at
several times spanning the pulse: t=0 (initial antiparallel order),
end of the T_e peak stage (mid-demagnetization), and the final relaxed
(switched) state.

NOTE ON "atom position change": this project's GdFeCo model uses
`fix nve/spin lattice frozen` (spin-only dynamics, matching Ostler et al.'s
own methodology, STRATEGY.md 9.27) -- atom positions are static by
construction, only spin ORIENTATION evolves. The figure therefore shows
fixed atom positions with spin vectors (arrows) rotating between panels,
which is the physically correct way to depict this simulation (not an
omission).
"""

import re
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

# STRATEGY.md 9.54 final condition (8x8 refined phase diagram): re-derived
# radial shape + literal literature J1_FeGd (no inflation) -- Te=1400K,
# duration_mult=2.0 gave the single highest cell probability (0.30) in the
# 8x8 grid, and sits inside the newly-discovered T_e=1400-2000K "sweet
# spot" (lower than the 2500K used in the earlier 9.52 4x4 grid)
J1_FEGD = gfc.J1_FEGD
PEAK_TE = 1400.0
DURATION_MULT = 2.0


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


def parse_dump(dump_path):
    """Returns {step: np.array[(id,type,x,y,z,spx,spy,spz), ...]}"""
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
            i += 4  # 3 box bound lines + header already counted once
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


import subprocess


def run_with_dump(data_path, seed_base, label):
    schedule = make_schedule(PEAK_TE, DURATION_MULT)
    in_path = RUN_DIR / f"gdfeco_repfig_{label}.in"
    log_path = RUN_DIR / f"gdfeco_repfig_{label}.log"
    dump_path = RUN_DIR / f"gdfeco_repfig_{label}.dump"
    in_path.write_text(make_input_with_dump(data_path, schedule, seed_base, dump_path))
    result = subprocess.run([str(gfc.LMP_EXE), "-in", str(in_path)], cwd=str(RUN_DIR),
                             capture_output=True, text=True)
    log_path.write_text(result.stdout + "\n=== STDERR ===\n" + result.stderr)
    if result.returncode != 0:
        raise RuntimeError(f"LAMMPS failed for {label}, see {log_path}\n{result.stdout[-2000:]}")
    rows = gfc.parse_thermo(result.stdout)
    switched, mfeF, mgdF = gfc.classify_switching(rows)
    return switched, mfeF, mgdF, dump_path, schedule


def main():
    data_path = RUN_DIR / "gdfeco.data"
    n_atoms, n_gd = gfc.build_data_file(data_path)
    print(f"Box: {n_atoms} atoms ({n_gd} Gd, {n_atoms - n_gd} Fe)")
    print(f"Searching for a switched replica: T_e={PEAK_TE}K, duration_mult={DURATION_MULT}, "
          f"J1_FeGd={J1_FEGD}\n")

    chosen = None
    for attempt in range(12):
        seed_base = 700000 + attempt * 313
        switched, mfeF, mgdF, dump_path, schedule = run_with_dump(
            data_path, seed_base, f"seed{attempt}")
        print(f"  attempt {attempt}: seed_base={seed_base}  final_Fe={mfeF:+.3f}  "
              f"final_Gd={mgdF:+.3f}  switched={switched}")
        if switched:
            chosen = (seed_base, dump_path, schedule)
            break
    if chosen is None:
        raise RuntimeError("No switched replica found in 12 attempts -- try more seeds "
                            "or check parameters against STRATEGY.md 9.44 probabilities.")

    seed_base, dump_path, schedule = chosen
    print(f"\nUsing seed_base={seed_base} (switched replica) for the figure.")

    frames = parse_dump(dump_path)
    steps_sorted = sorted(frames.keys())
    print(f"Parsed {len(steps_sorted)} dump frames: {steps_sorted}")

    # pick 4 representative snapshots: t=0, end of peak-Te stage, mid-relax, final
    base = int(1000 * DURATION_MULT)
    hold = int(2000 * DURATION_MULT)
    target_steps = [0, base, base + base // 2, base + base + hold]
    snap_steps = []
    for t in target_steps:
        closest = min(steps_sorted, key=lambda s: abs(s - t))
        snap_steps.append(closest)

    # thin slab in z for a readable quiver plot
    L = gfc.N_SIDE * gfc.LATTICE_A
    z_slab_max = 2.5 * gfc.LATTICE_A

    fig = plt.figure(figsize=(20, 5.5))
    stage_labels = [
        f"t=0 (initial, T=4.2K-like antiparallel order)",
        f"t={snap_steps[1]*DT:.3f}ps (end of peak pulse, T_e={PEAK_TE:.0f}K)",
        f"t={snap_steps[2]*DT:.3f}ps (mid-relaxation)",
        f"t={snap_steps[3]*DT:.3f}ps (final, switched state)",
    ]

    for panel, (step, label) in enumerate(zip(snap_steps, stage_labels)):
        ax = fig.add_subplot(1, 4, panel + 1, projection="3d")
        data = frames[step]
        mask = data[:, 4] < z_slab_max   # z column
        d = data[mask]
        ids, types, x, y, z, spx, spy, spz = d.T

        fe_mask = types == 1
        gd_mask = types == 2

        arrow_len = gfc.LATTICE_A * 0.6
        ax.quiver(x[fe_mask], y[fe_mask], z[fe_mask],
                  spx[fe_mask]*arrow_len, spy[fe_mask]*arrow_len, spz[fe_mask]*arrow_len,
                  color="tab:orange", linewidth=1.0, arrow_length_ratio=0.35, label="Fe")
        ax.quiver(x[gd_mask], y[gd_mask], z[gd_mask],
                  spx[gd_mask]*arrow_len, spy[gd_mask]*arrow_len, spz[gd_mask]*arrow_len,
                  color="tab:purple", linewidth=1.0, arrow_length_ratio=0.35, label="Gd")

        ax.set_xlim(0, L)
        ax.set_ylim(0, L)
        ax.set_zlim(0, z_slab_max)
        ax.set_title(label, fontsize=9)
        ax.set_xlabel("x [A]", fontsize=7)
        ax.set_ylabel("y [A]", fontsize=7)
        ax.set_zlabel("z [A]", fontsize=7)
        if panel == 0:
            ax.legend(loc="upper left", fontsize=8)

    fig.suptitle(
        f"GdFeCo heat-induced switching: representative Fe/Gd spin evolution "
        f"(N=8788 atoms, thin z-slab shown, J1_FeGd={J1_FEGD} eV, peak T_e={PEAK_TE:.0f}K, "
        f"duration_mult={DURATION_MULT} -- STRATEGY.md 9.46)\n"
        "Atom positions are static (lattice frozen, spin-only dynamics); arrows show spin "
        "orientation, orange=Fe, purple=Gd",
        fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    png_path = HERE / "gdfeco_representative_spin_figure.png"
    fig.savefig(png_path, dpi=200)
    print(f"Saved {png_path}")

    print("\nAll done.")


if __name__ == "__main__":
    main()
