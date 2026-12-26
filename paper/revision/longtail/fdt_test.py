"""FDT equilibrium test of the moment-dependent thermostat (JMMM revision, 2026-12-21).

Plan and rules: CTRL_PLAN_2026-12-21.md, part (b) (written before these runs).

Production GdFeCo model (set R, N_side = 13, x = 0.25, frozen lattice, B = 0) held at a constant
electron temperature T_bath for 20 ps with alpha = 0.1 on both species. Three arms:
  REF    stock thermostat, no moment correction  (canonical in the spin Hamiltonian)
  PROD   moment/scale/spin + mu_fdt              (production setting)
  NOFDT  moment/scale/spin without mu_fdt
Read-outs over the last 10 ps: per-sublattice |m| (compute spin, every 40 steps) and the per-sublattice
spin temperature from 10 spin snapshots with the estimator
  T = sum_i |s_i x g_i|^2 / (2 k_B sum_i s_i . g_i),  g_i = sum_j J(r_ij) s_j + K (s_i . z) z  [eV],
i.e. hbar times the unscaled LAMMPS precession frequency (pair_spin_exchange.cpp compute_exchange,
fix_precession_spin.cpp compute_anisotropy).

Usage (from this directory):
  PYTHONHASHSEED=0 LMP_EXE=... python fdt_test.py run --worker k --nworkers n
  python fdt_test.py analyze          (needs the run directories; writes results/fdt_summary.txt, fdt_runs.csv)
"""
import argparse
import csv
import glob
import math
import re
import subprocess
import time
from pathlib import Path

import numpy as np

import lt_campaign  # noqa: F401  (sets sys.path for gfc / p2)
from lt_campaign import gfc, p2, HERE

ARMS = {"REF": (False, False), "PROD": (True, True), "NOFDT": (True, False)}
TBATHS = [150.0, 300.0, 450.0]
NSEED = 4
N_STEPS = 100_000            # 20 ps at dt = 0.2 fs
AVG_FROM = 50_000            # last 10 ps
DUMP_EVERY = 5_000           # 1 ps
KB = 8.617333262e-5          # eV/K
RUNDIR = HERE / "runs_fdt"


def jobs():
    out = []
    for ai, arm in enumerate(ARMS):
        for ti, t in enumerate(TBATHS):
            for s in range(NSEED):
                out.append(dict(arm=arm, T=t, rep=s, seed=98_000_000 + ai * 10_000 + ti * 100 + s))
    return out


def label(j):
    return f"fdt_{j['arm']}_T{j['T']:g}_r{j['rep']}"


def build(j):
    p2.apply_set("R")
    gfc.MOMENT_CORRECTION, gfc.MOMENT_FDT = ARMS[j["arm"]]
    gfc.ALPHA_FE = gfc.ALPHA_GD = 0.1
    gfc.ANISO_K = 5.0384e-5
    gfc.GD_FRACTION = 0.25
    gfc.N_SIDE = 13
    gfc.CUTOFF = 3.4
    s = gfc.make_input("alloy.data", [(j["T"], N_STEPS)], label(j), seed_base=j["seed"])
    extra = ("fix fdtts all ave/time 40 1 40 c_mag_fe[4] c_mag_gd[4] c_mag_fe[6] c_mag_gd[6] "
             "file fdt_ts.txt\n"
             "compute outsp all property/atom spx spy spz\n"
             f"dump 9 all custom {DUMP_EVERY} spins.dump id type x y z c_outsp[1] c_outsp[2] c_outsp[3]\n"
             "dump_modify 9 sort id\n")
    anchor = "thermo 40\n"
    assert s.count(anchor) == 1
    s = s.replace(anchor, anchor + extra)
    has5 = "moment/scale/spin" in s
    hasfdt = "mu_fdt" in s
    assert (has5, hasfdt) == ARMS[j["arm"]], (j["arm"], has5, hasfdt)
    assert s.count("\nrun ") == 1
    return s


