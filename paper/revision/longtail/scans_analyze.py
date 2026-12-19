"""Analyse the 20-ps re-runs of the remaining studies (lt_scans.py) against the rules
pre-stated in SCANS_PLAN_2026-12-18.md (committed in a62807a before submission).

Inputs
  results/scan_ledger_w*.csv   campaigns S, C, Z, F, B2 (one row per run)
  results/e3c_ledger_w*.csv    campaign E3c (E3 at cutoff 3.0 A)
  runs_scans/E3c/<label>/magz.csv   E3c time series (sign criterion, same-sign interval)
  results/lt_merged.csv        campaign A baselines (1100 K, d = 3 and 6, frozen, 20 ps)
  ../../raw_h98, ../../raw_iremb   original t_end ledgers (s2 sensitivity, composition)
  ../e3/results/e3_runs.csv    E3 at 3.4 A (paired by tset, E_abs, rep)

Primary read-out (pre-stated): the sign criterion at 20 ps (sw_sign_last2).
Also reported: production criterion at 20 ps (sw_prod_final) and at t_end (sw_prod_tend).
Statistics: Wilson 95% (single P), two-sided Fisher exact (independent samples),
exact McNemar + Wald interval on dP (paired arms).

Writes results/scans_summary.txt and results/scans_cells.csv.
"""
import csv
import glob
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAPER = HERE.parents[1]
RES = HERE / "results"
Z = 1.959964
CRIT = [("sign", "sw_sign_last2"), ("prod20", "sw_prod_final"), ("tend", "sw_prod_tend")]
MOM_FE, MOM_GD = 1.92, 7.63          # set R (phase2_campaign.SETS["R"], gdfeco_switching.MOM_GD)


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
    """two-sided Fisher exact p (sum of tables no more probable than the observed one)."""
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


def paired(pairs):
    n = len(pairs)
    b = sum(1 for r, t in pairs if r and not t)
    c = sum(1 for r, t in pairs if t and not r)
    dp = (c - b) / n
    h = Z * math.sqrt(max(((b + c) / n - dp * dp) / n, 0.0))
    return n, dp, dp - h, dp + h, b, c, mcnemar_exact(b, c)


def fp(k, n):
    lo, hi = wilson(k, n)
    return f"{k:2d}/{n:<2d} {k/n:.2f} [{lo:.2f},{hi:.2f}]"


# ---------------------------------------------------------------- load
def load(pattern):
    return [r for f in sorted(glob.glob(str(RES / pattern))) for r in csv.DictReader(open(f, newline=""))]


S = load("scan_ledger_w*.csv")
E3C = load("e3c_ledger_w*.csv")
assert len(S) == 760 and len(E3C) == 96, (len(S), len(E3C))
keys = [(r["campaign"], r["arm"], r["eta"], r["param"], r["scale"], r["xgd"], r["nside"], r["bz"],
         r["peak_Te"], r["dmult"], r["rep"]) for r in S]
assert len(set(keys)) == len(keys), "duplicate ledger rows"

A = [r for r in csv.DictReader(open(RES / "lt_merged.csv", newline=""))
     if r["campaign"] == "A" and float(r["peak_Te"]) == 1100]
A3 = [r for r in A if float(r["dmult"]) == 3]
A6 = [r for r in A if float(r["dmult"]) == 6]
assert len(A3) == 20 and len(A6) == 20


def cnt(rows, col):
    return sum(int(r[col]) for r in rows), len(rows)


def sel(**kw):
    return [r for r in S if all(r[k] == v for k, v in kw.items())]


L = ["20-ps re-runs of the remaining studies: analysis against SCANS_PLAN_2026-12-18.md",
     "primary read-out = sign criterion at 20 ps; also production criterion at 20 ps (prod20) and at t_end (tend)",
     f"rows: scan {len(S)}, E3c {len(E3C)}", ""]
cells = []


def add_cell(camp, label, rows):
    d = dict(campaign=camp, cell=label, n=len(rows))
    for name, col in CRIT:
        k, n = cnt(rows, col)
        lo, hi = wilson(k, n)
        d.update({f"k_{name}": k, f"P_{name}": round(k / n, 3), f"lo_{name}": round(lo, 3), f"hi_{name}": round(hi, 3)})
    cells.append(d)
    return d


def line(label, rows):
    return f"  {label:<22s} " + "  ".join(f"{name}: {fp(*cnt(rows, col))}" for name, col in CRIT)


verdicts = []

# ================================================================ S
L.append("== S: damping / anisotropy at 1100 K, d = 6 (x1.0 = campaign A)")
base = A6
L.append(line("x1.0 (campaign A)", base))
add_cell("S", "x1.0", base)
orig = defaultdict(list)
for f in glob.glob(str(PAPER / "raw_h98" / "s2_ledger_w*.csv")):
    for r in csv.DictReader(open(f, newline="")):
        orig[(r["param"], float(r["scale"]))].append(int(r["switched"]))
