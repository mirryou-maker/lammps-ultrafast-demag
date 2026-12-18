"""20-ps re-runs of the remaining t_end-judged studies (JMMM revision, 2026-12-18).

Why: campaign A (lt_campaign.py) showed that judging switching at the
production run end t_end = 0.8 d ps misses reversals that complete later.
The damping/anisotropy, composition, size and field studies were judged at
t_end; an independent review also found that the sensitivity scan had
n = 14-16 per point (not the stated 20), that the size and field tests were
run only at a saturated cell (P = 1), and that E3 used the 3.4 A exchange
cutoff with a moving lattice (the artefact diagnosed in S12). The plan and
the pre-stated outcomes are in SCANS_PLAN_2026-12-18.md (committed before the
runs were submitted).

Campaigns (all frozen lattice, set R, cutoff 3.4 A, step profile, 20 ps,
except B2 and E3c):
  S   damping / anisotropy at 1100 K, d = 6: alpha x {0.5, 0.75, 1.5},
      K x {0.5, 0.75, 1.5}, 20 reps each. The x1.0 point is campaign A
      (1100 K, d = 6, production seeds). New seeds (the original s2 seeds used
      Python's per-process string hash and cannot be reproduced).
  C   composition x_Gd in {0.18 ... 0.32} at 1100 K, d = 6, 20 reps, the
      original composition seeds (gdfeco_tau_composition.py).
  Z   size N_side in {16, 18} at 1100 K, d = 3 (a cell with P ~ 0.75 at
      20 ps), 20 reps; N_side = 13 is campaign A. Seeds as the original s3.
  F   opposing field B_z in {0.5, 10} T at 1100 K, d = 3, N_side = 13, 20
      reps; 0 T is campaign A. Production input with the Zeeman term set.
  B2  E2 frozen vs moving lattice (cutoff 3.0 A) at the cells where P at
      20 ps lies between 0.5 and 0.75: 1100 K d3, 2000 K d8, 2300 K d7,
      2600 K d7, 2900 K d8; 4 arms x 20 reps, production seeds (paired).
  E3c E3 (self-consistent 2TM, moving lattice) repeated with the exchange
      cutoff at 3.0 A, same seeds (PYTHONHASHSEED=0) as the 3.4 A campaign.

Ledger: results/scan_ledger_w<k>.csv (one row per run, columns COLS; E3c rows
use the E3 columns in results/e3c_ledger_w<k>.csv). Re-running skips
finished keys.

Usage (from this directory):
  PYTHONHASHSEED=0 LMP_EXE=... python lt_scans.py run --worker k --nworkers n
  python lt_scans.py status
  python lt_scans.py one S --param alpha --scale 0.5 --rep 0 --t-total 1.2   (test)
"""
import argparse
import csv
import glob
import os
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
PAPER = HERE.parents[1]
sys.path.insert(0, str(PAPER))
sys.path.insert(0, str(PAPER / "revision" / "e2"))
sys.path.insert(0, str(PAPER / "revision" / "e3"))
sys.path.insert(0, str(HERE))
import gdfeco_switching as gfc          # noqa: E402
import phase2_campaign as p2            # noqa: E402
import e2_gdfeco as e2                  # noqa: E402
import lt_campaign as lt                # noqa: E402

T_TOTAL = 20.0
LAST = 2.0
STEPS_PER_PS = int(round(1.0 / gfc.DT))
ALPHA0 = 0.01
ANISO0 = 5.0384e-5
XGD0 = 0.25

COLS = ["campaign", "arm", "eta", "param", "scale", "xgd", "nside", "bz", "peak_Te", "dmult", "rep",
        "seed", "cutoff", "t_total", "sw_prod_tend", "fe_tend", "gd_tend", "sw_prod_final", "fe_final",
        "gd_final", "fe_last2", "gd_last2", "sw_sign_last2", "fe_sign_stable", "tl_final", "coord30",
        "coord34", "wall_s"]

B2_CELLS = [(1100.0, 3.0), (2000.0, 8.0), (2300.0, 7.0), (2600.0, 7.0), (2900.0, 8.0)]
XS = [0.18, 0.20, 0.22, 0.24, 0.26, 0.28, 0.30, 0.32]
E3_TSETS = ["JA22", "VAMP"]
E3_EABS = [3e8, 4e8, 5e8, 6e8, 7e8, 8e8]


def base_job(**kw):
    j = dict(campaign="", arm="frozen", eta=0.0, param="", scale=1.0, xgd=XGD0, nside=13, bz=0.0,
             te=1100.0, d=6.0, rep=0, seed=0, cutoff=3.4, cost=1.0)
    j.update(kw)
    return j


