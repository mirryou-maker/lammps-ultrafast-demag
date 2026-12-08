"""E3 campaign: absorbed-energy scan of 2TM-driven GdFeCo switching (live
lattice, alpha 0.01, new equilibration protocol alpha_eq 0.1 5 ps -> alpha
0.01 2 ps settle -> 20 ps pulse stage).

Pilot (old protocol, 1 rep, JA22): E_abs 5e8 J/m^3 switched (T_e peak 1254 K),
1e9 demagnetized without switching (T_l 549 K at 20 ps).

Usage: PYTHONHASHSEED=0 LMP_EXE=... python e3_campaign.py run --worker k --nworkers n
       python e3_campaign.py status
Ledger shards e3_ledger_w<k>.csv; rerunning skips finished (tset, e_abs, rep).
"""
import argparse
import csv
import glob
import os
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import e3_gdfeco as e3                 # noqa: E402

TSETS = ["JA22", "VAMP"]
E_ABS = [3e8, 4e8, 5e8, 6e8, 7e8, 8e8]
REPS = 8


def jobs():
    # rep-major order so that every (tset, E) cell fills up evenly
    for rep in range(REPS):
        for ts in TSETS:
            for e in E_ABS:
                yield ts, e, rep


def done_keys():
    s = set()
    for f in glob.glob(str(HERE / "e3_ledger_w*.csv")):
        with open(f, newline="") as fh:
            for r in csv.DictReader(fh):
                s.add((r["tset"], r["e_abs"], r["rep"]))
    return s


def key(ts, e, rep):
    return (ts, f"{e:g}", str(rep))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "status"])
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--nworkers", type=int, default=1)
    a = ap.parse_args()
    d = done_keys()
    if a.cmd == "status":
        print(sum(1 for j in jobs() if key(*j) in d), "/", sum(1 for _ in jobs()))
        raise SystemExit
    for i, (ts, e, rep) in enumerate(jobs()):
        if i % a.nworkers != a.worker or key(ts, e, rep) in d:
            continue
        p = SimpleNamespace(tset=ts, e_abs=e, eta=0.0, bulk=100, alpha=0.01, nside=13, rep=rep,
                            t_eq=5.0, alpha_eq=0.1, t_settle=2.0, t_run=20.0,
                            rundir=str(HERE / "runs"),
                            ledger=str(HERE / f"e3_ledger_w{a.worker}.csv"))
        try:
            e3.one(p)
        except Exception as ex:      # keep the worker alive; failed jobs rerun on resume
            print("FAILED", ts, e, rep, ex, flush=True)
