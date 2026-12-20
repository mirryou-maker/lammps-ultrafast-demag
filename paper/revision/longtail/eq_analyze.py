"""Analyse the EQ campaign (lt_eq.py) against EQ_PLAN_2026-12-19.md. Written before the results.

Inputs (results/):
  eq_ledger_w*.csv     EQ runs (PD, S, C, Z, F), 300 K pre-equilibrated start
  r8_ledger_w*.csv     R8 runs = EQ PD runs for (800,5) (800,6) (1100,3) (1100,6) (2600,7)
  lt_merged.csv        campaign A (T = 0 start, 20 ps, production seeds, d = 2-8)
  scan_ledger_w*.csv   T = 0 start S, C, Z, F (20 ps)
  ../../phase2_ledger*.csv  production runs (T = 0 start, judged at t_end; d = 1-8)
Outputs: results/eq_summary.txt, results/eq_cells.csv, results/eq_dc.csv

Usage: python eq_analyze.py      (partial ledgers are fine; cells with n < 20 are flagged '*')
"""
import csv
import glob
import math
import random
from collections import defaultdict
from pathlib import Path
MOM_FE, MOM_GD = 1.92, 7.63          # set R moments (muB), as in scans_analyze.py

HERE = Path(__file__).resolve().parent
PAPER = HERE.parents[1]
RES = HERE / "results"
Z = 1.959964
N_FULL = 20
B_BOOT = 2000
RNG_SEED = 20261219
TES = [800.0, 1100.0, 1400.0, 1700.0, 2000.0, 2300.0, 2600.0, 2900.0]
DS = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]
XS = [0.18, 0.20, 0.22, 0.24, 0.26, 0.28, 0.30, 0.32]
CRIT = [("sign", "sw_sign_last2"), ("prod20", "sw_prod_final"), ("tend", "sw_prod_tend")]


# ---------------------------------------------------------------- statistics
def wilson(k, n, z=Z):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def fisher(k1, n1, k2, n2):
    K, N = k1 + k2, n1 + n2

    def pr(a):
        return math.comb(n1, a) * math.comb(n2, K - a) / math.comb(N, K)
    p0 = pr(k1)
    lo, hi = max(0, K - n2), min(n1, K)
    return min(1.0, sum(pr(a) for a in range(lo, hi + 1) if pr(a) <= p0 * (1 + 1e-9)))


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def boot_dp(pairs, rng, B=20000):
    n = len(pairs)
    reps = []
    for _ in range(B):
        s = [pairs[rng.randrange(n)] for _ in range(n)]
        reps.append(sum(t - r for r, t in s) / n)
    reps.sort()
    return reps[int(0.025 * (B - 1))], reps[int(0.975 * (B - 1))]


def paired_line(pairs, rng):
    n = len(pairs)
    if n == 0:
        return "n=0"
    b = sum(1 for r, t in pairs if r and not t)
    c = sum(1 for r, t in pairs if t and not r)
    lo, hi = boot_dp(pairs, rng)
    return (f"n={n} pairs, dP(eq-T0) = {(c - b) / n:+.3f} [{lo:+.3f}, {hi:+.3f}] (bootstrap 95%), "
            f"T0-only {b}, eq-only {c}, exact McNemar p = {mcnemar_exact(b, c):.4f}")


def fp(k, n):
    if n == 0:
        return "   --            "
    lo, hi = wilson(k, n)
    return f"{k / n:.2f} [{lo:.2f},{hi:.2f}]{'*' if n < N_FULL else ' '}"


def dc_grid(P, ds):
    return next((d for d in ds if d in P and P[d] >= 0.5), None)


def dc_interp(P, ds):
    prev = None
    for d in ds:
        if d not in P:
            continue
        if P[d] >= 0.5:
            if prev is None:
                return d
            d0, p0 = prev
            return d0 + (0.5 - p0) * (d - d0) / (P[d] - p0)
        prev = (d, P[d])
    return None


def pct(xs, q):
    xs = sorted(xs)
    i = q * (len(xs) - 1)
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


# ---------------------------------------------------------------- load
def load(pattern):
    return [r for f in sorted(glob.glob(str(RES / pattern))) for r in csv.DictReader(open(f, newline=""))]


EQ = load("eq_ledger_w*.csv")
for r in load("r8_ledger_w*.csv"):          # identical PD runs (asserted in lt_eq.py test)
    EQ.append(dict(r, campaign="PD", param="", scale="1", xgd="0.25", nside="13", bz="0"))
