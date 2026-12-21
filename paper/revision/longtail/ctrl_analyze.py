"""Analyse the CTRL runs (lt_ctrl.py campaigns N and Fm) against CTRL_PLAN_2026-12-21.md rules A1-A5, C1-C3.

The FDT part (b) is analysed by `fdt_test.py analyze` (results/fdt_summary.txt).

Inputs (results/):
  ctrl_ledger_w*.csv      campaigns N (pulse-free, 300 K throughout) and Fm (800 K, d = 5, B along -z)
  eq_ledger_w*.csv, r8_ledger_w*.csv, eq_cells.csv   EQ runs and cell table (eq_analyze.py)
  runs_ctrl/<label>/magz_all.csv   full m_z(t) of the CTRL runs (for A2)
Output: results/ctrl_summary.txt, results/ctrl_cells.csv

Usage: python ctrl_analyze.py
"""
import csv
import glob
import math
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
RES = HERE / "results"
MU_FE, MU_GD, XGD = 1.92, 7.63, 0.25
STEPS_PER_PS = 5000                 # DT = 0.0002 ps
N_PULSE = 35000                     # 5 ps (alpha 0.1) + 2 ps (alpha_t) before the nominal pulse start
FLIP_THRESHOLD = 0.2                # gdfeco_switching.py:320, classify_switching
MIN_FE_START = 0.3                  # A5
Z = 1.959964


# wilson and fisher copied verbatim from eq_analyze.py (importing it would re-run that analysis)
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




def load(pattern):
    return [r for f in sorted(glob.glob(str(RES / pattern))) for r in csv.DictReader(open(f, newline=""))]


def fp(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} = {k / n:.3f} [{lo:.3f}, {hi:.3f}]"


def label(r):
    return (f"ctrl{r['campaign']}_ns{r['nside']}_B{float(r['bz']):g}_T{float(r['peak_Te']):g}"
            f"_d{float(r['dmult']):g}_r{r['rep']}")


def tend_switch(rows, d):
    """gfc.classify_switching on the rows up to 4000*d steps after the pulse start (= lt_eq.one)."""
    sub = [x for x in rows if x[0] <= int(4000 * d)]
    (_, fe0, gd0), (_, feF, gdF) = sub[0], sub[-1]
    return int(feF * fe0 < 0 and abs(feF) > FLIP_THRESHOLD and gdF * gd0 < 0 and abs(gdF) > FLIP_THRESHOLD)


def pulse_rows(r):
    seen, rows = set(), []
    for line in list(open(HERE / "runs_ctrl" / label(r) / "magz_all.csv"))[1:]:
        st, a, b = line.split(",")
        st = int(st)
        if st >= N_PULSE and st not in seen:
            seen.add(st)
            rows.append((st - N_PULSE, float(a), float(b)))
    assert rows[0][0] == 0 and rows[-1][0] == 20 * STEPS_PER_PS, label(r)
    return rows


def net_M(fe, gd):
    return (1 - XGD) * MU_FE * fe + XGD * MU_GD * gd


CT = load("ctrl_ledger_w*.csv")
keys = [(r["campaign"], r["nside"], r["bz"], r["rep"]) for r in CT]
assert len(set(keys)) == len(keys) == 200, (len(keys), len(set(keys)))
EQ = load("eq_ledger_w*.csv")
for r in load("r8_ledger_w*.csv"):
    EQ.append(dict(r, campaign="PD", param="", scale="1", xgd="0.25", nside="13", bz="0"))
EQCELLS = list(csv.DictReader(open(RES / "eq_cells.csv", newline="")))

L = ["CTRL: pulse-free baseline (N) and reversed field (Fm); rules of CTRL_PLAN_2026-12-21.md", ""]
cells = []


def ncell(ns, bz):
    return [r for r in CT if r["campaign"] == "N" and r["nside"] == str(ns) and float(r["bz"]) == bz]


