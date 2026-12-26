"""Long-tail re-runs (JMMM revision, 2026-12-09).

Why: the production switching criterion (both sublattices reversed in sign AND
|m_z| > 0.2 at the run end t_end = 0.8 d ps) mixes "did the order parameter
reverse" with "has |m_Gd| recovered past 0.2 by t_end". In E2 every run at
T_e0 >= 1100 K, d = 4-6 had both sublattices sign-reversed while P_prod ranged
0-1. These re-runs extend the final 300 K stage so that every run lasts
T_TOTAL ps, which lets the final state be judged after recovery.

Campaign A: production phase diagram (frozen lattice, R set, alpha=0.01,
  nside=13, cutoff 3.4 A), T_e0 in {800..2900} (8) x d in {2..8} x 20 reps,
  with the SAME per-run seeds as the production ledger (phase2 stage
  full_a001), so the first 0.8 d ps repeat the production run's schedule.
Campaign B: E2 (frozen vs moving lattice) with the exchange cutoff lowered from
  3.4 A to 3.0 A (between the fcc shells at 2.546 A and 3.6 A, so second-shell
  pairs no longer cross the cutoff when the lattice moves; the frozen arm has
  identical neighbour shells either way), E2 seeds (from the E2 ledger), long
  tail. The moving-lattice arms also write the mean coordination within 3.0 A
  and 3.4 A (coord.txt) to quantify cutoff crossings.

Per run the ledger stores: production classification at t_end = 0.8 d ps,
production classification at T_TOTAL, last-2-ps averages, and the E3 sign
criterion (both averaged m_z reversed in sign, no m_z,Fe sign change in the
window). The full m_z time series is kept in runs/<label>/magz.csv.

Usage (from this directory; PYTHONHASHSEED irrelevant, seeds come from ledgers):
  LMP_EXE=... python lt_campaign.py run A --worker k --nworkers n [--shard tag]
  python lt_campaign.py status
  python lt_campaign.py one A --te 1100 --d 5 --rep 0 --t-total 1.5   (test)
"""
import argparse
import csv
import glob
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAPER = HERE.parents[1]
sys.path.insert(0, str(PAPER))
sys.path.insert(0, str(PAPER / "revision" / "e2"))
import gdfeco_switching as gfc          # noqa: E402
import phase2_campaign as p2            # noqa: E402
import e2_gdfeco as e2                  # noqa: E402

T_TOTAL = 20.0            # ps, every run
LAST = 2.0                # ps, averaging window for the final state
STEPS_PER_PS = int(round(1.0 / gfc.DT))
CUT = {"A": 3.4, "B": 3.0}

COLS = ["campaign", "arm", "eta", "bulk", "gp", "peak_Te", "dmult", "rep", "seed", "cutoff",
        "t_total", "sw_prod_tend", "fe_tend", "gd_tend", "sw_prod_final", "fe_final", "gd_final",
        "fe_last2", "gd_last2", "sw_sign_last2", "fe_sign_stable", "tl_final", "coord30", "coord34",
        "wall_s"]


# ---------------------------------------------------------------- seeds
def production_seeds():
    """(te, d, rep) -> seed from the production phase-2 ledgers (stage full_a001, R)."""
    s = {}
    for f in ["phase2_ledger.csv", "phase2_ledger_h98.csv"] + [f"phase2_ledger_w{k}.csv" for k in range(4)]:
        fp = PAPER / f
        if not fp.exists():
            continue
        for r in csv.DictReader(open(fp, newline="")):
            if (r["stage"], r["set"], r["alpha"], r["nside"]) == ("full_a001", "R", "0.01", "13"):
                k = (float(r["peak_Te"]), float(r["dmult"]), int(r["rep"]))
                if k in s and s[k] != int(r["seed"]):
                    raise SystemExit(f"conflicting production seeds for {k}")
                s[k] = int(r["seed"])
    return s


def e2_seeds():
    s = {}
    for r in csv.DictReader(open(PAPER / "revision" / "e2" / "results" / "e2_merged.csv", newline="")):
        k = (float(r["peak_Te"]), float(r["dmult"]), int(r["rep"]))
        if k in s and s[k] != int(r["seed"]):
            raise SystemExit(f"E2 seeds not paired for {k}")
        s[k] = int(r["seed"])
    return s


