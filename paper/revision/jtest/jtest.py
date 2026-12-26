"""J_FeFe sensitivity test (JMMM revision, 2026-12).

Production set R uses J1_FeFe = 0.01762 eV; Radu et al. Nature 472, 205
(2011) SI states J_Fe-Fe = 2.835e-21 J per link = 0.017695 eV (0.43% larger).
Question: does this 0.4% difference change any reported result?

Stage `sw`  : switching probability at the literature-damping boundary cells
              (where P is most sensitive), production protocol (frozen lattice,
              step T_e profile, set R, alpha 0.01, N=8788), 40 reps per cell,
              PAIRED: both J values use the same alloy configuration and seeds.
Stage `eq`  : equilibrium sublattice magnetization m_Fe(T), m_Gd(T) (constant
              T_e, alpha 0.1 for faster equilibration; equilibrium values do not
              depend on alpha) -> compensation and Curie shifts.

Usage: PYTHONHASHSEED=0 LMP_EXE=... python jtest.py sw|eq --worker k --nworkers n
       python jtest.py status
"""
import argparse
import csv
import glob
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # paper/
import gdfeco_switching as gfc            # noqa: E402
import phase2_campaign as p2              # noqa: E402

J_VALUES = {"prod": 0.01762, "radu": 2.835e-21 / 1.602176634e-19}
SW_CELLS = [(1100.0, 5.0), (1400.0, 5.0), (1400.0, 5.5)]
SW_REPS = 40
EQ_TEMPS = [100.0, 200.0, 250.0, 300.0, 400.0, 500.0, 600.0, 700.0]
EQ_STEPS, EQ_AVG_FROM = 75000, 50000       # 15 ps total, average over last 5 ps
COLS = ["stage", "jtag", "j1fefe", "peak_Te", "dmult", "rep", "seed", "switched",
        "final_fe", "final_gd", "mfe_avg", "mgd_avg"]


def jobs(stage):
    if stage == "sw":
        for te, d in SW_CELLS:
            for rep in range(SW_REPS):
                for jt in J_VALUES:
                    yield dict(stage="sw", jtag=jt, te=te, d=d, rep=rep)
    else:
        for t in EQ_TEMPS:
            for jt in J_VALUES:
                yield dict(stage="eq", jtag=jt, te=t, d=0.0, rep=0)


def key(j):
    return (j["stage"], j["jtag"], f"{j['te']:g}", f"{j['d']:g}", str(j["rep"]))


def done_keys():
    s = set()
    for f in glob.glob(str(HERE / "jtest_ledger_w*.csv")):
        with open(f, newline="") as fh:
            for r in csv.DictReader(fh):
                s.add((r["stage"], r["jtag"], r["peak_Te"], r["dmult"], r["rep"]))
    return s


def run_one(j, ledger):
    p2.apply_set("R")
    gfc.J1_FEFE = J_VALUES[j["jtag"]]
    gfc.N_SIDE = 13
    # seed key excludes jtag -> paired across the two J values
    seed = (abs(hash(("jtest", j["stage"], j["te"], j["d"], j["rep"]))) % 10_000_000) + 10_000_000
    label = f"jt_{j['stage']}_{j['jtag']}_T{j['te']:g}_d{j['d']:g}_r{j['rep']}"
    gfc.RUN_DIR = HERE / "runs"
    gfc.RUN_DIR.mkdir(exist_ok=True)
    data = gfc.RUN_DIR / f"{label}.data"
    gfc.build_data_file(data, seed=seed + 7)
    if j["stage"] == "sw":
        gfc.ALPHA_FE = gfc.ALPHA_GD = 0.01
        rows = gfc.run_case(data, p2.make_schedule(j["te"], j["d"]), label, seed_base=seed)
        sw, mfe, mgd = gfc.classify_switching(rows)
        mfe_avg = mgd_avg = ""
    else:
        gfc.ALPHA_FE = gfc.ALPHA_GD = 0.1
        rows = gfc.run_case(data, [(j["te"], EQ_STEPS)], label, seed_base=seed)
        tail = [r for r in rows if r[0] >= EQ_AVG_FROM]
        sw, mfe, mgd = 0, rows[-1][1], rows[-1][2]
        mfe_avg = f"{sum(r[1] for r in tail) / len(tail):.5f}"
        mgd_avg = f"{sum(r[2] for r in tail) / len(tail):.5f}"
    data.unlink(missing_ok=True)
    for ext in (".in",):
        Path(gfc.RUN_DIR / f"gdfeco_{label}{ext}").unlink(missing_ok=True)
    row = dict(stage=j["stage"], jtag=j["jtag"], j1fefe=f"{J_VALUES[j['jtag']]:.6f}",
               peak_Te=f"{j['te']:g}", dmult=f"{j['d']:g}", rep=j["rep"], seed=seed,
               switched=int(sw), final_fe=f"{mfe:.4f}", final_gd=f"{mgd:.4f}",
               mfe_avg=mfe_avg, mgd_avg=mgd_avg)
    new = not Path(ledger).exists()
    with open(ledger, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        if new:
            w.writeheader()
        w.writerow(row)
    print(row, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["sw", "eq", "status"])
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--nworkers", type=int, default=1)
    a = ap.parse_args()
    if a.stage == "status":
        d = done_keys()
        for s in ("eq", "sw"):
            print(s, sum(1 for j in jobs(s) if key(j) in d), "/", sum(1 for _ in jobs(s)))
        raise SystemExit
    if os.environ.get("PYTHONHASHSEED") != "0":
        raise SystemExit("set PYTHONHASHSEED=0")
    done = done_keys()
    for i, j in enumerate(jobs(a.stage)):
        if i % a.nworkers == a.worker and key(j) not in done:
            try:
                run_one(j, str(HERE / f"jtest_ledger_w{a.worker}.csv"))
            except Exception as e:      # keep the worker alive; failed jobs rerun on resume
                print("FAILED", j, e, flush=True)
