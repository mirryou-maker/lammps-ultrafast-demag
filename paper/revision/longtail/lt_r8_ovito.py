"""Re-run one R8/EQ headline run (1100 K, d = 6, rep 0, 300 K start) with a per-atom spin dump
for the OVITO rendering (main-text microscopic figure). JMMM revision, 2026-12-21.

The input is built by lt_r8.build() exactly as for the ledger run; only a compute
property/atom + dump (every 1000 steps = 0.2 ps, from the pulse start) is inserted before the
pulse, which does not change the dynamics. The run is accepted only if its m_z(t) reproduces the
ledger run (runs_r8/r8_eq_T1100_d6_r0/magz_all.csv) to <= 1e-6 at every printed step.

Usage (iREMB compute node): PYTHONHASHSEED=0 LMP_EXE=... python lt_r8_ovito.py
Output: runs_r8_ovito/r8_eq_T1100_d6_r0/{ovito_eq.dump, magz_all.csv, check.txt}
"""
import csv
import subprocess
from pathlib import Path

import lt_r8
from lt_campaign import gfc

HERE = Path(__file__).resolve().parent
REP = 0


def main():
    prod = lt_r8.lt.production_seeds()
    j = dict(te=1100.0, d=6.0, rep=REP, seed=prod[(1100.0, 6.0, REP)])
    s, n_pulse, n_total = lt_r8.build(j, lt_r8.T_TOTAL, lt_r8.T_EQ, lt_r8.T_SETTLE)
    ref_in = (HERE / "runs_r8" / lt_r8.label_of(j) / "in.lt").read_text()
    assert s.replace("\r\n", "\n") == ref_in.replace("\r\n", "\n"), "built input differs from the ledger run's in.lt"
    dump = ("compute outsp all property/atom spx spy spz\n"
            "dump 9 all custom 1000 ovito_eq.dump id type x y z c_outsp[1] c_outsp[2] c_outsp[3]\n"
            "dump_modify 9 sort id first yes\n")
    s = s.replace("\n# ---- pulse ----\n", "\n# ---- pulse ----\n" + dump, 1)
    assert "dump 9" in s
    rdir = HERE / "runs_r8_ovito" / lt_r8.label_of(j)
    rdir.mkdir(parents=True, exist_ok=True)
    gfc.build_data_file(rdir / "alloy.data", seed=j["seed"] + 7)
    (rdir / "in.lt").write_text(s)
    r = subprocess.run([str(gfc.LMP_EXE), "-in", "in.lt", "-log", "log.lammps"], cwd=rdir,
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(r.stdout[-2000:])
    rows = gfc.parse_thermo(r.stdout)
    (rdir / "magz_all.csv").write_text("step,mz_fe,mz_gd\n" + "".join(f"{a},{b},{c}\n" for a, b, c in rows))
    ref = {}
    for x in csv.DictReader(open(HERE / "runs_r8" / lt_r8.label_of(j) / "magz_all.csv", newline="")):
        ref.setdefault(int(x["step"]), (float(x["mz_fe"]), float(x["mz_gd"])))
    new = {}
    for st, a, b in rows:
        new.setdefault(int(st), (float(a), float(b)))
    common = sorted(set(ref) & set(new))
    dev = max(max(abs(ref[k][0] - new[k][0]), abs(ref[k][1] - new[k][1])) for k in common)
    msg = f"steps compared {len(common)} (ref {len(ref)}, new {len(new)}); max |dm_z| = {dev:.3e}"
    (rdir / "check.txt").write_text(msg + "\n")
    print(msg)
    if dev > 1e-6 or len(common) != len(ref):
        raise SystemExit("re-run does not reproduce the ledger run")


if __name__ == "__main__":
    main()
