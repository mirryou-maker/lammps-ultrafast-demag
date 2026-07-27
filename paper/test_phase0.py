"""Phase 0 acceptance tests (REVISION_PLAN_v2).

0.4  J(r) sign check: the re-derived radial shape function must be strictly
     positive on (0, cutoff] -- no sign reversal of the exchange within range.

0.2  FDT sublattice-temperature test: GdFeCo at constant Te = 300 K
     (no pulse), moment correction ON. Measure the per-sublattice spin
     temperature (compute spin, element 6) time-averaged over the second
     half of the run:
       v1 (noise ~ 1/mu):    T_gd expected ~ T * mu_Fe/mu_Gd  (~0.29 T, WRONG)
       v2 (mu_fdt, ~1/sqrt): T_gd expected ~ T                (CORRECT)

Run on the compute machine with LMP_EXE set. Cost: 2 runs x 8000 steps at
N = 1372 (~2 min).
"""
import re
import subprocess
from pathlib import Path

import gdfeco_switching as gfc

HERE = Path(__file__).resolve().parent
T_BATH = 300.0
N_STEPS = 8000
gfc.N_SIDE = 7   # 1372 atoms


def test_jr_sign():
    """0.4: g(x) = 4 x (1-J2 x) e^-x with x=(r/J3)^2 must be > 0 on (0, cutoff]."""
    import math
    J2, J3, cutoff = gfc.J2_COMMON, gfc.J3_COMMON, gfc.CUTOFF
    worst = min(
        4 * (r / J3) ** 2 * (1 - J2 * (r / J3) ** 2) * math.exp(-((r / J3) ** 2))
        for r in [cutoff * k / 2000 for k in range(1, 2001)])
    print(f"0.4 J(r) sign check: min g on (0,{cutoff}] = {worst:.4f}", flush=True)
    assert worst > 0, "J(r) changes sign inside the cutoff!"
    print("0.4 PASS: no sign reversal within cutoff\n", flush=True)


def make_equilibrium_input(data_path, seed_base, fdt):
    gfc.MOMENT_CORRECTION = True
    gfc.MOMENT_FDT = fdt
    text = gfc.make_input(data_path, [(T_BATH, N_STEPS)], "fdt", seed_base=seed_base)
    # add per-sublattice spin temperatures to thermo output
    text = text.replace(
        "thermo_style custom step v_magz_fe v_magz_gd",
        "variable tfe equal c_mag_fe[6]\n"
        "variable tgd equal c_mag_gd[6]\n"
        "thermo_style custom step v_magz_fe v_magz_gd v_tfe v_tgd",
    )
    return text


def run_case(label, fdt):
    data_path = gfc.RUN_DIR / "fdt_test.data"
    gfc.RUN_DIR.mkdir(exist_ok=True)
    gfc.build_data_file(data_path)
    in_path = gfc.RUN_DIR / f"fdt_{label}.in"
    in_path.write_text(make_equilibrium_input(data_path, 424242, fdt))
    result = subprocess.run([str(gfc.LMP_EXE), "-in", str(in_path)],
                            cwd=str(gfc.RUN_DIR), capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"LAMMPS failed ({label}):\n{result.stdout[-1500:]}")
    rows = []
    in_table = False
    for line in result.stdout.splitlines():
        if re.match(r"\s*Step\s+v_magz_fe", line):
            in_table = True
            continue
        if in_table:
            p = line.split()
            if len(p) == 5 and re.match(r"^-?\d+$", p[0]):
                rows.append([float(v) for v in p])
            elif p and p[0] == "Loop":
                in_table = False
    half = [r for r in rows if r[0] >= N_STEPS / 2]
    tfe = sum(r[3] for r in half) / len(half)
    tgd = sum(r[4] for r in half) / len(half)
    return tfe, tgd


def test_fdt():
    print(f"0.2 FDT sublattice-temperature test, bath T = {T_BATH} K, "
          f"N = {4 * gfc.N_SIDE ** 3}", flush=True)
    for label, fdt in [("v1_no_mufdt", False), ("v2_mufdt", True)]:
        tfe, tgd = run_case(label, fdt)
        print(f"  {label}: T_spin(Fe) = {tfe:7.1f} K   T_spin(Gd) = {tgd:7.1f} K   "
              f"(Gd/bath = {tgd / T_BATH:.2f})", flush=True)
    print(f"  expectation: v1 Gd/bath ~ {gfc.MOM_FE / gfc.MOM_GD:.2f} (defect), "
          f"v2 Gd/bath ~ 1.00 (FDT-consistent)", flush=True)


if __name__ == "__main__":
    test_jr_sign()
    test_fdt()
