"""FIELD2: field study redone with the corrected field scale and the field on from the pulse start
(JMMM revision, 2026-12-22). Plan and decision rules: FIELD2_PLAN_2026-12-22.md (written before these runs).

Why: independent review 2026-12-22 (C1, C2, M1, M3).
  - LAMMPS precession/spin zeeman acts with 2 mu_B mu_i B (fix_precession_spin.cpp: gyro = 2 mub/hbar);
    the Larmor test (field_larmor.py) gives 53.75 GHz/T with moment/scale/spin 1.92 = 1.92 x 27.99 GHz/T.
    Nominal input = target / 2 (Zeeman energy exact; precession 0.96 x physical, the global mu_ref convention).
  - A field present during the 7-ps preparation changed the start state (-10 T: m_Fe < 0 in 12/20).
    Here the preparation is the B = 0 preparation for every arm; fix 1 is redefined at the pulse start.
  - All arms of one replica use the same seed and run on the same machine: identical start state and
    common random numbers after the pulse start (paired design, no machine-direction confound).

Campaigns (bz column = target field along z in T; nominal LAMMPS value = bz / 2):
  P   pulse 800 K, d = 5, bz in {0, +0.5, -0.5, +10, -10}, reps 0..39   (200 runs)
  Q   no pulse (stages held at 300 K, label T = 300, d = 5), same fields, reps 0..19   (100 runs)

Machine split by replica: ubuntu98 takes rep % 9 < 5, ubuntu94 the rest (all arms of a rep together).
Ledger: results/field2_ledger_<host>_w<k>.csv; runs in runs_field2/<label>/ (magz_all.csv kept).

Usage (from this directory):
  PYTHONHASHSEED=0 LMP_EXE=... python lt_field2.py run --host 98 --worker k --nworkers n
  python lt_field2.py status | build
  LMP_EXE=... python lt_field2.py test
"""
import argparse
import csv
import glob
import re

import lt_eq
from lt_campaign import HERE

FIELDS = [0.0, 0.5, -0.5, 10.0, -10.0]          # target field (T) along z
N_REP = {"P": 40, "Q": 20}
SEED0 = {"P": 98_100_000, "Q": 98_200_000}
D_LABEL = 5.0
NOMINAL_PER_TARGET = 0.5                        # LAMMPS zeeman value = target * 0.5


def host_of_rep(rep):
    return "98" if rep % 9 < 5 else "94"


def jobs():
    out = []
    for c in ("P", "Q"):
        for rep in range(N_REP[c]):
            for bz in FIELDS:
                te = lt_eq.ZF_CELL[0] if c == "P" else 300.0
                out.append(lt_eq.job(campaign=c, bz=bz, te=te, d=D_LABEL, rep=rep,
                                     seed=SEED0[c] + rep))
    keys = [lt_eq.key_of(j) for j in out]
    assert len(keys) == len(set(keys))
    out.sort(key=lambda j: (j["rep"], j["campaign"], FIELDS.index(j["bz"])))
    return out


def label_of(j):
    return f"f2{j['campaign']}_B{j['bz']:g}_T{j['te']:g}_d{j['d']:g}_r{j['rep']}"


_eq_build = lt_eq.build