# ---------------------------------------------------------------- A1
L.append("== A1: pulse-free sign-criterion rate p0 at 20 ps (Wilson 95%)")
for ns, bz in [(13, 0), (16, 0), (18, 0), (13, 0.5), (13, 10), (13, -0.5), (13, -10)]:
    rows = ncell(ns, bz)
    k, n = sum(int(r["sw_sign_last2"]) for r in rows), len(rows)
    kf = sum(int(r["sw_prod_final"]) for r in rows)
    lo, hi = wilson(k, n)
    L.append(f"N_side {ns:2d}  B {bz:+5g} T : sign {fp(k, n)} | prod20 {fp(kf, n)}")
    cells.append(dict(cell=f"N{ns}_B{bz:g}", criterion="sign", n=n, k=k, P=f"{k/n:.3f}", lo=f"{lo:.3f}",
                      hi=f"{hi:.3f}"))
k13 = sum(int(r["sw_sign_last2"]) for r in ncell(13, 0))
lo13, hi13 = wilson(k13, 40)
L.append(f"N13 interval [{lo13:.3f}, {hi13:.3f}]; falsification threshold: lower bound >= 0.10 -> "
         f"{'TRIGGERED' if lo13 >= 0.10 else 'not triggered'}")
if k13 == 0:
    L.append(f"p0 = 0/40: the text states background < {hi13:.2f} (upper Wilson bound).")
ov = [c for c in EQCELLS if c["criterion"] == "sign" and float(c["lo"]) <= hi13]
L.append(f"EQ cells (sign) whose Wilson interval overlaps the N13 interval: {len(ov)}")
for c in ov:
    L.append(f"   {c['study']:3s} Te0 {c['peak_Te']:>5} d {c['d']:>2} x {c['x'] or '-':>5} : "
             f"{c['k']}/{c['n']} [{float(c['lo']):.3f}, {float(c['hi']):.3f}]")
L.append("")

# ---------------------------------------------------------------- A2
L.append("== A2: pulse-free t_end-criterion rate at 0.8 d ps (from m_z(t)), N_side 13, B = 0, n = 40")
rows13 = {r["rep"]: pulse_rows(r) for r in ncell(13, 0)}
eq_tend = {(float(c["peak_Te"]), float(c["d"])): c for c in EQCELLS
           if c["study"] == "PD" and c["criterion"] == "tend"}
for d in range(1, 9):
    k = sum(tend_switch(rw, d) for rw in rows13.values())
    c = eq_tend.get((800.0, float(d)))
    ref = f"   (EQ PD 800 K, d={d}: {c['k']}/{c['n']} = {float(c['P']):.2f})" if c else ""
    L.append(f"d = {d}: background {fp(k, 40)}{ref}")
    lo, hi = wilson(k, 40)
    cells.append(dict(cell=f"N13_B0_tend_d{d}", criterion="tend", n=40, k=k, P=f"{k/40:.3f}",
                      lo=f"{lo:.3f}", hi=f"{hi:.3f}"))
chk = sum(tend_switch(rw, 5) for rw in rows13.values())
assert chk == sum(int(r["sw_prod_tend"]) for r in ncell(13, 0)), "A2 d=5 does not reproduce the ledger"
L.append("(d = 5 reproduces the ledger column sw_prod_tend.)")
L.append("")

# ---------------------------------------------------------------- A3
L.append("== A3: size dependence of the background and pulse-start spread of m_Fe")
a = ncell(13, 0)
b = ncell(18, 0)
ka, kb = sum(int(r["sw_sign_last2"]) for r in a), sum(int(r["sw_sign_last2"]) for r in b)
pf = fisher(ka, len(a), kb, len(b))
L.append(f"Fisher N13 ({ka}/{len(a)}) vs N18 ({kb}/{len(b)}): p = {pf:.3f} -> "
         f"{'size-dependent background: size test confounded' if pf < 0.05 else 'background size-independent within resolution'}")