kb, nb = cnt(base, "sw_sign_last2")
for prm in ["alpha", "K"]:
    for sc in ["0.5", "0.75", "1.5"]:
        rows = sel(campaign="S", param=prm, scale=sc)
        add_cell("S", f"{prm}x{sc}", rows)
        k, n = cnt(rows, "sw_sign_last2")
        o = orig.get((prm, float(sc)), [])
        L.append(line(f"{prm} x{sc}", rows) + f"  | Fisher vs x1.0 (sign) p={fisher(k, n, kb, nb):.3f}"
                 f"  | original t_end ledger {sum(o)}/{len(o)}")
    o = orig.get((prm, 1.0), [])
    L.append(f"  (original t_end ledger {prm} x1.0: {sum(o)}/{len(o)})")
ka, na = cnt(sel(campaign="S", param="alpha", scale="0.5"), "sw_sign_last2")
v = "WITHDRAW collapse (read-out-time effect)" if ka / na >= 0.5 else "KEEP collapse (n=20, 20-ps values)"
verdicts.append(f"S-alpha: P_sign(alpha x0.5) = {ka}/{na} -> rule 'withdraw if >= 0.5' -> {v}")
pk = [fisher(*cnt(sel(campaign="S", param="K", scale=sc), "sw_sign_last2"), kb, nb) for sc in ["0.5", "0.75", "1.5"]]
verdicts.append(f"S-K: Fisher p vs x1.0 = {', '.join(f'{p:.3f}' for p in pk)} -> "
                + ("KEEP 'anisotropy-independent'" if min(pk) > 0.05 else "REPORT K dependence"))
L.append("")

# ================================================================ C
L.append("== C: composition at 1100 K, d = 6 (original seeds)")
orig = defaultdict(list)
for f in glob.glob(str(PAPER / "raw_h98" / "comp_ledger_w*.csv")) + glob.glob(str(PAPER / "raw_iremb" / "comp_ledger_w*.csv")):
    for r in csv.DictReader(open(f, newline="")):
        orig[round(float(r["x"]), 2)].append(int(r["switched"]))
XS = sorted({float(r["xgd"]) for r in S if r["campaign"] == "C"})
Pc, Pt, comp_rows = {}, {}, []
for x in XS:
    rows = sel(campaign="C", xgd=f"{x:g}")
    add_cell("C", f"x={x:g}", rows)
    o = orig[round(x, 2)]
    k, n = cnt(rows, "sw_sign_last2")
    Pc[x] = k / n
    Pt[x] = cnt(rows, "sw_prod_tend")[0] / n
    # sublattice |m_z| over the last 2 ps of the 20-ps run (bath at 300 K from t = 2.4 ps)
    mfe = sum(abs(float(r["fe_last2"])) for r in rows) / n
    mgd = sum(abs(float(r["gd_last2"])) for r in rows) / n
    net = (1 - x) * MOM_FE * mfe - x * MOM_GD * mgd
    comp_rows.append((x, mfe, mgd, net))
    L.append(line(f"x={x:.2f}", rows) + f"  | original t_end ledger {sum(o)}/{len(o)}"
             f"  | <|m_Fe|>={mfe:.3f} <|m_Gd|>={mgd:.3f} net(muB/atom)={net:+.3f}")
win = [x for x in XS if Pc[x] >= 0.5]
win_t = [x for x in XS if Pt[x] >= 0.5]
win_o = [x for x in XS if orig[round(x, 2)] and sum(orig[round(x, 2)]) / len(orig[round(x, 2)]) >= 0.5]
x0 = MOM_FE / (MOM_FE + MOM_GD)
xc300 = None
for (xa, _, _, na_), (xb, _, _, nb_) in zip(comp_rows, comp_rows[1:]):
    if na_ > 0 >= nb_:
        xc300 = xa + na_ * (xb - xa) / (na_ - nb_)
        break
centre = (min(win) + max(win)) / 2 if win else float("nan")
L.append(f"  window P_sign>=0.5 at 20 ps: {min(win):g}-{max(win):g} (centre {centre:.3f}); "
         f"t_end (these runs): {min(win_t):g}-{max(win_t):g}; original ledger: {min(win_o):g}-{max(win_o):g}")
L.append(f"  compensation (equal gyromagnetic ratios in the model, so magnetization = angular momentum): "
         f"T=0: x={x0:.3f}; from last-2-ps sublattice |m_z| (~300 K, ~17 ps after cooling): "
         + (f"x={xc300:.3f}" if xc300 else "no sign change of net moment in the grid"))