def build(j, t_total=lt_eq.T_TOTAL, t_eq=lt_eq.T_EQ, t_settle=lt_eq.T_SETTLE, label=None):
    jj = dict(j)
    jj["bz"] = 0.0                                  # B = 0 preparation for every arm
    s, n_pulse, n_total = _eq_build(jj, t_total, t_eq, t_settle, label=label or label_of(j))
    m = re.findall(r"^fix 1 all precession/spin zeeman 0\.0 0\.0 0\.0 1\.0 (anisotropy .*)$", s, re.M)
    assert len(m) == 1, "expected one zero-field precession fix"
    bz = j["bz"]
    nom = abs(bz) * NOMINAL_PER_TARGET
    sign = "-1.0" if bz < 0 else "1.0"
    fix1 = f"fix 1 all precession/spin zeeman {nom:g} 0.0 0.0 {sign} {m[0]}\n"
    mark = "# ---- pulse ----\n"
    assert s.count(mark) == 1
    s = s.replace(mark, mark + f"# field on from the pulse start: target {bz:g} T, nominal {nom:g} T\n" + fix1)
    if j["campaign"] == "Q":
        assert j["te"] == 300.0
        old = "2 2 2 set 150.0\n"
        assert s.count(old) == 1, "expected exactly one T_e0/2 stage"
        s = s.replace(old, "2 2 2 set 300.0\n")
        assert "set 150" not in s
    return s, n_pulse, n_total


lt_eq.build = build          # lt_eq.one() resolves build/label_of through its module globals
lt_eq.label_of = label_of


def done_keys():
    done = set()
    for f in glob.glob(str(HERE / "results" / "field2_ledger_*.csv")):
        for r in csv.DictReader(open(f, newline="")):
            done.add((r["campaign"], r["param"], r["scale"], r["xgd"], r["nside"], r["bz"],
                      r["peak_Te"], r["dmult"], r["rep"]))
    return done


def test():
    p0 = build(lt_eq.job(campaign="P", bz=0.0, te=800.0, d=5.0, rep=0, seed=1))[0]
    p1 = build(lt_eq.job(campaign="P", bz=-10.0, te=800.0, d=5.0, rep=0, seed=1))[0]
    pre0, pre1 = p0.split("# ---- pulse ----")[0], p1.split("# ---- pulse ----")[0]
    assert pre0.replace("B0_", "B-10_") == pre1, "preparation must not depend on the field"
    assert "zeeman 5 0.0 0.0 -1.0 anisotropy" in p1
    assert "zeeman 0 0.0 0.0 1.0 anisotropy" in p0
    q = build(lt_eq.job(campaign="Q", bz=0.5, te=300.0, d=5.0, rep=0, seed=1))[0]
    assert "zeeman 0.25 0.0 0.0 1.0 anisotropy" in q
    assert all(x == "300.0" for x in re.findall(r"set (\S+)\n", q))
    js = jobs()
    print("builder checks ok;", len(js), "jobs;",
          {h: sum(1 for j in js if host_of_rep(j["rep"]) == h) for h in ("98", "94")})
    led = str(HERE / "results" / "field2_test_ledger.csv")
    for bz in (0.0, 10.0, -10.0):
        lt_eq.one(lt_eq.job(campaign="P", bz=bz, te=800.0, d=1.0, rep=0, seed=4242), led,
                  t_total=1.0, t_eq=0.4, t_settle=0.2, rundir="runs_field2_test")
    rows = list(csv.DictReader(open(led)))[-3:]
    starts = {(r["fe_start"], r["gd_start"]) for r in rows}
    print("start states:", starts, "final fe:", [r["fe_final"] for r in rows])
    assert len(starts) == 1, "arms of one seed must share the start state"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "status", "test", "build"])
    ap.add_argument("--host", choices=["98", "94"])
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
        for c in ("P", "Q"):
            cj = [j for j in js if j["campaign"] == c]
            print(c, sum(1 for j in cj if lt_eq.key_of(j) in dk), "/", len(cj))
        raise SystemExit
    assert a.host, "--host required for run"
    mine = [j for j in js if host_of_rep(j["rep"]) == a.host]
    ledger = str(HERE / "results" / f"field2_ledger_{a.host}_w{a.worker}.csv")
    for i, j in enumerate(mine):
        if i % a.nworkers != a.worker or lt_eq.key_of(j) in dk:
            continue
        try:
            lt_eq.one(j, ledger, rundir="runs_field2")
        except Exception as ex:
            print("FAILED", lt_eq.key_of(j), repr(ex)[:1500], flush=True)