# ---------------------------------------------------------------- jobs
def jobs(camp):
    if camp == "A":
        for rep in range(20):
            for te in (800.0, 1100.0, 1400.0, 1700.0, 2000.0, 2300.0, 2600.0, 2900.0):
                for d in (2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0):
                    yield dict(campaign="A", arm="frozen", eta=0.0, bulk=100, gp=20.0, te=te, d=d, rep=rep)
    elif camp == "B":
        for rep in range(20):
            for te in (800.0, 1100.0, 1400.0, 1700.0, 2000.0):
                for d in (4.0, 5.0, 6.0):
                    for arm, eta in (("live", 0.0), ("live", 3.0), ("live", 6.0), ("frozen", 0.0)):
                        yield dict(campaign="B", arm=arm, eta=eta, bulk=100, gp=20.0, te=te, d=d, rep=rep)
    else:
        raise SystemExit(f"unknown campaign {camp}")


def key_of(j):
    return (j["campaign"], j["arm"], f"{j['eta']:g}" if j["arm"] == "live" else "",
            f"{j['te']:g}", f"{j['d']:g}", str(j["rep"]))


def done_keys():
    done = set()
    for f in glob.glob(str(HERE / "results" / "lt_ledger_*.csv")):
        for r in csv.DictReader(open(f, newline="")):
            done.add((r["campaign"], r["arm"], r["eta"], r["peak_Te"], r["dmult"], r["rep"]))
    return done


# ---------------------------------------------------------------- one run
def label_of(j):
    tag = j["arm"] + (f"_eta{j['eta']:g}" if j["arm"] == "live" else "")
    return f"lt{j['campaign']}_{tag}_T{j['te']:g}_d{j['d']:g}_r{j['rep']}"


