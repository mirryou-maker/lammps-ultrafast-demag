"""Regression inputs for the 2026-12-08 langevin/spin/ttm extension
(ttm/mod dispatch + te_table replay).

R1: production-style GdFeCo (3-stage fix ttm step profile, moment/FDT on),
    small N, run with the OLD and NEW binary -> thermo must be identical.
R2: single-stage constant T_e: (a) fix ttm with gamma_p=0 (T_e grid stays
    uniform/constant) vs (b) ttm-fix-ID NONE + constant te_table -> spin
    thermo must be identical (same spin RNG stream, same bath temperature).
"""
import os, sys, sys as _s
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ.setdefault("LMP_EXE", sys.executable)  # only to pass the import check
_s.path.insert(0, str(HERE.parents[1]))
import gdfeco_switching as gfc

gfc.N_SIDE = 5
gfc.MOMENT_CORRECTION = True
gfc.MOMENT_FDT = True
gfc.MOMENT_CORRECTION_MU_REF = gfc.MOM_FE
gfc.ALPHA_FE = gfc.ALPHA_GD = 0.01
gfc.RUN_DIR = HERE
data = HERE / "reg.data"
gfc.build_data_file(data, seed=12345)

r1 = gfc.make_input("reg.data", [(1100, 400), (550, 400), (300, 400)], "r1", seed_base=777)
(HERE / "r1.in").write_text(r1)

one = gfc.make_input("reg.data", [(900, 1200)], "r2", seed_base=777)
# (a) fix ttm with gamma_p=0 -> no e-ph exchange; uniform grid stays at 900 K
r2a = one.replace("3.5 1.0 1.0 1.0 0.0 100.0", "3.5 1.0 1.0 1e-12 0.0 100.0").replace("set 900\n", "set 900 outfile 600 te_r2a.out\n")
(HERE / "r2a.in").write_text(r2a)
# (b) no fix ttm at all; constant table
r2b = (one.replace(" 3 mu_fdt", " NONE mu_fdt")
          .replace(f"mu_fdt {gfc.MOMENT_CORRECTION_MU_REF}\n",
                   f"mu_fdt {gfc.MOMENT_CORRECTION_MU_REF} te_table te_const900.txt\n"))
r2b = "\n".join(l for l in r2b.splitlines() if not l.startswith("fix 3 all ttm"))
(HERE / "r2b.in").write_text(r2b + "\n")
(HERE / "te_const900.txt").write_text("# constant 900 K\n1 -1000 1000\n0.0 900\n1.0 900\n")
print("ok")
