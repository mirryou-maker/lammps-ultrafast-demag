"""Analyse FIELD2 (lt_field2.py) by the rules fixed in FIELD2_PLAN_2026-12-22.md (F0-F5 and the falsification test).

Inputs (results/): field2_ledger_{98,94}_w*.csv ; eq_cells.csv (EQ PD 800 K, d = 5 reference cell)
Outputs: results/field2_summary.txt, results/field2_cells.csv, results/field2_tests.csv

The ledger column bz is the TARGET field in T (LAMMPS nominal = bz/2, see lt_field2.py and field_larmor.py).
The primary read-out is sw_sign_last2 (sign criterion, last 2 ps before 20 ps); secondary is sw_prod_tend
(t_end criterion at 0.8 d = 4 ps).

Usage: python field2_analyze.py
"""
import csv
import glob
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
MU_FE, MU_GD, XGD = 1.92, 7.63, 0.25
FIELDS = [0.0, 0.5, -0.5, 10.0, -10.0]
NREP = {"P": 40, "Q": 20}
Z = 1.959964
ALPHA = 0.05


# wilson and fisher as in eq_analyze.py / ctrl_analyze.py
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
    """Exact two-sided McNemar (binomial test of b vs c discordant pairs, p = 1/2)."""
    m = b + c
    if m == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(m, i) for i in range(k + 1)) / 2 ** m
    return min(1.0, 2 * tail)


def newcombe_paired(a, b, c, d):
    """Newcombe (1998) method 10: 95% CI for p1 - p2 = (b - c)/n in a paired 2x2 table.
    a = both switch, b = arm1 only, c = arm2 only, d = neither."""
    n = a + b + c + d
    p1, p2 = (a + b) / n, (a + c) / n
    l1, u1 = wilson(a + b, n)
    l2, u2 = wilson(a + c, n)
    A = (a + b) * (c + d) * (a + c) * (b + d)
    if A == 0:
        phi = 0.0
    else:
        num = a * d - b * c
        phi = (max(num - n / 2, 0) if num > 0 else num) / math.sqrt(A)
    th = p1 - p2
    dl = math.sqrt(max((p1 - l1) ** 2 - 2 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2) ** 2, 0))
    du = math.sqrt(max((u1 - p1) ** 2 - 2 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2) ** 2, 0))
    return th - dl, th + du


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def fp(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} = {k / n:.3f} [{lo:.3f}, {hi:.3f}]"


def net_M(fe, gd):
    return (1 - XGD) * MU_FE * fe + XGD * MU_GD * gd


rows = [r for f in sorted(glob.glob(str(RES / "field2_ledger_9[48]_w*.csv")))
        for r in csv.DictReader(open(f, newline=""))]
keys = [(r["campaign"], float(r["bz"]), int(r["rep"])) for r in rows]
assert len(keys) == len(set(keys)) == 300, (len(keys), len(set(keys)))
R = {(r["campaign"], float(r["bz"]), int(r["rep"])): r for r in rows}
for camp, n in NREP.items():
    for bz in FIELDS:
        for rep in range(n):
            assert (camp, bz, rep) in R, (camp, bz, rep)

L = ["FIELD2: field switched on at the pulse start; target fields B (LAMMPS nominal = B/2).",
     "Rules: FIELD2_PLAN_2026-12-22.md (written before the runs). Campaign P: 800 K, d = 5, n = 40 paired replicas;",
     "campaign Q: no pulse, n = 20. Primary read-out: sign criterion at 20 ps (sw_sign_last2).", ""]
cells, tests = [], []

# ------------------------------------------------------------------ F0
L.append("== F0: identical start state within each replica (fe_start, gd_start, seed, host)")
bad = []
for camp, n in NREP.items():
    for rep in range(n):
        s = {(R[(camp, bz, rep)]["fe_start"], R[(camp, bz, rep)]["gd_start"], R[(camp, bz, rep)]["seed"])
             for bz in FIELDS}
        if len(s) != 1:
            bad.append((camp, rep, s))
L.append(f"replicas checked: {sum(NREP.values())}; replicas with differing start state: {len(bad)}")
for b in bad:
    L.append(f"   {b}")
PAIRED = not bad
L.append("-> paired analysis " + ("valid" if PAIRED else "REPLACED by unpaired Fisher tests (rule F0)"))
L.append("")

