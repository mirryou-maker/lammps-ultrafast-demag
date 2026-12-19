"""EQ: the main GdFeCo studies re-run from a 300 K pre-equilibrated spin state (JMMM revision, 2026-12-19).

Why: R8 (lt_r8.py, R8_PLAN_2026-12-19.md) found that starting the pulse from the 300 K
equilibrium state instead of the perfectly ordered T = 0 state changes the switching
probability (pre-stated rule 2: pooled dP = +0.14 [+0.03, +0.25] at 20 ps). The user decided
(2026-12-19) to re-run the main studies from the 300 K state. Plan and decision rules:
EQ_PLAN_2026-12-19.md, committed before the runs.

Every run = the corresponding 20-ps run (lt_campaign.py campaign A / lt_scans.py S, C, Z, F:
frozen lattice, set R, cutoff 3.4 A, step profile, 20 ps after the pulse start) with the R8
equilibration in front of the pulse: 5 ps at 300 K with alpha = 0.1, then 2 ps at 300 K with
the run's production alpha (new noise seeds). All read-outs are measured from the pulse start.

Campaigns
  PD  phase diagram, T_e0 in {800..2900} (8) x d in {1..8} x 20 reps, production seeds.
      The 100 R8 runs (results/r8_ledger_*.csv) are the identical runs for their 5 cells
      (asserted in `test`), so they are counted as done and not repeated.
  S   1100 K, d = 6; alpha x {0.5, 0.75, 1.5}, K x {0.5, 0.75, 1.5}; seeds of lt_scans S.
  C   1100 K, d = 6; x_Gd in {0.18 .. 0.32}; seeds of lt_scans C.
  Z   800 K, d = 5 (P_eq = 0.55 in R8); N_side in {16, 18}; seeds formula of lt_scans Z.
  F   800 K, d = 5; B_z in {0.5, 10} T; seeds formula of lt_scans F.

Ledger: results/eq_ledger_w<k>.csv. Per run the full m_z(t) (equilibration included) is kept
in runs_eq/<label>/magz_all.csv.

Usage (from this directory):
  PYTHONHASHSEED=0 LMP_EXE=... python lt_eq.py run --worker k --nworkers n
  python lt_eq.py status
  LMP_EXE=... python lt_eq.py test     (builder identity vs lt_r8 + one short run per campaign type)
"""
import argparse
import csv
import glob
import subprocess
import time
from pathlib import Path

import lt_campaign as lt
from lt_campaign import gfc, p2, e2, HERE, STEPS_PER_PS, LAST

T_TOTAL = 20.0
T_EQ = 5.0
ALPHA_EQ = 0.1
T_SETTLE = 2.0
ALPHA0 = 0.01
ANISO0 = 5.0384e-5
XGD0 = 0.25
TES = [800.0, 1100.0, 1400.0, 1700.0, 2000.0, 2300.0, 2600.0, 2900.0]
DS = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]
XS = [0.18, 0.20, 0.22, 0.24, 0.26, 0.28, 0.30, 0.32]
ZF_CELL = (800.0, 5.0)

COLS = ["campaign", "param", "scale", "xgd", "nside", "bz", "peak_Te", "dmult", "rep", "seed",
        "cutoff", "t_total", "t_eq", "t_settle", "fe_start", "gd_start", "sw_prod_tend", "fe_tend",
        "gd_tend", "sw_prod_final", "fe_final", "gd_final", "fe_last2", "gd_last2", "sw_sign_last2",
        "fe_sign_stable", "wall_s"]


def job(**kw):
    j = dict(campaign="PD", param="", scale=1.0, xgd=XGD0, nside=13, bz=0.0, te=1100.0, d=6.0,
             rep=0, seed=0, cost=1.0)
    j.update(kw)
    return j