def one(j, seed, t_total, ledger):
    p2.apply_set("R")
    gfc.ALPHA_FE = gfc.ALPHA_GD = 0.01
    gfc.N_SIDE = 13
    gfc.CUTOFF = CUT[j["campaign"]]
    te, d = j["te"], j["d"]
    base_steps = int(1000 * d)                      # = p2.make_schedule
    n_total = int(round(t_total * STEPS_PER_PS))
    hold = n_total - 2 * base_steps
    assert hold >= int(2000 * d), "t_total shorter than the production schedule"
    sched = [(te, base_steps), (te / 2.0, base_steps), (300.0, hold)]
    assert p2.make_schedule(te, d)[:2] == sched[:2]

    rdir = HERE / "runs" / label_of(j)
    rdir.mkdir(parents=True, exist_ok=True)
    data = rdir / "alloy.data"
    gfc.build_data_file(data, seed=seed + 7)
    base = gfc.make_input("alloy.data", sched, label_of(j), seed_base=seed)
    s = e2.build_input(base, j["arm"], j["eta"], j["bulk"], j["gp"], False, seed_v=seed + 9)
    if j["arm"] == "live":
        s = s.replace("thermo 40\n",
                      "compute c30 all coord/atom cutoff 3.0\ncompute c34 all coord/atom cutoff 3.4\n"
                      "compute k30 all reduce ave c_c30\ncompute k34 all reduce ave c_c34\n"
                      "fix coord all ave/time 400 1 400 c_k30 c_k34 file coord.txt\nthermo 40\n", 1)
    (rdir / "in.lt").write_text(s)

    t0 = time.time()
    r = subprocess.run([str(gfc.LMP_EXE), "-in", "in.lt", "-log", "log.lammps"], cwd=rdir,
                       capture_output=True, text=True)
    wall = time.time() - t0
    if r.returncode != 0:
        raise RuntimeError(f"LAMMPS failed in {rdir}:\n{r.stdout[-1500:]}")
    rows = gfc.parse_thermo(r.stdout)
    if rows[-1][0] != n_total:
        raise RuntimeError(f"incomplete thermo in {rdir}: last step {rows[-1][0]} != {n_total}")
    (rdir / "magz.csv").write_text("step,mz_fe,mz_gd\n" + "".join(f"{a},{b},{c}\n" for a, b, c in rows))
    data.unlink(missing_ok=True)

    step_tend = int(4000 * d)                       # production run end (0.8 d ps)
    rows_tend = [x for x in rows if x[0] <= step_tend]
    assert rows_tend[-1][0] == step_tend
    sw_t, fe_t, gd_t = gfc.classify_switching(rows_tend)
    sw_f, fe_f, gd_f = gfc.classify_switching(rows)
    last = [x for x in rows if x[0] >= n_total - LAST * STEPS_PER_PS]
    fe_l = sum(x[1] for x in last) / len(last)
    gd_l = sum(x[2] for x in last) / len(last)
    fe0, gd0 = rows[0][1], rows[0][2]
    stable = all(x[1] * fe_l > 0 for x in last)
    sw_sign = int(fe_l * fe0 < 0 and gd_l * gd0 < 0 and stable)

    tl = [l.split() for l in (rdir / "tl.txt").read_text().splitlines() if l and l[0] != "#"]
    c30 = c34 = ""
    if (rdir / "coord.txt").exists():
        cr = [l.split() for l in (rdir / "coord.txt").read_text().splitlines() if l and l[0] != "#"]
        if cr:
            c30 = f"{sum(float(x[1]) for x in cr) / len(cr):.5f}"
            c34 = f"{sum(float(x[2]) for x in cr) / len(cr):.5f}"
    row = dict(campaign=j["campaign"], arm=j["arm"], eta=f"{j['eta']:g}" if j["arm"] == "live" else "",
               bulk=j["bulk"] if j["arm"] == "live" else "", gp=f"{j['gp']:g}" if j["arm"] == "live" else "",
               peak_Te=f"{te:g}", dmult=f"{d:g}", rep=j["rep"], seed=seed, cutoff=f"{gfc.CUTOFF:g}",
               t_total=f"{t_total:g}", sw_prod_tend=int(sw_t), fe_tend=f"{fe_t:.4f}", gd_tend=f"{gd_t:.4f}",
               sw_prod_final=int(sw_f), fe_final=f"{fe_f:.4f}", gd_final=f"{gd_f:.4f}",
               fe_last2=f"{fe_l:.4f}", gd_last2=f"{gd_l:.4f}", sw_sign_last2=sw_sign,
               fe_sign_stable=int(stable), tl_final=tl[-1][1] if tl else "", coord30=c30, coord34=c34,
               wall_s=f"{wall:.0f}")
    new = not Path(ledger).exists()
    with open(ledger, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        if new:
            w.writeheader()
        w.writerow(row)
    print(row, flush=True)


def seeds_for(camp):
    return production_seeds() if camp == "A" else e2_seeds()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "status", "one"])
    ap.add_argument("camp", nargs="?", choices=["A", "B"])
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--nworkers", type=int, default=1)
    ap.add_argument("--shard", default="")
    ap.add_argument("--arm", default="frozen")
    ap.add_argument("--eta", type=float, default=0.0)
    ap.add_argument("--te", type=float)
    ap.add_argument("--d", type=float)
    ap.add_argument("--rep", type=int, default=0)
    ap.add_argument("--t-total", dest="t_total", type=float, default=T_TOTAL)
    a = ap.parse_args()
    (HERE / "results").mkdir(exist_ok=True)
    if a.cmd == "status":
        dk = done_keys()
        for c in ("A", "B"):
            js = list(jobs(c))
            print(c, sum(1 for j in js if key_of(j) in dk), "/", len(js))
        raise SystemExit
    seeds = seeds_for(a.camp)
    if a.cmd == "one":
        j = dict(campaign=a.camp, arm=a.arm, eta=a.eta, bulk=100, gp=20.0, te=a.te, d=a.d, rep=a.rep)
        one(j, seeds[(a.te, a.d, a.rep)], a.t_total, str(HERE / "results" / "lt_test_ledger.csv"))
        raise SystemExit
    js = list(jobs(a.camp))
    missing = [key_of(j) for j in js if (j["te"], j["d"], j["rep"]) not in seeds]
    if missing:
        raise SystemExit(f"{len(missing)} jobs without a seed, e.g. {missing[:3]}")
    dk = done_keys()
    ledger = str(HERE / "results" / f"lt_ledger_{a.camp}{a.shard}_w{a.worker}.csv")
    for i, j in enumerate(js):
        if i % a.nworkers != a.worker or key_of(j) in dk:
            continue
        try:
            one(j, seeds[(j["te"], j["d"], j["rep"])], T_TOTAL, ledger)
        except Exception as ex:          # keep the worker alive; failed jobs rerun on resume
            print("FAILED", key_of(j), repr(ex)[:1500], flush=True)