step = 0.02
shift_lo = abs(min(win) - min(win_o)) / step
shift_hi = abs(max(win) - max(win_o)) / step
verdicts.append(f"C-window: 20 ps {min(win):g}-{max(win):g} vs original t_end {min(win_o):g}-{max(win_o):g} "
                f"(shift {shift_lo:.0f}/{shift_hi:.0f} grid steps) -> "
                + ("statements stand (<=1 step)" if max(shift_lo, shift_hi) <= 1 else "REWRITE composition statements"))
cc = [c for c in [x0, xc300] if c is not None]
verdicts.append(f"C-centre: window centre {centre:.3f}; compensation T=0 {x0:.3f}"
                + (f", ~300 K {xc300:.3f}" if xc300 else "") + " -> "
                + ("phrase 'centred on compensation' may be used (within +-0.02 of "
                   + ("both" if all(abs(centre - c) <= 0.02 for c in cc) else "one") + ")"
                   if any(abs(centre - c) <= 0.02 for c in cc) else "phrase stays REMOVED"))
L.append("")

# ================================================================ Z, F
for camp, col, vals, base_lab, name in [("Z", "nside", ["16", "18"], "N_side 13", "size"),
                                         ("F", "bz", ["0.5", "10"], "0 T", "field")]:
    L.append(f"== {camp}: {name} at 1100 K, d = 3 ({base_lab} = campaign A)")
    L.append(line(f"{base_lab} (A)", A3))
    add_cell(camp, base_lab, A3)
    kb, nb = cnt(A3, "sw_sign_last2")
    ps = []
    for v_ in vals:
        rows = sel(campaign=camp, **{col: v_})
        add_cell(camp, f"{col}={v_}", rows)
        k, n = cnt(rows, "sw_sign_last2")
        p = fisher(k, n, kb, nb)
        ps.append(p)
        pt = fisher(*cnt(rows, "sw_prod_tend"), *cnt(A3, "sw_prod_tend"))
        L.append(line(f"{col}={v_}", rows) + f"  | Fisher vs base: sign p={p:.3f}, tend p={pt:.3f}")
    verdicts.append(f"{camp}: Fisher p (sign) = {', '.join(f'{p:.3f}' for p in ps)} -> "
                    + (f"KEEP '{name}-converged/insensitive'" if min(ps) > 0.05 else f"REPORT {name} dependence"))
    L.append("")

# ================================================================ B2
L.append("== B2: E2 with cutoff 3.0 A at informative cells (paired by rep; live - frozen)")
CELLS = sorted({(float(r["peak_Te"]), float(r["dmult"])) for r in S if r["campaign"] == "B2"})
by = {}
for r in S:
    if r["campaign"] == "B2":
        arm = "frozen" if r["arm"] == "frozen" else f"eta{r['eta']}"
        by[(arm, float(r["peak_Te"]), float(r["dmult"]), int(r["rep"]))] = r
for te, d in CELLS:
    fr = [by[("frozen", te, d, i)] for i in range(20)]
    add_cell("B2", f"frozen {te:g}K d{d:g}", fr)
    L.append(line(f"{te:g}K d{d:g} frozen", fr))
    for eta in ["0", "3", "6"]:
        lv = [by[(f"eta{eta}", te, d, i)] for i in range(20)]
        add_cell("B2", f"eta{eta} {te:g}K d{d:g}", lv)
        n, dp, lo, hi, b, c, p = paired([(int(a["sw_sign_last2"]), int(z["sw_sign_last2"])) for a, z in zip(fr, lv)])
        L.append(line(f"   eta={eta}", lv) + f"  | dP(sign)={dp:+.2f} [{lo:+.2f},{hi:+.2f}] p={p:.3f}")
L.append("  pooled over the 5 cells (n = 100 pairs per eta):")
ok = True
for crit, col in CRIT:
    for eta in ["0", "3", "6"]:
        pr = [(int(by[("frozen", te, d, i)][col]), int(by[(f"eta{eta}", te, d, i)][col]))
              for te, d in CELLS for i in range(20)]
        n, dp, lo, hi, b, c, p = paired(pr)
        L.append(f"    {crit:<6s} eta={eta}: dP={dp:+.3f} [{lo:+.3f},{hi:+.3f}]  b(frozen only)={b} c(live only)={c}  McNemar p={p:.3f}")
        if crit == "sign" and not (p > 0.05 and lo >= -0.10 and hi <= 0.10):
            ok = False
verdicts.append("B2: " + ("every eta: p > 0.05 and 95% CI within +-0.10 -> 'rigid lattice adequate in this model' may be stated"
                          if ok else "rule NOT met -> report lattice effect as found (sign, size, cells)"))
L.append("")

# ================================================================ E3c
L.append("== E3c: E3 with cutoff 3.0 A vs E3 at 3.4 A (same seeds, paired)")
STEP0, DT, LAST, FM_EPS = 35000, 0.0002, 2.0, 0.02