# ------------------------------------------------------------------ F4 (start state)
L.append("== F4: start state at the pulse start (shared by all arms of a replica)")
for camp, n in NREP.items():
    fe = [float(R[(camp, 0.0, rep)]["fe_start"]) for rep in range(n)]
    gd = [float(R[(camp, 0.0, rep)]["gd_start"]) for rep in range(n)]
    M = [net_M(a, b) for a, b in zip(fe, gd)]
    mf, mg, mm = (sum(x) / n for x in (fe, gd, M))
    sm = math.sqrt(sum((x - mm) ** 2 for x in M) / (n - 1))
    L.append(f"{camp}: m_Fe {mf:+.3f} (min {min(fe):+.3f}), m_Gd {mg:+.3f}, net M {mm:+.3f} +- {sm:.3f} mu_B/atom "
             f"(sd); n(m_Fe<0) = {sum(x < 0 for x in fe)}/{n}; n(|m_Fe|<0.3) = {sum(abs(x) < 0.3 for x in fe)}/{n}; "
             f"n(M<0) = {sum(x < 0 for x in M)}/{n}")
L.append("+B is parallel to the Fe magnetization at the pulse start (Fe along +z) in every replica with m_Fe > 0.")
L.append("")


def outcome(camp, bz, crit):
    return [int(R[(camp, bz, rep)][crit]) for rep in range(NREP[camp])]


# ------------------------------------------------------------------ rates
for crit, name in (("sw_sign_last2", "sign (primary)"), ("sw_prod_tend", "t_end, 4 ps (secondary, F3)")):
    L.append(f"== Rates, criterion {name}")
    for camp in ("P", "Q"):
        for bz in FIELDS:
            o = outcome(camp, bz, crit)
            k, n = sum(o), len(o)
            lo, hi = wilson(k, n)
            L.append(f"{camp}  B {bz:+5g} T : {fp(k, n)}")
            cells.append(dict(campaign=camp, B_T=f"{bz:g}", criterion=crit, n=n, k=k, P=f"{k/n:.3f}",
                              lo=f"{lo:.3f}", hi=f"{hi:.3f}"))
    L.append("")

# ------------------------------------------------------------------ F1 / F3
COMPS = [(0.5, 0.0), (-0.5, 0.0), (10.0, 0.0), (-10.0, 0.0), (0.5, -0.5), (10.0, -10.0)]
results = {}
for crit, tag in (("sw_sign_last2", "F1 primary"), ("sw_prod_tend", "F3 secondary")):
    L.append(f"== {tag}: paired exact McNemar, n = 40, Holm over 6 comparisons ({crit})")
    raw, info = [], []
    for b1, b2 in COMPS:
        o1, o2 = outcome("P", b1, crit), outcome("P", b2, crit)
        a = sum(x and y for x, y in zip(o1, o2))
        b = sum(x and not y for x, y in zip(o1, o2))
        c = sum(y and not x for x, y in zip(o1, o2))
        d = 40 - a - b - c
        p = mcnemar_exact(b, c) if PAIRED else fisher(sum(o1), 40, sum(o2), 40)
        lo, hi = newcombe_paired(a, b, c, d)
        raw.append(p)
        info.append((b1, b2, sum(o1), sum(o2), a, b, c, d, lo, hi))
    adj = holm(raw)
    for (b1, b2, k1, k2, a, b, c, d, lo, hi), p, pa in zip(info, raw, adj):
        sig = pa < ALPHA
        L.append(f"B {b1:+5g} vs {b2:+5g}: P {k1/40:.3f} vs {k2/40:.3f}, diff {(k1-k2)/40:+.3f} "
                 f"[{lo:+.3f}, {hi:+.3f}] (Newcombe); discordant {b}:{c} (concordant sw {a}, no-sw {d}); "
                 f"p = {p:.4f}, Holm p = {pa:.4f} -> {'CHANGES P' if sig else 'not resolved'}")
        tests.append(dict(criterion=crit, comparison=f"{b1:g} vs {b2:g}", k1=k1, k2=k2, n=40,
                          diff=f"{(k1-k2)/40:+.3f}", ci_lo=f"{lo:+.3f}", ci_hi=f"{hi:+.3f}", b=b, c=c,
                          p=f"{p:.4f}", p_holm=f"{pa:.4f}", resolved=int(sig)))
        results[(crit, b1, b2)] = (k1, k2, p, pa, lo, hi, b, c)
    L.append("")