for ns in (13, 16, 18):
    fs = [float(r["fe_start"]) for r in ncell(ns, 0)]
    m = sum(fs) / len(fs)
    sd = math.sqrt(sum((x - m) ** 2 for x in fs) / (len(fs) - 1))
    L.append(f"N_side {ns}: m_Fe(start) mean {m:+.3f} sd {sd:.3f} min {min(fs):+.3f} "
             f"n(|m_Fe|<0.3) = {sum(abs(x) < MIN_FE_START for x in fs)}/{len(fs)}")
L.append("")

# ---------------------------------------------------------------- A4
L.append("== A4: field-on pulse-free backgrounds vs zero field (N_side 13, sign criterion)")
for bz in (0.5, 10, -0.5, -10):
    rows = ncell(13, bz)
    k = sum(int(r["sw_sign_last2"]) for r in rows)
    L.append(f"B {bz:+5g} T: {fp(k, len(rows))}; Fisher vs B = 0: p = {fisher(k, len(rows), k13, 40):.3f}")
L.append("")

# ---------------------------------------------------------------- A5
L.append(f"== A5: EQ re-tabulated excluding runs with |m_Fe(start)| < {MIN_FE_START} (sign criterion)")


def eqkey(r):
    c = r["campaign"]
    if c == "PD":
        return ("PD", r["peak_Te"], r["dmult"], "")
    if c == "S":
        return ("S", r["param"], r["scale"], "")
    if c == "C":
        return ("C", r["xgd"], "", "")
    if c == "Z":
        return ("Z", r["nside"], "", "")
    return ("F", r["bz"], "", "")


groups = defaultdict(list)
for r in EQ:
    groups[eqkey(r)].append(r)
nexcl = sum(abs(float(r["fe_start"])) < MIN_FE_START for r in EQ)
L.append(f"runs excluded: {nexcl} of {len(EQ)}")
flagged = []
for key in sorted(groups):
    rows = groups[key]
    keep = [r for r in rows if abs(float(r["fe_start"])) >= MIN_FE_START]
    if len(keep) == len(rows):
        continue
    for crit in ("sw_sign_last2", "sw_prod_tend"):
        p_all = sum(int(r[crit]) for r in rows) / len(rows)
        p_k = sum(int(r[crit]) for r in keep) / len(keep)
        flag = abs(p_k - p_all) > 0.05
        L.append(f"{'/'.join(x for x in key if x):22s} {crit:13s} all {p_all:.3f} (n={len(rows)}) -> "
                 f"kept {p_k:.3f} (n={len(keep)}){'  FLAG' if flag else ''}")
        if flag:
            flagged.append((key, crit, p_all, p_k))
L.append(f"cells flagged (|dP| > 0.05): {len(flagged)}")
L.append("")