def one(j, ledger):
    rdir = RUNDIR / label(j)
    rdir.mkdir(parents=True, exist_ok=True)
    gfc.N_SIDE, gfc.GD_FRACTION = 13, 0.25
    p2.apply_set("R")
    gfc.build_data_file(rdir / "alloy.data", seed=j["seed"] + 7)
    (rdir / "in.fdt").write_text(build(j))
    t0 = time.time()
    r = subprocess.run([str(gfc.LMP_EXE), "-in", "in.fdt", "-log", "log.lammps"], cwd=rdir,
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"LAMMPS failed in {rdir}:\n{r.stdout[-1500:]}")
    (rdir / "log.lammps").unlink(missing_ok=True)
    new = not Path(ledger).exists()
    with open(ledger, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["arm", "T", "rep", "seed", "wall_s"])
        w.writerow([j["arm"], f"{j['T']:g}", j["rep"], j["seed"], f"{time.time() - t0:.0f}"])
    print(j, "done", flush=True)


# ------------------------------------------------------------------ analysis
def read_pair_coeffs(infile):
    J = {}
    for m in re.finditer(r"pair_coeff (\d) (\d) exchange \S+ (\S+) (\S+) (\S+)", infile.read_text()):
        a, b = int(m.group(1)), int(m.group(2))
        J[(a, b)] = J[(b, a)] = tuple(float(m.group(k)) for k in (3, 4, 5))
    cut = float(re.search(r"pair_style spin/exchange (\S+)", infile.read_text()).group(1))
    K = float(re.search(r"anisotropy (\S+) 0.0 0.0 1.0", infile.read_text()).group(1))
    return J, cut, K


def read_dump(path):
    frames = []
    lines = path.read_text().splitlines()
    i = 0
    while i < len(lines):
        if lines[i].startswith("ITEM: TIMESTEP"):
            step = int(lines[i + 1])
            n = int(lines[i + 3])
            box = [tuple(map(float, lines[i + 5 + k].split()[:2])) for k in range(3)]
            arr = np.array([list(map(float, l.split())) for l in lines[i + 9:i + 9 + n]])
            frames.append((step, box, arr))
            i += 9 + n
        else:
            i += 1
    return frames


def neighbours(pos, types, box, J, cut):
    L = np.array([b[1] - b[0] for b in box])
    n = len(pos)
    rows, cols, vals = [], [], []
    for a in range(0, n, 512):
        d = pos[a:a + 512, None, :] - pos[None, :, :]
        d -= L * np.round(d / L)
        r2 = (d ** 2).sum(-1)
        ii, jj = np.nonzero((r2 < cut * cut) & (r2 > 1e-6))
        for i, j in zip(ii + a, jj):
            j1, j2, j3 = J[(types[i], types[j])]
            ra = r2[i - a, j] / j3 / j3
            rows.append(i)
            cols.append(j)
            vals.append(4.0 * j1 * ra * (1.0 - j2 * ra) * math.exp(-ra))
    return np.array(rows), np.array(cols), np.array(vals)


def spin_temps(frames, J, cut, K):
    step, box, arr = frames[0]
    types = arr[:, 1].astype(int)
    rows, cols, vals = neighbours(arr[:, 2:5], types, box, J, cut)
    out = []
    for step, box, arr in frames:
        if step < AVG_FROM:
            continue
        s = arr[:, 5:8]
        g = np.zeros_like(s)
        np.add.at(g, rows, vals[:, None] * s[cols])
        g[:, 2] += K * s[:, 2]          # LAMMPS fix precession/spin uses 2K here; K ~ 5e-5 eV vs exchange sums ~0.1 eV, negligible (review 2026-12-22)
        cr = np.cross(s, g)
        num = (cr ** 2).sum(1)
        den = (s * g).sum(1)
        out.append({t: num[types == t].sum() / (2 * KB * den[types == t].sum()) for t in (1, 2)})
    return out


def ci95(x):
    x = np.asarray(x, float)
    tq = {2: 12.71, 3: 4.30, 4: 3.18, 5: 2.78, 6: 2.57}.get(len(x), 2.0)
    return x.mean(), tq * x.std(ddof=1) / math.sqrt(len(x)) if len(x) > 1 else float("nan")