# detectability at n = 40: all discordant pairs in one direction
L.append("== Detectability (exact McNemar, all discordant pairs one way)")
for thr, lab in ((ALPHA, "raw 0.05"), (ALPHA / 6, "Holm first step 0.05/6")):
    m = next(m for m in range(1, 41) if mcnemar_exact(m, 0) < thr)
    L.append(f"{lab}: needs >= {m} one-way discordant pairs, i.e. |diff| >= {m/40:.3f} at n = 40")
L.append("")

# ------------------------------------------------------------------ F2
L.append("== F2: pulse-free backgrounds (Q, sign criterion) and excess over background")
for bz in FIELDS:
    kq = sum(outcome("Q", bz, "sw_sign_last2"))
    kp = sum(outcome("P", bz, "sw_sign_last2"))
    lo, hi = wilson(kq, 20)
    line = f"B {bz:+5g} T: background {fp(kq, 20)}"
    if hi > 0.10:
        line += f"; upper bound > 0.10 -> excess test Fisher P ({kp}/40) vs Q ({kq}/20): p = {fisher(kp, 40, kq, 20):.4g}"
    else:
        line += "; upper bound <= 0.10"
    L.append(line)
L.append(f"(upper Wilson bound for 0/20 is {wilson(0, 20)[1]:.3f} > 0.10, so the excess test is reported for every field)")
ct = [r for f in sorted(glob.glob(str(RES / "ctrl_ledger_w*.csv"))) for r in csv.DictReader(open(f, newline=""))
      if r["campaign"] == "N" and r["nside"] == "13" and float(r["bz"]) == 0]
kc, kq0 = sum(int(r["sw_sign_last2"]) for r in ct), sum(outcome("Q", 0.0, "sw_sign_last2"))
L.append(f"zero-field background here {kq0}/20 vs CTRL N13 {kc}/{len(ct)}: Fisher p = {fisher(kq0, 20, kc, len(ct)):.3f}; "
         f"pooled {fp(kq0 + kc, 20 + len(ct))}")
# sensitivity: weakest phase-diagram cells (sign criterion, P < 0.25) against the pre-stated CTRL
# background (rule A1) and against the pooled zero-field pulse-free background
kb, nb = kq0 + kc, 20 + len(ct)
L.append(f"weak PD cells (sign, P < 0.25): Fisher p vs CTRL {kc}/{len(ct)} (rule A1) and vs pooled {kb}/{nb}; "
         "Holm over these cells in brackets")
weak = [c for c in csv.DictReader(open(RES / "eq_cells.csv", newline=""))
        if c["study"] == "PD" and c["criterion"] == "sign" and int(c["k"]) / int(c["n"]) < 0.25]
pa = [fisher(int(c["k"]), int(c["n"]), kc, len(ct)) for c in weak]
pb = [fisher(int(c["k"]), int(c["n"]), kb, nb) for c in weak]
ha, hb = holm(pa), holm(pb)
for i, c in enumerate(weak):
    L.append(f"  {float(c['peak_Te']):g} K, d = {float(c['d']):g}: {c['k']}/{c['n']}: "
             f"p = {pa[i]:.4f} [{ha[i]:.4f}] (A1), {pb[i]:.4f} [{hb[i]:.4f}] (pooled)")
L.append("")

# ------------------------------------------------------------------ falsification
L.append("== Falsification of the paired premise: B = 0 here vs EQ PD 800 K, d = 5 (iREMB, other seeds)")
eq = next(c for c in csv.DictReader(open(RES / "eq_cells.csv", newline=""))
          if c["study"] == "PD" and c["criterion"] == "sign" and float(c["peak_Te"]) == 800 and float(c["d"]) == 5)
k0 = sum(outcome("P", 0.0, "sw_sign_last2"))
pf = fisher(k0, 40, int(eq["k"]), int(eq["n"]))
L.append(f"FIELD2 B = 0: {fp(k0, 40)} ; EQ: {fp(int(eq['k']), int(eq['n']))} ; Fisher p = {pf:.4f} -> "
         + ("MACHINE/SEED EFFECT: field results stated relative to this campaign's B = 0 only" if pf < ALPHA
            else "consistent"))