keys = [(r["campaign"], r["param"], r["scale"], r["xgd"], r["nside"], r["bz"], r["peak_Te"], r["dmult"],
         r["rep"]) for r in EQ]
assert len(set(keys)) == len(keys), "duplicate EQ ledger rows"


def sel(rows, **kw):
    return [r for r in rows if all(float(r[k]) == v if isinstance(v, float) else r[k] == v
                                   for k, v in kw.items())]


def cnt(rows, col):
    return sum(int(r[col]) for r in rows), len(rows)


PD = defaultdict(dict)                       # (te, d) -> rep -> row
for r in EQ:
    if r["campaign"] == "PD":
        PD[(float(r["peak_Te"]), float(r["dmult"]))][int(r["rep"])] = r
A = defaultdict(dict)                        # campaign A, T = 0 start
for r in csv.DictReader(open(RES / "lt_merged.csv", newline="")):
    if r["campaign"] == "A":
        A[(float(r["peak_Te"]), float(r["dmult"]))][int(r["rep"])] = r
PROD = defaultdict(dict)                     # production t_end (T = 0), d = 1-8
for f in ["phase2_ledger.csv", "phase2_ledger_h98.csv"] + [f"phase2_ledger_w{k}.csv" for k in range(4)]:
    fp_ = PAPER / f
    if fp_.exists():
        for r in csv.DictReader(open(fp_, newline="")):
            if (r["stage"], r["set"], r["alpha"], r["nside"]) == ("full_a001", "R", "0.01", "13"):
                PROD[(float(r["peak_Te"]), float(r["dmult"]))][int(r["rep"])] = r
SC = load("scan_ledger_w*.csv")              # T = 0 start S, C, Z, F

rng = random.Random(RNG_SEED)
L = ["EQ: main studies from a 300 K pre-equilibrated start; analysis against EQ_PLAN_2026-12-19.md", ""]
cells_out, dc_out = [], []

# ---------------------------------------------------------------- PD
L.append("== PD-1: switching probability per cell, 300 K start (Wilson 95%); '*' = n < 20")
P = {c: {} for c, _ in CRIT}
for crit, col in CRIT:
    L.append(f"-- criterion {crit}")
    L.append(f"{'Te0':>6} | " + " | ".join(f"{'d=' + format(d, 'g'):>18}" for d in DS))
    for te in TES:
        parts = []
        for d in DS:
            rows = list(PD[(te, d)].values())
            k, n = cnt(rows, col)
            parts.append(fp(k, n))
            if n:
                P[crit][(te, d)] = k / n
                lo, hi = wilson(k, n)
                cells_out.append(dict(study="PD", criterion=crit, peak_Te=f"{te:g}", d=f"{d:g}", x="",
                                      n=n, k=k, P=f"{k/n:.3f}", lo=f"{lo:.3f}", hi=f"{hi:.3f}"))
        L.append(f"{te:6g} | " + " | ".join(f"{x:>18}" for x in parts))
    L.append("")

L.append("== PD-2: d_c(Te0), smallest d with P >= 0.5 (grid) and linear crossing (interp); "
         f"bootstrap over reps ({B_BOOT})")
for crit, col in CRIT:
    L.append(f"-- criterion {crit}")
    boot = defaultdict(list)
    vec = {(te, d): [int(r[col]) for r in PD[(te, d)].values()] for te in TES for d in DS}
    for _ in range(B_BOOT):
        for te in TES:
            Pb = {d: sum(v[rng.randrange(len(v))] for _ in v) / len(v) for d in DS if (v := vec[(te, d)])}
            x = dc_interp(Pb, DS)
            boot[te].append(x if x is not None else math.inf)
    for te in TES:
        Pt = {d: P[crit][(te, d)] for d in DS if (te, d) in P[crit]}
        g, x = dc_grid(Pt, DS), dc_interp(Pt, DS)
        gs = "<=1" if g == DS[0] else (f"{g:g}" if g is not None else ">8")
        xs = "<=1" if x == DS[0] else (f"{x:.2f}" if x is not None else ">8")
        bt = boot[te]
        lo, hi = pct(bt, 0.025), pct(bt, 0.975)
        f2 = lambda v: f"{v:.2f}" if math.isfinite(v) else ">8"     # noqa: E731
        L.append(f"{te:6g} | grid {gs:>4} | interp {xs:>5} | boot [{f2(lo)},{f2(hi)}]")
        dc_out.append(dict(criterion=crit, peak_Te=f"{te:g}", dc_grid=gs, dc_interp=xs,
                           boot_lo=f2(lo), boot_hi=f2(hi)))
    mono = sum(all(boot[TES[i]][b] >= boot[TES[i + 1]][b] for i in range(len(TES) - 1))
               for b in range(B_BOOT)) / B_BOOT
    L.append(f"   bootstrap fraction with d_c non-increasing in Te0: {mono:.3f}")
    if crit == "sign":
        MONO_SIGN = mono
    L.append("")

