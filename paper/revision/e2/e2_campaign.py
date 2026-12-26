"""E2 campaign driver: resumable, ledger-based, worker-sharded.

Each worker k of n runs jobs with index % n == k and appends to its own ledger
shard e2_ledger_w<k>.csv; jobs already present in ANY shard are skipped, so a
killed/timed-out worker can simply be restarted.

Usage (run host, from this directory):
  PYTHONHASHSEED=0 LMP_EXE=... python e2_campaign.py main --worker 0 --nworkers 12
  python e2_campaign.py status
"""
import argparse
import csv
import glob
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEY = ("arm", "eta", "bulk", "gp", "set", "alpha", "peak_Te", "dmult", "nside", "rep")


def jobs(stage):
    if stage == "main":
        # boundary-sensitive cells: literature damping, d around d_c(Te0)
        for te in (800.0, 1100.0, 1400.0, 1700.0, 2000.0):
            for d in (4.0, 5.0, 6.0):
                for rep in range(20):
                    yield dict(arm="frozen", eta=0.0, bulk=100, gp=20.0, te=te, d=d, rep=rep)
                    for eta in (0.0, 3.0, 6.0):
                        yield dict(arm="live", eta=eta, bulk=100, gp=20.0, te=te, d=d, rep=rep)
    elif stage == "sens":
        # lattice-model sensitivity on the headline-neighbour cell
        for rep in range(20):
            for bulk in (70, 140):
                yield dict(arm="live", eta=3.0, bulk=bulk, gp=20.0, te=1100.0, d=5.0, rep=rep)
            for gp in (5.0, 80.0):
                yield dict(arm="live", eta=3.0, bulk=100, gp=gp, te=1100.0, d=5.0, rep=rep)
    else:
        raise SystemExit(f"unknown stage {stage}")


def key_of(j):
    live = j["arm"] == "live"
    return (j["arm"], f"{j['eta']:g}" if live else "", str(j["bulk"]) if live else "",
            f"{j['gp']:g}" if live else "", "R", "0.01", f"{j['te']:g}", f"{j['d']:g}", "13",
            str(j["rep"]))


def done_keys():
    done = set()
    for f in glob.glob(str(HERE / "e2_ledger_w*.csv")):
        with open(f, newline="") as fh:
            for r in csv.DictReader(fh):
                done.add(tuple(r[k] for k in KEY))
    return done


def run(stage, worker, nworkers):
    done = done_keys()
    for i, j in enumerate(jobs(stage)):
        if i % nworkers != worker or key_of(j) in done:
            continue
        cmd = [sys.executable, str(HERE / "e2_gdfeco.py"), "one", "--arm", j["arm"],
               "--eta", str(j["eta"]), "--bulk", str(j["bulk"]), "--gp", str(j["gp"]),
               "--te", str(j["te"]), "--d", str(j["d"]), "--rep", str(j["rep"]),
               "--rundir", str(HERE / "runs"), "--ledger", str(HERE / f"e2_ledger_w{worker}.csv")]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            print(f"FAILED {j}: {r.stderr[-800:]}", flush=True)
        else:
            print(r.stdout.strip(), flush=True)


def status():
    total = {s: sum(1 for _ in jobs(s)) for s in ("main", "sens")}
    done = done_keys()
    for s, n in total.items():
        print(s, sum(1 for j in jobs(s) if key_of(j) in done), "/", n)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["main", "sens", "status"])
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--nworkers", type=int, default=1)
    a = ap.parse_args()
    status() if a.stage == "status" else run(a.stage, a.worker, a.nworkers)