def jobs():
    out = []
    prod = lt.production_seeds()
    for rep in range(20):
        for te in TES:
            for d in DS:
                out.append(job(campaign="PD", te=te, d=d, rep=rep, seed=prod[(te, d, rep)]))
        for p in ("alpha", "K"):
            for s in (0.5, 0.75, 1.5):
                pi = 0 if p == "alpha" else 1
                seed = 91_000_000 + pi * 100_000 + int(round(s * 100)) * 1000 + rep    # = lt_scans S
                out.append(job(campaign="S", param=p, scale=s, rep=rep, seed=seed))
        for x in XS:
            seed = 40_000_000 + int(round(x * 1000)) * 1000 + rep                     # = lt_scans C
            out.append(job(campaign="C", xgd=x, rep=rep, seed=seed))
        for ns, c in ((16, 1.86), (18, 2.65)):
            seed = 70_000_000 + ns * 1000 + rep                                         # = lt_scans Z
            out.append(job(campaign="Z", nside=ns, te=ZF_CELL[0], d=ZF_CELL[1], rep=rep, seed=seed, cost=c))
        for bz in (0.5, 10.0):
            seed = 82_000_000 + int(round(bz * 10)) * 1000 + rep                        # = lt_scans F
            out.append(job(campaign="F", bz=bz, te=ZF_CELL[0], d=ZF_CELL[1], rep=rep, seed=seed))
    out.sort(key=lambda j: -j["cost"])          # stable: expensive first, then rep order
    return out


def key_of(j):
    return (j["campaign"], j["param"], f"{j['scale']:g}", f"{j['xgd']:g}", str(j["nside"]),
            f"{j['bz']:g}", f"{j['te']:g}", f"{j['d']:g}", str(j["rep"]))


def done_keys():
    done = set()
    for f in glob.glob(str(HERE / "results" / "eq_ledger_*.csv")):
        for r in csv.DictReader(open(f, newline="")):
            done.add((r["campaign"], r["param"], r["scale"], r["xgd"], r["nside"], r["bz"],
                      r["peak_Te"], r["dmult"], r["rep"]))
    for f in glob.glob(str(HERE / "results" / "r8_ledger_w*.csv")):      # identical PD runs
        for r in csv.DictReader(open(f, newline="")):
            done.add(("PD", "", "1", f"{XGD0:g}", "13", "0", r["peak_Te"], r["dmult"], r["rep"]))
    return done


def label_of(j):
    extra = {"PD": "", "S": f"_{j['param']}{j['scale']:g}", "C": f"_x{j['xgd']:g}",
             "Z": f"_ns{j['nside']}", "F": f"_B{j['bz']:g}"}[j["campaign"]]
    return f"eq{j['campaign']}{extra}_T{j['te']:g}_d{j['d']:g}_r{j['rep']}"


def build(j, t_total=T_TOTAL, t_eq=T_EQ, t_settle=T_SETTLE, label=None):
    """lt_scans.one input (frozen arm) with the R8 equilibration in front of the pulse."""
    p2.apply_set("R")
    assert gfc.MOMENT_CORRECTION and gfc.MOMENT_FDT, "set R must enable the moment correction"
    alpha = ALPHA0 * (j["scale"] if j["param"] == "alpha" else 1.0)
    gfc.ALPHA_FE = gfc.ALPHA_GD = ALPHA_EQ          # header fixes = equilibration stage
    gfc.ANISO_K = ANISO0 * (j["scale"] if j["param"] == "K" else 1.0)
    gfc.GD_FRACTION = j["xgd"]
    gfc.N_SIDE = j["nside"]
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

    base = gfc.make_input("alloy.data", [(300.0, neq0)] + sched, label or label_of(j), seed_base=seed)
    if j["bz"]:
        old = "precession/spin zeeman 0.0 0.0 0.0 1.0"
        assert old in base
        base = base.replace(old, f"precession/spin zeeman {j['bz']:g} 0.0 0.0 1.0")
    s = e2.build_input(base, "frozen", 0.0, 100, 20.0, False, seed_v=seed + 9)
    mu = gfc.MOMENT_CORRECTION_MU_REF
    assert f"fix 5 all moment/scale/spin {mu}" in s
    switch = (f"\n# ---- switch spin damping alpha_eq={ALPHA_EQ} -> alpha={alpha:g} ----\n"
              f"unfix 5\nunfix 4a\nunfix 4b\n"
              f"fix 4a fe langevin/spin/ttm {alpha:g} {seed + 21} 3 mu_fdt {mu}\n"
              f"fix 4b gd langevin/spin/ttm {alpha:g} {seed + 22} 3 mu_fdt {mu}\n"
              f"fix 5 all moment/scale/spin {mu}\n"
              f"run {nset}\n\n# ---- pulse ----\n")
    first_pulse = s.index("unfix 3\n")
    s = s[:first_pulse] + switch + s[first_pulse:]
    return s, neq0 + nset, n_total