L.append("== PD-3: paired comparison with the T = 0 start (same seeds)")
for crit, col in (("sign", "sw_sign_last2"), ("tend", "sw_prod_tend")):
    allp = []
    for te in TES:
        rowp = []
        for d in DS[1:]:
            for rep, r in PD[(te, d)].items():
                if rep in A[(te, d)]:
                    assert A[(te, d)][rep]["seed"] == r["seed"], "seed mismatch"
                    rowp.append((int(A[(te, d)][rep][col]), int(r[col])))
        allp += rowp
        L.append(f"   {crit:4} Te0={te:6g} d=2-8 vs campaign A: {paired_line(rowp, rng)}")
    L.append(f"   {crit:4} ALL d=2-8 vs campaign A: {paired_line(allp, rng)}")
pp = []
for te in TES:
    for d in DS:
        for rep, r in PD[(te, d)].items():
            if rep in PROD[(te, d)]:
                pp.append((int(PROD[(te, d)][rep]["switched"]), int(r["sw_prod_tend"])))
L.append(f"   tend ALL d=1-8 vs production ledger (t_end): {paired_line(pp, rng)}")
L.append("")

L.append("== PD-4: pre-stated checks")
hl = list(PD[(1100.0, 6.0)].values())
L.append(f"   headline 1100 K d=6: sign {cnt(hl, 'sw_sign_last2')}, tend {cnt(hl, 'sw_prod_tend')}")
hi_cells = [(te, d) for te in TES if te >= 2000 for d in (7.0, 8.0)]
low = [(te, d) for te, d in hi_cells if P["sign"].get((te, d), 1) <= 0.80]
L.append(f"   long dwell, Te0>=2000 K, d=7-8: cells with P_sign <= 0.80: {len(low)}/8 "
         + ", ".join(f"({te:g},{d:g}) {P['sign'].get((te, d), float('nan')):.2f}" for te, d in hi_cells))
short = [(te, d) for te in TES if te >= 1400 for d in (2.0,)]
L.append("   P_sign at d=2 for Te0>=1400 K: "
         + ", ".join(f"{te:g}: {P['sign'].get((te, d), float('nan')):.2f}" for te, d in short))
L.append(f"   RULE PD-mono: 'd_c decreases monotonically with Te0' stated only if bootstrap fraction >= 0.95 "
         f"-> {MONO_SIGN:.3f} -> {'STATE' if MONO_SIGN >= 0.95 else 'DO NOT STATE; describe as found'}")
L.append(f"   RULE PD-dwell: 'reduction at high Te0 for long dwell' kept only if >= 5/8 cells have P_sign <= 0.80 "
         f"-> {len(low)}/8 -> {'KEEP' if len(low) >= 5 else 'REMOVE / restate'}")
eq_start = [(float(r["fe_start"]), float(r["gd_start"])) for r in EQ if r["campaign"] == "PD"]
if eq_start:
    L.append(f"   mean m_z at the pulse start (PD, n={len(eq_start)}): Fe {sum(a for a, _ in eq_start)/len(eq_start):+.3f}, "
             f"Gd {sum(b for _, b in eq_start)/len(eq_start):+.3f}")
L.append("")


# ---------------------------------------------------------------- S, C, Z, F
def scan_t0(**kw):
    return [r for r in SC if r["arm"] == "frozen" and all(r[k] == v for k, v in kw.items())]


def line(label, rows):
    s = " | ".join(f"{c} {fp(*cnt(rows, col))}" for c, col in CRIT)
    return f"   {label:<14} {s}"


