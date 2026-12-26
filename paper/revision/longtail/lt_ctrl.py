"""CTRL: pulse-free baseline and reversed-field runs for the 300 K start (JMMM revision, 2026-12-21).

Plan and decision rules: CTRL_PLAN_2026-12-21.md (written before these runs).

Every run is an `lt_eq.py` run (same builder, same read-outs, same ledger columns) with:
  N   no pulse: the T_e0 and T_e0/2 stages are held at 300 K (label T = 300, d = 5);
      N_side in {13, 16, 18} at B = 0, and B in {+0.5, +10, -0.5, -10} T at N_side = 13.
  Fm  pulse 800 K, d = 5 (the EQ F cell) with B along -z: B in {-0.5, -10} T.
A negative B means the field points along -z (antiparallel to the initial Fe direction); the
precession/spin direction vector is set to (0, 0, -1) with magnitude |B|.

Ledger: results/ctrl_ledger_w<k>.csv; runs in runs_ctrl/<label>/ (magz_all.csv kept).

Usage (from this directory):
  PYTHONHASHSEED=0 LMP_EXE=... python lt_ctrl.py run --worker k --nworkers n
  python lt_ctrl.py status | build
  LMP_EXE=... python lt_ctrl.py test
"""
import argparse
import csv
import glob

import lt_eq
from lt_campaign import HERE

N_CELLS = [(13, 0.0, 40, 1.0), (16, 0.0, 20, 1.86), (18, 0.0, 20, 2.65),
           (13, 0.5, 20, 1.0), (13, 10.0, 20, 1.0), (13, -0.5, 20, 1.0), (13, -10.0, 20, 1.0)]
FM_FIELDS = [-0.5, -10.0]
D_LABEL = 5.0


def jobs():
    out = []
    for ns, bz, n, cost in N_CELLS:
        for rep in range(n):
            seed = 96_000_000 + ns * 100_000 + (int(round(bz * 10)) + 200) * 100 + rep
            out.append(lt_eq.job(campaign="N", nside=ns, bz=bz, te=300.0, d=D_LABEL, rep=rep,
                                 seed=seed, cost=cost))
    for bz in FM_FIELDS:
        for rep in range(20):
            seed = 97_000_000 + int(round(-bz * 10)) * 1000 + rep
            out.append(lt_eq.job(campaign="Fm", bz=bz, te=lt_eq.ZF_CELL[0], d=lt_eq.ZF_CELL[1],
                                 rep=rep, seed=seed))
    seeds = [j["seed"] for j in out]
    assert len(seeds) == len(set(seeds)), "seed collision"
    out.sort(key=lambda j: -j["cost"])
    return out


def label_of(j):
    return f"ctrl{j['campaign']}_ns{j['nside']}_B{j['bz']:g}_T{j['te']:g}_d{j['d']:g}_r{j['rep']}"


_eq_build = lt_eq.build


def build(j, t_total=lt_eq.T_TOTAL, t_eq=lt_eq.T_EQ, t_settle=lt_eq.T_SETTLE, label=None):
    jj = dict(j)
    bz = j["bz"]
    jj["bz"] = abs(bz)
    s, n_pulse, n_total = _eq_build(jj, t_total, t_eq, t_settle, label=label or label_of(j))
    if bz < 0:
        old = f"precession/spin zeeman {abs(bz):g} 0.0 0.0 1.0"
        assert s.count(old) == 1
        s = s.replace(old, f"precession/spin zeeman {abs(bz):g} 0.0 0.0 -1.0")
    if j["campaign"] == "N":
        assert j["te"] == 300.0
        old = "2 2 2 set 150.0\n"
        assert s.count(old) == 1, "expected exactly one T_e0/2 stage"
        s = s.replace(old, "2 2 2 set 300.0\n")
        assert "set 150" not in s
    return s, n_pulse, n_total


# lt_eq.one() resolves build/label_of through its module globals
lt_eq.build = build
lt_eq.label_of = label_of


def key_of(j):
    return lt_eq.key_of(j)


def done_keys():
    done = set()
    for f in glob.glob(str(HERE / "results" / "ctrl_ledger_w*.csv")):
        for r in csv.DictReader(open(f, newline="")):
            done.add((r["campaign"], r["param"], r["scale"], r["xgd"], r["nside"], r["bz"],
                      r["peak_Te"], r["dmult"], r["rep"]))
    return done


def test():
    import re
    s = build(lt_eq.job(campaign="N", te=300.0, d=5.0, seed=1))[0]
    sets = re.findall(r"set (\S+)\n", s)
    assert sets and all(x == "300.0" for x in sets), sets
    s = build(lt_eq.job(campaign="N", bz=-10.0, te=300.0, d=5.0, seed=1))[0]
    assert "zeeman 10 0.0 0.0 -1.0" in s
    s = build(lt_eq.job(campaign="Fm", bz=-0.5, te=800.0, d=5.0, seed=1))[0]
    assert "zeeman 0.5 0.0 0.0 -1.0" in s and "set 400.0" in s and "set 800.0" in s
    # +z field input identical to EQ F apart from the label
    j = lt_eq.job(campaign="F", bz=10.0, te=800.0, d=5.0, seed=82_100_003, rep=3)
    a = build(j, label="X")[0]
    b = _eq_build(j, label="X")[0]
    assert a == b
    print("builder checks ok;", len(jobs()), "jobs")
    led = str(HERE / "results" / "ctrl_test_ledger.csv")
    for j in (lt_eq.job(campaign="N", bz=-10.0, te=300.0, d=1.0, seed=12345),
              lt_eq.job(campaign="Fm", bz=-0.5, te=800.0, d=1.0, seed=12346)):
        lt_eq.one(j, led, t_total=1.0, t_eq=0.4, t_settle=0.2, rundir="runs_ctrl_test")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "status", "test", "build"])
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--nworkers", type=int, default=1)
    a = ap.parse_args()
    (HERE / "results").mkdir(exist_ok=True)
    if a.cmd == "test":
        test()
        raise SystemExit
    js = jobs()
    dk = done_keys()
    if a.cmd in ("status", "build"):
        for c in ("N", "Fm"):
            cj = [j for j in js if j["campaign"] == c]
            print(c, sum(1 for j in cj if key_of(j) in dk), "/", len(cj))
        print("cost to do", round(sum(j["cost"] for j in js if key_of(j) not in dk), 1))
        raise SystemExit
    ledger = str(HERE / "results" / f"ctrl_ledger_w{a.worker}.csv")
    for i, j in enumerate(js):
        if i % a.nworkers != a.worker or key_of(j) in dk:
            continue
        try:
            lt_eq.one(j, ledger, rundir="runs_ctrl")
        except Exception as ex:
            print("FAILED", key_of(j), repr(ex)[:1500], flush=True)