# ---------------------------------------------------------------- jobs
def jobs():
    """All runs, with a rough relative cost (1 = one frozen N_side=13 20-ps run)."""
    out = []
    prod = lt.production_seeds()
    for rep in range(20):
        for p in ("alpha", "K"):
            for s in (0.5, 0.75, 1.5):
                pi = 0 if p == "alpha" else 1
                seed = 91_000_000 + pi * 100_000 + int(round(s * 100)) * 1000 + rep
                out.append(base_job(campaign="S", param=p, scale=s, rep=rep, seed=seed))
        for x in XS:
            seed = 40_000_000 + int(round(x * 1000)) * 1000 + rep      # = gdfeco_tau_composition.run_comp
            out.append(base_job(campaign="C", xgd=x, rep=rep, seed=seed))
        for ns, c in ((16, 1.86), (18, 2.65)):
            seed = 70_000_000 + ns * 1000 + rep                         # = gdfeco_supp_studies.stage_s3
            out.append(base_job(campaign="Z", nside=ns, d=3.0, rep=rep, seed=seed, cost=c))
        for bz in (0.5, 10.0):
            seed = 82_000_000 + int(round(bz * 10)) * 1000 + rep
            out.append(base_job(campaign="F", bz=bz, d=3.0, rep=rep, seed=seed))
        for te, d in B2_CELLS:
            for arm, eta in (("live", 0.0), ("live", 3.0), ("live", 6.0), ("frozen", 0.0)):
                out.append(base_job(campaign="B2", arm=arm, eta=eta, te=te, d=d, rep=rep,
                                    seed=prod[(te, d, rep)], cutoff=3.0,
                                    cost=2.2 if arm == "live" else 1.0))
    for rep in range(8):
        for ts in E3_TSETS:
            for e in E3_EABS:
                out.append(dict(campaign="E3c", tset=ts, e_abs=e, rep=rep, cost=2.6))
    # longest first, so the expensive runs do not end up in the last wave
    out.sort(key=lambda j: -j["cost"])
    return out


def key_of(j):
    if j["campaign"] == "E3c":
        return ("E3c", j["tset"], f"{j['e_abs']:g}", str(j["rep"]))
    return (j["campaign"], j["arm"], f"{j['eta']:g}" if j["arm"] == "live" else "", j["param"],
            f"{j['scale']:g}", f"{j['xgd']:g}", str(j["nside"]), f"{j['bz']:g}", f"{j['te']:g}",
            f"{j['d']:g}", str(j["rep"]))


def done_keys():
    done = set()
    for f in glob.glob(str(HERE / "results" / "scan_ledger_*.csv")):
        for r in csv.DictReader(open(f, newline="")):
            done.add((r["campaign"], r["arm"], r["eta"], r["param"], r["scale"], r["xgd"], r["nside"],
                      r["bz"], r["peak_Te"], r["dmult"], r["rep"]))
    for f in glob.glob(str(HERE / "results" / "e3c_ledger_*.csv")):
        for r in csv.DictReader(open(f, newline="")):
            done.add(("E3c", r["tset"], r["e_abs"], r["rep"]))
    return done


def label_of(j):
    if j["campaign"] == "E3c":
        return f"E3c_{j['tset']}_E{j['e_abs']:g}_r{j['rep']}"
    tag = j["arm"] + (f"_eta{j['eta']:g}" if j["arm"] == "live" else "")
    extra = {"S": f"{j['param']}{j['scale']:g}", "C": f"x{j['xgd']:g}", "Z": f"ns{j['nside']}",
             "F": f"B{j['bz']:g}", "B2": tag}[j["campaign"]]
    return f"sc{j['campaign']}_{extra}_T{j['te']:g}_d{j['d']:g}_r{j['rep']}"