L.append("== S: damping / anisotropy at 1100 K d=6 (x1.0 = PD cell); Fisher vs x1.0 on the sign criterion")
ref = hl
kr, nr = cnt(ref, "sw_sign_last2")
L.append(line("x1.0 (PD)", ref))
s_fail = []
for prm in ("alpha", "K"):
    for s in ("0.5", "0.75", "1.5"):
        rows = sel(EQ, campaign="S", param=prm, scale=s)
        k, n = cnt(rows, "sw_sign_last2")
        pf = fisher(k, n, kr, nr) if n and nr else float("nan")
        t0 = scan_t0(campaign="S", param=prm, scale=s)
        k0, n0 = cnt(t0, "sw_sign_last2")
        L.append(line(f"{prm} x{s}", rows) + f"  Fisher vs x1.0 p={pf:.3f} | T0-start sign {fp(k0, n0)}")
        if pf <= 0.05:
            s_fail.append(f"{prm} x{s}")
        if n:
            lo, hi = wilson(k, n)
            cells_out.append(dict(study="S", criterion="sign", peak_Te="1100", d="6", x=f"{prm}{s}", n=n, k=k,
                                  P=f"{k/n:.3f}", lo=f"{lo:.3f}", hi=f"{hi:.3f}"))
L.append(f"   RULE S: points differing from x1.0 (Fisher p <= 0.05): {s_fail or 'none'}")
L.append("")

L.append("== C: composition at 1100 K d=6 (x=0.25 is not on the grid; PD 1100/6 is x=0.25)")
win, comp = [], []
for x in XS:
    rows = sel(EQ, campaign="C", xgd=f"{x:g}")
    k, n = cnt(rows, "sw_sign_last2")
    t0 = scan_t0(campaign="C", xgd=f"{x:g}")
    k0, n0 = cnt(t0, "sw_sign_last2")
    m = [(float(r["fe_start"]), float(r["gd_start"])) for r in rows]
    ms = f" m_start Fe {sum(a for a,_ in m)/len(m):+.3f} Gd {sum(b for _,b in m)/len(m):+.3f}" if m else ""
    L.append(line(f"x={x:.2f}", rows) + f" | T0-start sign {fp(k0, n0)}" + ms)
    if m:   # net moment at the pulse start (300 K), same formula as scans_analyze.py
        comp.append((x, (1 - x) * MOM_FE * sum(abs(a) for a, _ in m) / len(m)
                     - x * MOM_GD * sum(abs(b) for _, b in m) / len(m)))
    if n and k / n >= 0.5:
        win.append(x)
    if n:
        lo, hi = wilson(k, n)
        cells_out.append(dict(study="C", criterion="sign", peak_Te="1100", d="6", x=f"{x:g}", n=n, k=k,
                              P=f"{k/n:.3f}", lo=f"{lo:.3f}", hi=f"{hi:.3f}"))
L.append(f"   window (P_sign >= 0.5): {min(win):g}-{max(win):g}" if win else "   window: none")
xc = next((xa + na * (xb - xa) / (na - nb) for (xa, na), (xb, nb) in zip(comp, comp[1:]) if na > 0 >= nb), None)
L.append("   compensation from pulse-start |m_z| (300 K): "
         + (f"x = {xc:.3f}" if xc is not None else "no sign change of net moment in the grid")
         + f"; T=0: x = {MOM_FE / (MOM_FE + MOM_GD):.3f}")
L.append("   (T0-start window from scans_summary.txt: compare; rewrite if an end moves by more than one grid step)")
L.append("")

zf_ref = list(PD[(800.0, 5.0)].values())
kz, nz = cnt(zf_ref, "sw_sign_last2")
L.append("== Z / F at 800 K d=5 (reference N_side=13, 0 T = PD cell); Fisher vs reference, sign criterion")
L.append(line("ref N13 0T", zf_ref))
for camp, col, vals in (("Z", "nside", ("16", "18")), ("F", "bz", ("0.5", "10"))):
    bad = []
    for v in vals:
        rows = sel(EQ, campaign=camp, **{col: v})
        k, n = cnt(rows, "sw_sign_last2")
        pf = fisher(k, n, kz, nz) if n and nz else float("nan")
        L.append(line(f"{camp} {col}={v}", rows) + f"  Fisher p={pf:.3f}")
        if pf <= 0.05:
            bad.append(v)
        if n:
            lo, hi = wilson(k, n)
            cells_out.append(dict(study=camp, criterion="sign", peak_Te="800", d="5", x=v, n=n, k=k,
                                  P=f"{k/n:.3f}", lo=f"{lo:.3f}", hi=f"{hi:.3f}"))
    L.append(f"   RULE {camp}: {'kept (no point differs)' if not bad else 'dependence reported: ' + ', '.join(bad)}")
L.append("")

(RES / "eq_summary.txt").write_text("\n".join(L) + "\n")
with open(RES / "eq_cells.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(cells_out[0].keys()))
    w.writeheader()
    w.writerows(cells_out)
with open(RES / "eq_dc.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(dc_out[0].keys()))
    w.writeheader()
    w.writerows(dc_out)
print("\n".join(L))