def analyze():
    rows = []
    for j in jobs():
        rdir = RUNDIR / label(j)
        ts, dump = rdir / "fdt_ts.txt", rdir / "spins.dump"
        if not (ts.exists() and dump.exists()):
            continue
        d = np.loadtxt(ts)
        d = d[d[:, 0] >= AVG_FROM]
        J, cut, K = read_pair_coeffs(rdir / "in.fdt")
        st = spin_temps(read_dump(dump), J, cut, K)
        rows.append(dict(arm=j["arm"], T=j["T"], rep=j["rep"], mFe=d[:, 1].mean(), mGd=d[:, 2].mean(),
                         TlFe=d[:, 3].mean(), TlGd=d[:, 4].mean(),
                         TFe=np.mean([x[1] for x in st]), TGd=np.mean([x[2] for x in st]), nframes=len(st)))
    res = HERE / "results"
    with open(res / "fdt_runs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.5g}" if isinstance(v, float) else v) for k, v in r.items()})
    lines = ["FDT equilibrium test (CTRL_PLAN_2026-12-21 part b). Means over seeds, +- 95% t-interval.",
             "T_est: Python spin-temperature estimator (unscaled precession frequency); T_lmp: LAMMPS compute spin",
             "(reads fm after pair->compute rewrites it unscaled, so it evaluates the same torque; implementation check, not independent).", ""]
    hdr = f"{'arm':6} {'T':>5} {'n':>2}  {'|m_Fe|':>16} {'|m_Gd|':>16}  {'T_est Fe':>15} {'T_est Gd':>15}  {'T_lmp Fe':>8} {'T_lmp Gd':>8}"
    lines.append(hdr)
    summ = {}
    for arm in ARMS:
        for t in TBATHS:
            g = [r for r in rows if r["arm"] == arm and r["T"] == t]
            if not g:
                continue
            v = {k: ci95([r[k] for r in g]) for k in ("mFe", "mGd", "TFe", "TGd", "TlFe", "TlGd")}
            summ[(arm, t)] = v
            lines.append(f"{arm:6} {t:5.0f} {len(g):2d}  {v['mFe'][0]:.4f}+-{v['mFe'][1]:.4f}  "
                         f"{v['mGd'][0]:.4f}+-{v['mGd'][1]:.4f}  {v['TFe'][0]:7.1f}+-{v['TFe'][1]:5.1f} "
                         f"{v['TGd'][0]:7.1f}+-{v['TGd'][1]:5.1f}  {v['TlFe'][0]:8.1f} {v['TlGd'][0]:8.1f}")
    lines.append("")
    lines.append("Rules: B1 REF T_est within 5% of T_bath (both sublattices); B2 PROD |m| = REF within combined")
    lines.append("intervals and PROD T_est within 5%; NOFDT prediction T_Gd ~ 0.25 T_bath.")
    for t in TBATHS:
        if ("REF", t) not in summ:
            continue
        ref = summ[("REF", t)]
        b1 = all(abs(ref[k][0] / t - 1) <= 0.05 for k in ("TFe", "TGd"))
        out = [f"T={t:g}: B1 {'pass' if b1 else 'FAIL'}"]
        for arm in ("PROD", "NOFDT"):
            if (arm, t) not in summ:
                continue
            a = summ[(arm, t)]
            dm = [abs(a[k][0] - ref[k][0]) <= math.hypot(a[k][1], ref[k][1]) for k in ("mFe", "mGd")]
            tt = all(abs(a[k][0] / t - 1) <= 0.05 for k in ("TFe", "TGd"))
            out.append(f"{arm}: |m| = REF {'yes' if all(dm) else 'no'} ({dm}), T within 5% {'yes' if tt else 'no'}"
                       f", T_Gd/T_bath = {a['TGd'][0] / t:.3f}")
        lines.append("; ".join(out))
    (res / "fdt_summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "analyze", "build"])
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--nworkers", type=int, default=1)
    a = ap.parse_args()
    (HERE / "results").mkdir(exist_ok=True)
    if a.cmd == "analyze":
        analyze()
        raise SystemExit
    if a.cmd == "build":
        for j in jobs()[:1] + jobs()[12:13] + jobs()[24:25]:
            print("=====", label(j))
            print(build(j))
        raise SystemExit
    done = set()
    for f in glob.glob(str(HERE / "results" / "fdt_ledger_w*.csv")):
        for r in csv.DictReader(open(f, newline="")):
            done.add((r["arm"], r["T"], r["rep"]))
    ledger = str(HERE / "results" / f"fdt_ledger_w{a.worker}.csv")
    for i, j in enumerate(jobs()):
        if i % a.nworkers != a.worker or (j["arm"], f"{j['T']:g}", str(j["rep"])) in done:
            continue
        try:
            one(j, ledger)
        except Exception as ex:
            print("FAILED", label(j), repr(ex)[:1500], flush=True)