def one(j, ledger, t_total=T_TOTAL, t_eq=T_EQ, t_settle=T_SETTLE, rundir="runs_eq"):
    s, n_pulse, n_total = build(j, t_total, t_eq, t_settle)
    rdir = HERE / rundir / label_of(j)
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
    row = dict(campaign=j["campaign"], param=j["param"], scale=f"{j['scale']:g}", xgd=f"{j['xgd']:g}",
               nside=j["nside"], bz=f"{j['bz']:g}", peak_Te=f"{j['te']:g}", dmult=f"{j['d']:g}",
               rep=j["rep"], seed=j["seed"], cutoff="3.4", t_total=f"{t_total:g}", t_eq=f"{t_eq:g}",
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


def test():
    import lt_r8
    # 1) PD builder == R8 builder for the R8 cells (same input text apart from the label)
    for te, d in lt_r8.CELLS:
        j = job(campaign="PD", te=te, d=d, rep=3, seed=lt.production_seeds()[(te, d, 3)])
        a = build(j, label="X")
        rj = dict(te=te, d=d, rep=3, seed=j["seed"])
        b = lt_r8.build(rj, lt_r8.T_TOTAL, lt_r8.T_EQ, lt_r8.T_SETTLE)
        sa = a[0].replace(label_of(j), "X")
        sb = b[0].replace(lt_r8.label_of(rj), "X")
        assert sa == sb and a[1:] == b[1:], f"PD builder differs from R8 for {te, d}"
    print("PD builder identical to R8 builder for the 5 R8 cells")
    # 2) parameter substitution checks
    s = build(job(campaign="S", param="alpha", scale=0.5, seed=1))[0]
    assert "langevin/spin/ttm 0.005 " in s and s.count("langevin/spin/ttm 0.1 ") == 2
    s = build(job(campaign="S", param="K", scale=1.5, seed=1))[0]
    assert "anisotropy 7.5576e-05" in s or "anisotropy 7.5576e-5" in s, "K x1.5 not applied"
    s = build(job(campaign="F", bz=10.0, te=800.0, d=5.0, seed=1))[0]
    assert "zeeman 10 0.0 0.0 1.0" in s
    print("S/F substitutions ok")
    # 3) short real runs: one per campaign type
    led = str(HERE / "results" / "eq_test_ledger.csv")
    for j in (job(campaign="PD", te=1100.0, d=1.0, seed=12345),
              job(campaign="S", param="alpha", scale=0.5, d=1.0, seed=12346),
              job(campaign="C", xgd=0.30, d=1.0, seed=12347),
              job(campaign="Z", nside=16, d=1.0, seed=12348),
              job(campaign="F", bz=10.0, d=1.0, seed=12349)):
        one(j, led, t_total=1.0, t_eq=0.4, t_settle=0.2, rundir="runs_eq_test")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "status", "test", "build"])
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--nworkers", type=int, default=1)
    a = ap.parse_args()
    (HERE / "results").mkdir(exist_ok=True)
    if a.cmd == "status":
        dk = done_keys()
        js = jobs()
        for c in ("PD", "S", "C", "Z", "F"):
            cj = [j for j in js if j["campaign"] == c]
            print(c, sum(1 for j in cj if key_of(j) in dk), "/", len(cj))
        raise SystemExit
    if a.cmd == "test":
        test()
        raise SystemExit
    if a.cmd == "build":                 # print the job count and total cost
        js = jobs()
        dk = done_keys()
        todo = [j for j in js if key_of(j) not in dk]
        print(len(js), "jobs,", len(todo), "to do, cost", round(sum(j["cost"] for j in todo), 1))
        raise SystemExit
    dk = done_keys()
    ledger = str(HERE / "results" / f"eq_ledger_w{a.worker}.csv")
    for i, j in enumerate(jobs()):
        if i % a.nworkers != a.worker or key_of(j) in dk:
            continue
        try:
            one(j, ledger)
        except Exception as ex:          # keep the worker alive; failed jobs rerun on resume
            print("FAILED", key_of(j), repr(ex)[:1500], flush=True)
