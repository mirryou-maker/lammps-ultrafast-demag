"""Final-code (v2: moment/scale/spin + FDT noise) recompute of two Results
sections that main.tex previously reported from the pre-FDT v1 code:
  (A) sublattice demagnetization time constants tau_Fe, tau_Gd at the
      confirmed strong-switching headline condition (set R literature
      params, alpha_t=0.01, Te0=800K, d=7 -- full_a001 winner, P=1.00)
  (B) composition sweep (Gd fraction) at the same condition

Stage 'tau': n=20 replicas, full per-step m_z(t) saved for exponential
fitting and for the transient-ferromagnetic-state (same-sign interval)
reanalysis (S4).
Stage 'comp': Gd fraction x in {0.18,0.20,0.22,0.24,0.26,0.28,0.30,0.32},
n=20 each, switched/not only (no full trajectory needed).

Usage: LMP_EXE=... python gdfeco_tau_composition.py tau|comp [P2_WORKERS] [P2_WORKER]
"""
import csv
import os
import sys
from pathlib import Path

import gdfeco_switching as gfc

HERE = Path(__file__).resolve().parent
TE0, DMULT = 1100.0, 6.0   # set R headline: strong + saturated switching (P=1.00, n=20)
ALPHA = 0.01
J1_FEFE_R, MOM_FE_R = 0.01762, 1.92   # set R (Radu/Ostler literature)


def make_schedule(te, d):
    base = int(1000 * d)
    hold = int(2000 * d)
    return [(te, base), (te / 2.0, base), (300.0, hold)]


def apply_set_r():
    gfc.J1_FEFE = J1_FEFE_R
    gfc.MOM_FE = MOM_FE_R
    gfc.MOMENT_CORRECTION_MU_REF = MOM_FE_R
    gfc.MOMENT_CORRECTION = True
    gfc.MOMENT_FDT = True
    gfc.ALPHA_FE = gfc.ALPHA_GD = ALPHA


def run_tau(rep, out_dir):
    apply_set_r()
    gfc.N_SIDE = 13
    gfc.GD_FRACTION = 0.25
    seed = 30_000_000 + rep
    label = f"tau_r{rep}"
    data_path = gfc.RUN_DIR / f"{label}.data"
    gfc.build_data_file(data_path, seed=seed + 7)
    rows = gfc.run_case(data_path, make_schedule(TE0, DMULT), label, seed_base=seed)
    with open(out_dir / f"tau_traj_{rep}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["step", "time_ps", "magz_fe", "magz_gd"])
        for step, mfe, mgd in rows:
            w.writerow([step, step * gfc.DT, mfe, mgd])
    switched, mfeF, mgdF = gfc.classify_switching(rows)
    return dict(rep=rep, switched=int(switched), final_fe=f"{mfeF:.4f}", final_gd=f"{mgdF:.4f}")


def run_comp(x, rep):
    apply_set_r()
    gfc.N_SIDE = 13
    gfc.GD_FRACTION = x
    seed = 40_000_000 + int(round(x * 1000)) * 1000 + rep
    label = f"comp_x{x:g}_r{rep}"
    data_path = gfc.RUN_DIR / f"{label}.data"
    gfc.build_data_file(data_path, seed=seed + 7)
    rows = gfc.run_case(data_path, make_schedule(TE0, DMULT), label, seed_base=seed)
    switched, mfeF, mgdF = gfc.classify_switching(rows)
    return dict(x=f"{x:g}", rep=rep, switched=int(switched),
                final_fe=f"{mfeF:.4f}", final_gd=f"{mgdF:.4f}")


def main():
    stage = sys.argv[1]
    nw = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    wk = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    gfc.RUN_DIR.mkdir(exist_ok=True)

    if stage == "tau":
        out_dir = HERE / "tau_trajectories"
        out_dir.mkdir(exist_ok=True)
        ledger = HERE / f"tau_ledger_w{wk}.csv" if nw > 1 else HERE / "tau_ledger.csv"
        done = set()
        if ledger.exists():
            done = {r["rep"] for r in csv.DictReader(open(ledger))}
        else:
            with open(ledger, "w", newline="") as f:
                csv.writer(f).writerow(["rep", "switched", "final_fe", "final_gd"])
        todo = [r for r in range(20) if r % nw == wk and str(r) not in done]
        print(f"tau: {len(todo)} reps to do", flush=True)
        for r in todo:
            row = run_tau(r, out_dir)
            with open(ledger, "a", newline="") as f:
                csv.writer(f).writerow([row["rep"], row["switched"], row["final_fe"], row["final_gd"]])
            print(f"  rep {r}: {'SW' if row['switched'] else '--'}", flush=True)
        print("tau stage complete", flush=True)

    elif stage == "comp":
        ledger = HERE / f"comp_ledger_w{wk}.csv" if nw > 1 else HERE / "comp_ledger.csv"
        done = set()
        if ledger.exists():
            for r in csv.DictReader(open(ledger)):
                done.add((r["x"], r["rep"]))
        else:
            with open(ledger, "w", newline="") as f:
                csv.writer(f).writerow(["x", "rep", "switched", "final_fe", "final_gd"])
        xs = [0.18, 0.20, 0.22, 0.24, 0.26, 0.28, 0.30, 0.32]
        jobs = [(x, r) for x in xs for r in range(20)]
        todo = [(x, r) for i, (x, r) in enumerate(jobs)
                if i % nw == wk and (f"{x:g}", str(r)) not in done]
        print(f"comp: {len(todo)} runs to do", flush=True)
        for x, r in todo:
            row = run_comp(x, r)
            with open(ledger, "a", newline="") as f:
                csv.writer(f).writerow([row["x"], row["rep"], row["switched"],
                                          row["final_fe"], row["final_gd"]])
            print(f"  x={x:g} rep{r}: {'SW' if row['switched'] else '--'}", flush=True)
        print("comp stage complete", flush=True)
    else:
        raise SystemExit(f"unknown stage {stage}")


if __name__ == "__main__":
    main()
