"""R8: campaign-A runs started from a 300 K pre-equilibrated spin state (JMMM revision, 2026-12-19).

Why: the production GdFeCo runs start from a perfectly ordered T = 0 spin state and the
pulse begins at step 0 (independent review M6). The plan and the decision rules are in
R8_PLAN_2026-12-19.md, committed before the runs were submitted.

Each run is a campaign-A run (lt_campaign.py: frozen lattice, set R, alpha 0.01, cutoff
3.4 A, N_side 13, step profile, 20 ps after the pulse start, production seeds) with an
equilibration in front of the pulse, as in E3 (e3_gdfeco.py): 5 ps at 300 K with
alpha = 0.1, then 2 ps at 300 K with alpha = 0.01 (new noise seeds). All read-outs are
measured from the pulse start, so the ledger columns match lt_ledger_A_*.csv.

Usage (from this directory):
  PYTHONHASHSEED=0 LMP_EXE=... python lt_r8.py run --worker k --nworkers n
  python lt_r8.py status
  LMP_EXE=... python lt_r8.py test        (short smoke test: 0.4+0.2 ps equilibration, 1 ps pulse)
"""
import argparse
import csv
import glob
import subprocess
import time
from pathlib import Path

import lt_campaign as lt
from lt_campaign import gfc, p2, e2, HERE, STEPS_PER_PS, LAST

CELLS = [(800.0, 5.0), (800.0, 6.0), (1100.0, 3.0), (1100.0, 6.0), (2600.0, 7.0)]
N_REP = 20
T_TOTAL = 20.0      # ps after the pulse start
T_EQ = 5.0          # ps at alpha_eq
ALPHA_EQ = 0.1
T_SETTLE = 2.0      # ps at the production alpha
ALPHA = 0.01

COLS = ["campaign", "arm", "peak_Te", "dmult", "rep", "seed", "cutoff", "t_total", "t_eq",
        "t_settle", "fe_start", "gd_start", "sw_prod_tend", "fe_tend", "gd_tend", "sw_prod_final",
        "fe_final", "gd_final", "fe_last2", "gd_last2", "sw_sign_last2", "fe_sign_stable", "wall_s"]


def jobs():
    prod = lt.production_seeds()
    for rep in range(N_REP):
        for te, d in CELLS:
            yield dict(te=te, d=d, rep=rep, seed=prod[(te, d, rep)])


def key_of(j):
    return (f"{j['te']:g}", f"{j['d']:g}", str(j["rep"]))


def done_keys():
    done = set()
    for f in glob.glob(str(HERE / "results" / "r8_ledger_*.csv")):
        for r in csv.DictReader(open(f, newline="")):
            done.add((r["peak_Te"], r["dmult"], r["rep"]))
    return done


def label_of(j):
    return f"r8_eq_T{j['te']:g}_d{j['d']:g}_r{j['rep']}"


def build(j, t_total, t_eq, t_settle):
    """Campaign-A input with the E3 equilibration in front of the pulse."""
    p2.apply_set("R")
    assert gfc.MOMENT_CORRECTION and gfc.MOMENT_FDT, "set R must enable the moment correction"
    gfc.ALPHA_FE = gfc.ALPHA_GD = ALPHA_EQ          # header fixes = equilibration stage
    gfc.N_SIDE = 13
    gfc.CUTOFF = 3.4
    te, d, seed = j["te"], j["d"], j["seed"]
    base_steps = int(1000 * d)                      # = p2.make_schedule
    n_total = int(round(t_total * STEPS_PER_PS))
    hold = n_total - 2 * base_steps
    assert hold >= int(2000 * d) or t_total < T_TOTAL
    sched = [(te, base_steps), (te / 2.0, base_steps), (300.0, hold)]
    assert p2.make_schedule(te, d)[:2] == sched[:2]
    neq0 = int(round(t_eq * STEPS_PER_PS))
    nset = int(round(t_settle * STEPS_PER_PS))
    assert neq0 % 40 == 0 and nset % 40 == 0

    base = gfc.make_input("alloy.data", [(300.0, neq0)] + sched, label_of(j), seed_base=seed)
    s = e2.build_input(base, "frozen", 0.0, 100, 20.0, False, seed_v=seed + 9)
    mu = gfc.MOMENT_CORRECTION_MU_REF
    assert f"fix 5 all moment/scale/spin {mu}" in s
    # after the alpha_eq stage: switch both baths to the production alpha (moment/scale/spin
    # must stay the LAST spin fix, so it is re-created after them) and settle at 300 K
    switch = (f"\n# ---- switch spin damping alpha_eq={ALPHA_EQ} -> alpha={ALPHA} ----\n"
              f"unfix 5\nunfix 4a\nunfix 4b\n"
              f"fix 4a fe langevin/spin/ttm {ALPHA} {seed + 21} 3 mu_fdt {mu}\n"
              f"fix 4b gd langevin/spin/ttm {ALPHA} {seed + 22} 3 mu_fdt {mu}\n"
              f"fix 5 all moment/scale/spin {mu}\n"
              f"run {nset}\n\n# ---- pulse ----\n")
    first_pulse = s.index("unfix 3\n")              # the first stage change = pulse start
    s = s[:first_pulse] + switch + s[first_pulse:]
    return s, neq0 + nset, n_total