# ---------------------------------------------------------------- one run
def one(j, t_total, ledger):
    p2.apply_set("R")
    gfc.ALPHA_FE = gfc.ALPHA_GD = ALPHA0 * (j["scale"] if j["param"] == "alpha" else 1.0)
    gfc.ANISO_K = ANISO0 * (j["scale"] if j["param"] == "K" else 1.0)
    gfc.GD_FRACTION = j["xgd"]
    gfc.N_SIDE = j["nside"]
    gfc.CUTOFF = j["cutoff"]
    te, d, seed = j["te"], j["d"], j["seed"]
    base_steps = int(1000 * d)                      # = p2.make_schedule
    n_total = int(round(t_total * STEPS_PER_PS))
    hold = n_total - 2 * base_steps
    assert hold >= int(2000 * d), "t_total shorter than the production schedule"
    sched = [(te, base_steps), (te / 2.0, base_steps), (300.0, hold)]
    assert p2.make_schedule(te, d)[:2] == sched[:2]

    rdir = HERE / "runs_scans" / label_of(j)
    rdir.mkdir(parents=True, exist_ok=True)
    data = rdir / "alloy.data"
    gfc.build_data_file(data, seed=seed + 7)
    base = gfc.make_input("alloy.data", sched, label_of(j), seed_base=seed)
    if j["bz"]:
        old = "precession/spin zeeman 0.0 0.0 0.0 1.0"
        assert old in base
        base = base.replace(old, f"precession/spin zeeman {j['bz']:g} 0.0 0.0 1.0")
    s = e2.build_input(base, j["arm"], j["eta"], 100, 20.0, False, seed_v=seed + 9)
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
    (rdir / "log.lammps").unlink(missing_ok=True)

    step_tend = int(4000 * d)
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
    tl = [l.split() for l in (rdir / "tl.txt").read_text().splitlines() if l and l[0] != "#"] \
        if (rdir / "tl.txt").exists() else []
    c30 = c34 = ""
    if (rdir / "coord.txt").exists():
        cr = [l.split() for l in (rdir / "coord.txt").read_text().splitlines() if l and l[0] != "#"]
        if cr:
            c30 = f"{sum(float(x[1]) for x in cr) / len(cr):.5f}"
            c34 = f"{sum(float(x[2]) for x in cr) / len(cr):.5f}"
    row = dict(campaign=j["campaign"], arm=j["arm"], eta=f"{j['eta']:g}" if j["arm"] == "live" else "",
               param=j["param"], scale=f"{j['scale']:g}", xgd=f"{j['xgd']:g}", nside=j["nside"],
               bz=f"{j['bz']:g}", peak_Te=f"{te:g}", dmult=f"{d:g}", rep=j["rep"], seed=seed,
               cutoff=f"{j['cutoff']:g}", t_total=f"{t_total:g}", sw_prod_tend=int(sw_t),
               fe_tend=f"{fe_t:.4f}", gd_tend=f"{gd_t:.4f}", sw_prod_final=int(sw_f),
               fe_final=f"{fe_f:.4f}", gd_final=f"{gd_f:.4f}", fe_last2=f"{fe_l:.4f}",
               gd_last2=f"{gd_l:.4f}", sw_sign_last2=sw_sign, fe_sign_stable=int(stable),
               tl_final=tl[-1][1] if tl else "", coord30=c30, coord34=c34, wall_s=f"{wall:.0f}")
    new = not Path(ledger).exists()
    with open(ledger, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        if new:
            w.writeheader()
        w.writerow(row)
    print(row, flush=True)


def one_e3c(j, worker):
    import e3_gdfeco as e3
    p = SimpleNamespace(tset=j["tset"], e_abs=j["e_abs"], eta=0.0, bulk=100, alpha=0.01, nside=13,
                        rep=j["rep"], t_eq=5.0, alpha_eq=0.1, t_settle=2.0, t_run=20.0, cutoff=3.0,
                        rundir=str(HERE / "runs_scans" / "E3c"),
                        ledger=str(HERE / "results" / f"e3c_ledger_w{worker}.csv"))
    e3.one(p)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "status", "one"])
    ap.add_argument("camp", nargs="?")
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--nworkers", type=int, default=1)
    ap.add_argument("--param", default="")
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--xgd", type=float, default=XGD0)
    ap.add_argument("--nside", type=int, default=13)
    ap.add_argument("--bz", type=float, default=0.0)
    ap.add_argument("--arm", default="frozen")
    ap.add_argument("--eta", type=float, default=0.0)
    ap.add_argument("--te", type=float, default=1100.0)
    ap.add_argument("--d", type=float, default=6.0)
    ap.add_argument("--rep", type=int, default=0)
    ap.add_argument("--cutoff", type=float, default=3.4)
    ap.add_argument("--t-total", dest="t_total", type=float, default=T_TOTAL)
    a = ap.parse_args()
    (HERE / "results").mkdir(exist_ok=True)
    if os.environ.get("PYTHONHASHSEED") != "0":
        raise SystemExit("set PYTHONHASHSEED=0 (E3c seeds)")
    if a.cmd == "status":
        dk = done_keys()
        js = jobs()
        for c in ("S", "C", "Z", "F", "B2", "E3c"):
            cj = [j for j in js if j["campaign"] == c]
            print(c, sum(1 for j in cj if key_of(j) in dk), "/", len(cj))
        raise SystemExit
    if a.cmd == "one":
        j = base_job(campaign=a.camp, arm=a.arm, eta=a.eta, param=a.param, scale=a.scale, xgd=a.xgd,
                     nside=a.nside, bz=a.bz, te=a.te, d=a.d, rep=a.rep, seed=12345 + a.rep, cutoff=a.cutoff)
        one(j, a.t_total, str(HERE / "results" / "scan_test_ledger.csv"))
        raise SystemExit
    dk = done_keys()
    ledger = str(HERE / "results" / f"scan_ledger_w{a.worker}.csv")
    for i, j in enumerate(jobs()):
        if i % a.nworkers != a.worker or key_of(j) in dk:
            continue
        try:
            if j["campaign"] == "E3c":
                one_e3c(j, a.worker)
            else:
                one(j, T_TOTAL, ledger)
        except Exception as ex:          # keep the worker alive; failed jobs rerun on resume
            print("FAILED", key_of(j), repr(ex)[:1500], flush=True)