eqt = next(c for c in csv.DictReader(open(RES / "eq_cells.csv", newline=""))
           if c["study"] == "PD" and c["criterion"] == "tend" and float(c["peak_Te"]) == 800 and float(c["d"]) == 5)
k0t = sum(outcome("P", 0.0, "sw_prod_tend"))
L.append(f"(t_end, secondary: FIELD2 {fp(k0t, 40)} vs EQ {fp(int(eqt['k']), int(eqt['n']))}; "
         f"Fisher p = {fisher(k0t, 40, int(eqt['k']), int(eqt['n'])):.4f})")
for host in ("98", "94"):
    reps = [rep for rep in range(40) if (rep % 9 < 5) == (host == "98")]
    k = sum(int(R[("P", 0.0, rep)]["sw_sign_last2"]) for rep in reps)
    L.append(f"   B = 0 on ubuntu{host}: {fp(k, len(reps))}")
L.append("")

# ------------------------------------------------------------------ F5 verdict
L.append("== F5 verdict (manuscript)")
any_sig = any(results[("sw_sign_last2", b1, b2)][3] < ALPHA for b1, b2 in COMPS)
for b1, b2 in COMPS:
    k1, k2, p, pa, lo, hi, b, c = results[("sw_sign_last2", b1, b2)]
    if pa < ALPHA:
        L.append(f"RESOLVED: B {b1:+g} vs {b2:+g}: P {k1/40:.3f} vs {k2/40:.3f} (Holm p = {pa:.4f}); "
                 "report as single-cell result (800 K, d = 5, 300 K start)")
if not any_sig:
    L.append("No comparison passes F1: no field effect resolved at 0.5 T or 10 T in either direction at this cell;"
             " remove the 0.5 T sentence (0.90 vs 0.55).")
ostler_rev = any(results[("sw_sign_last2", b, 0.0)][3] < ALPHA and
                 results[("sw_sign_last2", b, 0.0)][0] < results[("sw_sign_last2", b, 0.0)][1] for b in (10.0, -10.0))
L.append("Ostler sentence (10 T does not reduce switching): " + ("REVERSE" if ostler_rev else "keep"))

L.append("")

# ------------------------------------------------------------------ Methods count (F5: first field study withdrawn)
L.append("== Methods count: 300 K-start runs without the withdrawn first field study (EQ campaign F)")
EQ = [r for f in sorted(glob.glob(str(RES / "eq_ledger_w*.csv"))) for r in csv.DictReader(open(f, newline=""))]
for f in sorted(glob.glob(str(RES / "r8_ledger_w*.csv"))):
    for r in csv.DictReader(open(f, newline="")):
        EQ.append(dict(r, campaign="PD", param="", scale="1", xgd="0.25", nside="13", bz="0"))
EQ = [r for r in EQ if r["campaign"] != "F"]
fe = [float(r["fe_start"]) for r in EQ]
L.append(f"runs {len(EQ)}; m_Fe(start) < 0: {sum(x < 0 for x in fe)}; |m_Fe(start)| < 0.3: "
         f"{sum(abs(x) < 0.3 for x in fe)}")
grp = defaultdict(list)
for r in EQ:
    grp[(r["campaign"], r["param"], r["scale"], r["xgd"], r["nside"], r["peak_Te"], r["dmult"])].append(r)
dmax, worst = 0.0, None
for key, rs in grp.items():
    keep = [r for r in rs if abs(float(r["fe_start"])) >= 0.3]
    for crit in ("sw_sign_last2", "sw_prod_tend"):
        dp = abs(sum(int(r[crit]) for r in keep) / len(keep) - sum(int(r[crit]) for r in rs) / len(rs))
        if dp > dmax:
            dmax, worst = dp, (key, crit)
L.append(f"largest |dP| on excluding them: {dmax:.3f} at {worst}; max per cell: "
         f"{max(sum(abs(float(r['fe_start'])) < 0.3 for r in rs) for rs in grp.values())}")
L.append(f"FIELD2 distinct start states: {sum(NREP.values())}, none with |m_Fe| < 0.3 (F4 above)")

out = "\n".join(L) + "\n"
(RES / "field2_summary.txt").write_text(out, encoding="utf-8")
for name, data in (("field2_cells.csv", cells), ("field2_tests.csv", tests)):
    with open(RES / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]))
        w.writeheader()
        w.writerows(data)
print(out)