# ---------------------------------------------------------------- C1-C3
L.append("== C1: field direction at 800 K, d = 5 (sign criterion and t_end)")
pd0 = [r for r in EQ if r["campaign"] == "PD" and float(r["peak_Te"]) == 800 and float(r["dmult"]) == 5]
fplus = {bz: [r for r in EQ if r["campaign"] == "F" and float(r["bz"]) == bz] for bz in (0.5, 10)}
fminus = {bz: [r for r in CT if r["campaign"] == "Fm" and float(r["bz"]) == -bz] for bz in (0.5, 10)}
k0 = sum(int(r["sw_sign_last2"]) for r in pd0)
t0 = sum(int(r["sw_prod_tend"]) for r in pd0)
L.append(f"B = 0 (EQ PD): sign {fp(k0, len(pd0))} | t_end {fp(t0, len(pd0))}")
c3_fail = []
for bz in (0.5, 10):
    for sgn, rows in (("+z", fplus[bz]), ("-z", fminus[bz])):
        k = sum(int(r["sw_sign_last2"]) for r in rows)
        t = sum(int(r["sw_prod_tend"]) for r in rows)
        p0 = fisher(k, len(rows), k0, len(pd0))
        L.append(f"{bz:4g} T {sgn}: sign {fp(k, len(rows))} Fisher vs B=0 p = {p0:.3f} | "
                 f"t_end {fp(t, len(rows))} Fisher vs B=0 p = {fisher(t, len(rows), t0, len(pd0)):.3f}")
        if bz == 10 and k / len(rows) < k0 / len(pd0) and p0 < 0.05:
            c3_fail.append(sgn)
    kp = sum(int(r["sw_sign_last2"]) for r in fplus[bz])
    km = sum(int(r["sw_sign_last2"]) for r in fminus[bz])
    L.append(f"{bz:4g} T: +z vs -z Fisher p = {fisher(kp, len(fplus[bz]), km, len(fminus[bz])):.3f}")
    for sgn, rows in (("+z", fplus[bz]), ("-z", fminus[bz])):
        N = [r for r in CT if r["campaign"] == "N" and r["nside"] == "13"
             and float(r["bz"]) == (bz if sgn == "+z" else -bz)]
        kn = sum(int(r["sw_sign_last2"]) for r in N)
        k = sum(int(r["sw_sign_last2"]) for r in rows)
        L.append(f"      {sgn}: pulse cell {k}/{len(rows)} vs own pulse-free background {kn}/{len(N)} (A4)")
L.append("")

L.append("== C2: mu-weighted net moment per atom M = (1-x) mu_Fe m_Fe + x mu_Gd m_Gd (muB), switched runs")
L.append("   'opposing the reversal' requires B * (M_end - M_start) < 0 on average")
labels = {}
for bz in (0.5, 10):
    for sgn, rows, B in (("+z", fplus[bz], bz), ("-z", fminus[bz], -bz)):
        sw = [r for r in rows if int(r["sw_sign_last2"])]
        allm = [net_M(float(r["fe_start"]), float(r["gd_start"])) for r in rows]
        if not sw:
            L.append(f"{bz:4g} T {sgn}: no switched runs; M_start (all) mean {sum(allm)/len(allm):+.3f}")
            continue
        ms = [net_M(float(r["fe_start"]), float(r["gd_start"])) for r in sw]
        me = [net_M(float(r["fe_last2"]), float(r["gd_last2"])) for r in sw]
        dM = sum(e - s for s, e in zip(ms, me)) / len(sw)
        lab = "opposing" if B * dM < 0 else "assisting"
        labels[(bz, sgn)] = lab
        L.append(f"{bz:4g} T {sgn}: n_sw {len(sw)}; M_start {sum(ms)/len(ms):+.3f}, M_end {sum(me)/len(me):+.3f}, "
                 f"B*dM = {B*dM:+.3f} -> field {lab} the reversal")
# also the pulse-free equilibrium net moment along z in each field (direction the field favours)
for bz in (0.5, 10, -0.5, -10):
    N = ncell(13, bz)
    m = [net_M(float(r["fe_last2"]), float(r["gd_last2"])) for r in N]
    L.append(f"   pulse-free N13 B {bz:+5g}: M(last 2 ps) mean {sum(m)/len(m):+.3f} muB/atom")
m0 = [net_M(float(r["fe_start"]), float(r["gd_start"])) for r in ncell(13, 0)]
L.append(f"   pulse-free N13 B = 0: M(start) mean {sum(m0)/len(m0):+.3f} muB/atom")
L.append("")
L.append("== C3: Ostler sentence kept only if neither 10 T direction lowers P below B = 0 (Fisher p < 0.05)")
L.append(f"   {'KEEP' if not c3_fail else 'REMOVE (lowered: ' + ', '.join(c3_fail) + ')'}")

(RES / "ctrl_summary.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
with open(RES / "ctrl_cells.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(cells[0]))
    w.writeheader()
    w.writerows(cells)
print("\n".join(L))
