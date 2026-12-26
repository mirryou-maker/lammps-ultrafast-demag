"""Produce a per-atom spin trajectory dump at the v2 headline GdFeCo
condition (set R, alpha_t=0.01, Te0=1100K, d=6) for OVITO rendering of the
representative microscopic switching pathway (main text figure)."""
from pathlib import Path

import gdfeco_switching as gfc
from gdfeco_tau_composition import apply_set_r, make_schedule, TE0, DMULT

HERE = Path(__file__).resolve().parent


def build_input(data_path, seed_base):
    sched = make_schedule(TE0, DMULT)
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

timestep {gfc.DT}

fix 4a fe langevin/spin/ttm {gfc.ALPHA_FE} {seed_base+1} 3 mu_fdt {gfc.MOMENT_CORRECTION_MU_REF}
fix 4b gd langevin/spin/ttm {gfc.ALPHA_GD} {seed_base+2} 3 mu_fdt {gfc.MOMENT_CORRECTION_MU_REF}
fix 5 all moment/scale/spin {gfc.MOMENT_CORRECTION_MU_REF}

compute mag_fe fe spin
compute mag_gd gd spin
variable magz_fe equal c_mag_fe[3]
variable magz_gd equal c_mag_gd[3]

compute outsp all property/atom spx spy spz
dump 1 all custom 100 {HERE / "gdfeco" / "ovito_switch.dump"} id type x y z c_outsp[1] c_outsp[2] c_outsp[3]
dump_modify 1 sort id

thermo_style custom step v_magz_fe v_magz_gd
thermo 100
"""
    stages = []
    for i, (Te, nsteps) in enumerate(sched):
        unfix = "unfix 3\n" if i > 0 else ""
        stages.append(f"{unfix}fix 3 all ttm {seed_base+3} 3.5 1.0 1.0 1.0 0.0 100.0 2 2 2 set {Te}\n"
                      f"run {nsteps}\n")
    return header + "\n".join(stages)


def main():
    gfc.RUN_DIR.mkdir(exist_ok=True)
    apply_set_r()
    gfc.N_SIDE = 13
    gfc.GD_FRACTION = 0.25
    seed = 95_000_001
    label = "ovito_switch"
    data_path = gfc.RUN_DIR / f"{label}.data"
    gfc.build_data_file(data_path, seed=seed + 7)
    in_text = build_input(data_path, seed)
    in_path = gfc.RUN_DIR / f"gdfeco_{label}.in"
    in_path.write_text(in_text)
    import subprocess
    r = subprocess.run([str(gfc.LMP_EXE), "-in", str(in_path)], cwd=str(gfc.RUN_DIR),
                        capture_output=True, text=True)
    (gfc.RUN_DIR / f"gdfeco_{label}.log").write_text(r.stdout[-500000:] + "\n=== STDERR ===\n" + r.stderr)
    if r.returncode != 0:
        raise RuntimeError(r.stdout[-2000:])
    print("dump written:", gfc.RUN_DIR / "ovito_switch.dump")
    print(r.stdout[-1500:])


if __name__ == "__main__":
    main()