def one(j, ledger, t_total=T_TOTAL, t_eq=T_EQ, t_settle=T_SETTLE):
    s, n_pulse, n_total = build(j, t_total, t_eq, t_settle)
    rdir = HERE / "runs_r8" / label_of(j)
    rdir.mkdir(parents=True, exist_ok=True)
    data = rdir / "alloy.data"
    gfc.build_data_file(data, seed=j["seed"] + 7)
    (rdir / "in.lt").write_text(s)
    t0 = time.time()
    r = subprocess.run([str(gfc.LMP_EXE), "-in", "in.lt", "-log", "log.lammps"], cwd=rdir,
                       capture_output=True, text=True)
    wall = time.time() - t0
    if r.returncode != 0:
        raise RuntimeError(f"LAMMPS failed in {rdir}:\n{r.stdout[-1500:]}")
    allrows = gfc.parse_thermo(r.stdout)
    (rdir / "magz_all.csv").write_text("step,mz_fe,mz_gd\n" +
                                        "".join(f"{a},{b},{c}\n" for a, b, c in allrows))
    # parse_thermo restarts the table at each run; keep one row per step, pulse stage only
    seen, rows = set(), []
    for st, a, b in allrows:
        if st >= n_pulse and st not in seen:
            seen.add(st)
            rows.append((st - n_pulse, a, b))
    if not rows or rows[0][0] != 0 or rows[-1][0] != n_total:
        raise RuntimeError(f"incomplete thermo in {rdir}: {rows[:1]} .. {rows[-1:]}")
    data.unlink(missing_ok=True)
    (rdir / "log.lammps").unlink(missing_ok=True)

    step_tend = int(4000 * j["d"])
    rows_tend = [x for x in rows if x[0] <= step_tend]
    sw_t, fe_t, gd_t = gfc.classify_switching(rows_tend)
    sw_f, fe_f, gd_f = gfc.classify_switching(rows)
    last = [x for x in rows if x[0] >= n_total - LAST * STEPS_PER_PS]
    fe_l = sum(x[1] for x in last) / len(last)
    gd_l = sum(x[2] for x in last) / len(last)
    fe0, gd0 = rows[0][1], rows[0][2]
    stable = all(x[1] * fe_l > 0 for x in last)
    sw_sign = int(fe_l * fe0 < 0 and gd_l * gd0 < 0 and stable)
    row = dict(campaign="R8", arm="eq", peak_Te=f"{j['te']:g}", dmult=f"{j['d']:g}", rep=j["rep"],
               seed=j["seed"], cutoff="3.4", t_total=f"{t_total:g}", t_eq=f"{t_eq:g}",
               t_settle=f"{t_settle:g}", fe_start=f"{fe0:.4f}", gd_start=f"{gd0:.4f}",
               sw_prod_tend=int(sw_t), fe_tend=f"{fe_t:.4f}", gd_tend=f"{gd_t:.4f}",
               sw_prod_final=int(sw_f), fe_final=f"{fe_f:.4f}", gd_final=f"{gd_f:.4f}",
               fe_last2=f"{fe_l:.4f}", gd_last2=f"{gd_l:.4f}", sw_sign_last2=sw_sign,
               fe_sign_stable=int(stable), wall_s=f"{wall:.0f}")
    new = not Path(ledger).exists()
    with open(ledger, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        if new:
            w.writeheader()
        w.writerow(row)
    print(row, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "status", "test"])
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--nworkers", type=int, default=1)
    a = ap.parse_args()
    (HERE / "results").mkdir(exist_ok=True)
    if a.cmd == "status":
        dk = done_keys()
        js = list(jobs())
        print("R8", sum(1 for j in js if key_of(j) in dk), "/", len(js))
        raise SystemExit
    if a.cmd == "test":
        j = dict(te=1100.0, d=1.0, rep=0, seed=12345)
        one(j, str(HERE / "results" / "r8_test_ledger.csv"), t_total=1.0, t_eq=0.4, t_settle=0.2)
        raise SystemExit
    dk = done_keys()
    ledger = str(HERE / "results" / f"r8_ledger_w{a.worker}.csv")
    for i, j in enumerate(jobs()):
        if i % a.nworkers != a.worker or key_of(j) in dk:
            continue
        try:
            one(j, ledger)
        except Exception as ex:          # keep the worker alive; failed jobs rerun on resume
            print("FAILED", key_of(j), repr(ex)[:1500], flush=True)