def e3_metrics(d):
    mz = []
    for ln in (d / "magz.csv").read_text().splitlines()[1:]:
        s, fe, gd = ln.split(",")
        mz.append((int(s), float(fe), float(gd)))
    t = [(s - STEP0) * DT for s, _, _ in mz]
    tend = t[-1]
    last = [(fe, gd) for (s, fe, gd), tt in zip(mz, t) if tt >= tend - LAST]
    fe_l = sum(a for a, _ in last) / len(last)
    gd_l = sum(b for _, b in last) / len(last)
    fe0, gd0 = mz[0][1], mz[0][2]
    sw = int(fe_l * fe0 < 0 and gd_l * gd0 < 0 and all(a * fe_l > 0 for a, _ in last))
    fm = sum(t[i] - t[i - 1] for i in range(1, len(mz))
             if mz[i][1] * mz[i][2] > 0 and abs(mz[i][1]) > FM_EPS and abs(mz[i][2]) > FM_EPS)
    return sw, fm, tend


old = {(r["tset"], float(r["e_abs"]), int(r["rep"])): r
       for r in csv.DictReader(open(HERE.parent / "e3" / "results" / "e3_runs.csv", newline=""))}
new = {}
for r in E3C:
    lab = f"e3_{r['tset']}_E{float(r['e_abs']):g}_eta{float(r['eta']):g}_B{r['bulk']}_r{r['rep']}"
    sw, fm, tend = e3_metrics(HERE / "runs_scans" / "E3c" / lab)
    new[(r["tset"], float(r["e_abs"]), int(r["rep"]))] = dict(sw_sign=sw, sw_prod=int(r["switched"]), fm=fm, tend=tend,
                                                              te_peak=float(r["te_peak"]), tl=float(r["tl_final"]))
L.append("  tset E_abs  | 3.0 A: P_sign            P_prod    same-sign runs | 3.4 A: P_sign  P_prod | paired dP_sign [CI] p | Te_pk")
fm_rev, n_rev = 0, 0
cellP = {}
for key in sorted({(k[0], k[1]) for k in new}):
    reps = sorted(k[2] for k in new if (k[0], k[1]) == key)
    nv = [new[(*key, i)] for i in reps]
    ov = [old[(*key, i)] for i in reps]
    ks, kp = sum(x["sw_sign"] for x in nv), sum(x["sw_prod"] for x in nv)
    kfm = sum(1 for x in nv if x["fm"] > 0)
    fm_rev += sum(1 for x in nv if x["sw_sign"] and x["fm"] > 0)
    n_rev += sum(x["sw_sign"] for x in nv)
    cellP[key] = ks / len(nv)
    n, dp, lo, hi, b, c, p = paired([(int(o["sw_sign"]), x["sw_sign"]) for o, x in zip(ov, nv)])
    cells.append(dict(campaign="E3c", cell=f"{key[0]} {key[1]:.0e}", n=len(nv), k_sign=ks, P_sign=round(ks / len(nv), 3),
                      lo_sign=round(wilson(ks, len(nv))[0], 3), hi_sign=round(wilson(ks, len(nv))[1], 3),
                      k_prod20=kp, P_prod20=round(kp / len(nv), 3)))
    L.append(f"  {key[0]} {key[1]:.0e} | {fp(ks, len(nv))}  {kp}/{len(nv)}   {kfm}/{len(nv)}          | "
             f"{sum(int(o['sw_sign']) for o in ov)}/{len(ov)}       {sum(int(o['sw_prod']) for o in ov)}/{len(ov)}   | "
             f"{dp:+.2f} [{lo:+.2f},{hi:+.2f}] p={p:.3f} | {sum(x['te_peak'] for x in nv)/len(nv):.0f}")
frac = fm_rev / n_rev if n_rev else float("nan")
L.append(f"  same-sign interval in reversing runs (3.0 A, sign criterion): {fm_rev}/{n_rev} = {frac:.2f}")
p3, p4 = cellP[("JA22", 3e8)], cellP[("JA22", 4e8)]
okE3 = p3 <= 0.25 and p4 >= 0.75 and frac >= 0.75
verdicts.append(f"E3c: JA22 P_sign(3e8)={p3:.2f} (<=0.25?), P_sign(4e8)={p4:.2f} (>=0.75?), same-sign {frac:.2f} (>=0.75?) -> "
                + ("KEEP E3 conclusions" if okE3 else "NARROW E3 claims to the 3.0 A results"))
L.append("")

L.append("== VERDICTS (pre-stated rules)")
L += ["  " + v for v in verdicts]
txt = "\n".join(L)
print(txt)
(RES / "scans_summary.txt").write_text(txt + "\n", encoding="utf-8")
cols = sorted({k for c in cells for k in c}, key=lambda k: (k not in ("campaign", "cell", "n"), k))
with open(RES / "scans_cells.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    w.writerows(cells)
