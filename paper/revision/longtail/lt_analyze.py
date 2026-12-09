"""Analyse the long-tail re-runs (lt_campaign.py ledgers in results/).

Three switching criteria are compared for every run (see lt_campaign.py):
  prod_tend  production criterion (both sublattices sign-reversed AND |m_z| > 0.2)
             at the production run end t_end = 0.8 d ps
  prod_final the same criterion at t = 20 ps
  sign       E3 sign criterion on the last-2-ps averages (both reversed, no
             m_z,Fe sign change inside the window)

Campaign A (production phase diagram, frozen lattice, cutoff 3.4 A, production seeds)
  A1  reproduction check: prod_tend against the production ledger (same seeds),
      per cell and pooled (exact McNemar on paired outcomes; fraction of runs
      whose final m_Gd agrees with production to 1e-4, i.e. bit-identical runs)
  A2  P(T_e0, d) with Wilson 95% CI under each criterion
  A3  d_c(T_e0) per criterion: grid value (smallest d with P >= 0.5) and the
      linear interpolation of the first upward crossing of P = 0.5, with a
      bootstrap over reps (B_BOOT resamples, fixed RNG seed) for the
      interpolated d_c and for the probability that d_c(T_e0) is non-increasing
  A4  late changes between t_end and 20 ps (switched -> not, not -> switched),
      and final-state diagnostics (|m_Gd|, |m_Fe| over the last 2 ps,
      Fe sign stability)
Campaign B (E2 with the exchange cutoff lowered to 3.0 A, E2 seeds)
  B1  P per arm and criterion; exact McNemar of each live arm vs frozen, per
      cell and pooled (paired dP with Wald CI)
  B2  cutoff comparison against E2 (cutoff 3.4 A, same seeds): frozen arm
      (identical neighbour shells, so only machine/build noise is expected) and
      the live-minus-frozen dP at 3.4 A vs 3.0 A
  B3  mean coordination within 3.0 / 3.4 A and final lattice temperature

Partial ledgers are fine: cells with n < N_FULL are flagged with '*'.
Writes results/lt_merged.csv, lt_cells.csv, lt_dc.csv and lt_summary.txt.

All of this is a post-hoc analysis motivated by E2 (2026-12-09); report it as such.
"""
import csv
import glob
import math
import random
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAPER = HERE.parents[1]
RES = HERE / "results"
Z = 1.959964
N_FULL = 20
B_BOOT = 2000
RNG_SEED = 20261209
CRIT = ["prod_tend", "prod_final", "sign"]
COL = {"prod_tend": "sw_prod_tend", "prod_final": "sw_prod_final", "sign": "sw_sign_last2"}


# ---------------------------------------------------------------- statistics
def wilson(k, n, z=Z):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def paired(pairs):
    """pairs: (x_ref, x_test) 0/1. Returns n, dP, lo, hi, b (ref-only), c (test-only), McNemar p."""
    n = len(pairs)
    if n == 0:
        return 0, float("nan"), float("nan"), float("nan"), 0, 0, 1.0
    b = sum(1 for r, t in pairs if r and not t)
    c = sum(1 for r, t in pairs if t and not r)
    dp = (c - b) / n
    h = Z * math.sqrt(max(((b + c) / n - dp * dp) / n, 0.0))
    return n, dp, dp - h, dp + h, b, c, mcnemar_exact(b, c)


def fmt_p(k, n):
    if n == 0:
        return "   --            "
    lo, hi = wilson(k, n)
    return f"{k/n:.2f} [{lo:.2f},{hi:.2f}]{'*' if n < N_FULL else ' '}"


def dc_grid(P, ds):
    """smallest d with P >= 0.5, None if none (P: dict d -> prob)."""
    return next((d for d in ds if d in P and P[d] >= 0.5), None)


def dc_interp(P, ds):
    """first upward crossing of 0.5, linearly interpolated between grid points.
    Returns ds[0] if already >= 0.5 at the smallest d (a lower bound), None if never."""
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
    if not xs:
        return float("nan")
    i = q * (len(xs) - 1)
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


# ---------------------------------------------------------------- load
def load_lt():
    rows, seen = [], {}
    for f in sorted(glob.glob(str(RES / "lt_ledger_*_w*.csv"))):
        with open(f, newline="") as fh:
            for r in csv.DictReader(fh):
                k = (r["campaign"], r["arm"], r["eta"], r["peak_Te"], r["dmult"], r["rep"])
                if k in seen:          # a resumed job could in principle write a duplicate
                    if seen[k]["gd_final"] != r["gd_final"]:
                        print(f"WARNING: duplicate key {k} with different results; keeping the first")
                    continue
                seen[k] = r
                rows.append(r)
    rows.sort(key=lambda r: (r["campaign"], r["arm"], r["eta"], float(r["peak_Te"]),
                             float(r["dmult"]), int(r["rep"])))
    return rows


def load_production():
    """(te, d, rep) -> (switched, final_fe, final_gd, seed) from the production phase-2 ledgers."""
    out = {}
    for f in ["phase2_ledger.csv", "phase2_ledger_h98.csv"] + [f"phase2_ledger_w{k}.csv" for k in range(4)]:
        fp = PAPER / f
        if not fp.exists():
            continue
        for r in csv.DictReader(open(fp, newline="")):
            if (r["stage"], r["set"], r["alpha"], r["nside"]) == ("full_a001", "R", "0.01", "13"):
                out[(float(r["peak_Te"]), float(r["dmult"]), int(r["rep"]))] = (
                    int(r["switched"]), float(r["final_fe"]), float(r["final_gd"]), r["seed"])
    return out


def load_e2():
    """(arm, te, d, rep) -> switched, main grid only (bulk 100, gp 20), cutoff 3.4 A."""
    out = {}
    fp = PAPER / "revision" / "e2" / "results" / "e2_merged.csv"
    for r in csv.DictReader(open(fp, newline="")):
        if r["arm"] == "live" and (r["bulk"] != "100" or r["gp"] != "20"):
            continue
        a = "frozen" if r["arm"] == "frozen" else f"live_eta{r['eta']}"
        out[(a, float(r["peak_Te"]), float(r["dmult"]), int(r["rep"]))] = int(r["switched"])
    return out


def arm_of(r):
    return "frozen" if r["arm"] == "frozen" else f"live_eta{r['eta']}"


rows = load_lt()
if not rows:
    raise SystemExit("no long-tail ledger rows in results/")
with open(RES / "lt_merged.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

# out[camp][(arm, te, d)][rep] = row
out = {"A": defaultdict(dict), "B": defaultdict(dict)}
for r in rows:
    out[r["campaign"]][(arm_of(r), float(r["peak_Te"]), float(r["dmult"]))][int(r["rep"])] = r


def outcome(r, crit):
    return int(r[COL[crit]])


L = ["Long-tail re-runs (t_total = 20 ps; post-hoc analysis, 2026-12-09)", ""]
cells_out, dc_out = [], []
nA, nB = sum(len(v) for v in out["A"].values()), sum(len(v) for v in out["B"].values())
L.append(f"runs present: A {nA} / 1120, B {nB} / 1200   ('*' marks cells with n < {N_FULL})")
L.append("")

# ================================================================ campaign A
A = out["A"]
if A:
    prod = load_production()
    TES = sorted({k[1] for k in A})
    DS = sorted({k[2] for k in A})

    # ---- A1 reproduction
    L.append("== A1: reproduction of the production runs (prod_tend vs production ledger, same seeds)")
    pairs_all, exact, ncmp, seed_bad = [], 0, 0, 0
    L.append(f"{'Te0':>6} {'d':>3} | {'P_prod':>17} | {'P_tend (rerun)':>17} | McNemar p")
    for te in TES:
        for d in DS:
            o = A.get(("frozen", te, d), {})
            pr = [(prod[(te, d, i)][0], outcome(o[i], "prod_tend")) for i in sorted(o) if (te, d, i) in prod]
            for i in o:
                if (te, d, i) in prod:
                    ncmp += 1
                    seed_bad += prod[(te, d, i)][3] != o[i]["seed"]
                    exact += abs(prod[(te, d, i)][2] - float(o[i]["gd_tend"])) < 1.5e-4 and \
                        abs(prod[(te, d, i)][1] - float(o[i]["fe_tend"])) < 1.5e-4
            pairs_all += pr
            if not pr:
                continue
            n, dp, lo, hi, b, c, p = paired(pr)
            L.append(f"{te:6g} {d:3g} | {fmt_p(sum(x for x, _ in pr), n)} | {fmt_p(sum(y for _, y in pr), n)} | {p:.2f}")
    n, dp, lo, hi, b, c, p = paired(pairs_all)
    L.append(f"pooled: n={n} prod-only={b} rerun-only={c} dP={dp:+.3f} [{lo:+.3f},{hi:+.3f}] McNemar p={p:.3g}")
    L.append(f"bit-identical final (m_Fe, m_Gd) at t_end (|diff| < 1.5e-4): {exact} / {ncmp}; "
             f"seed mismatches: {seed_bad}")
    L.append("")

    # ---- A2 phase diagrams per criterion
    P = {c: {} for c in CRIT}            # P[crit][(te, d)] = prob
    for crit in CRIT:
        L.append(f"== A2: P(switch), criterion {crit}  [Wilson 95% CI]")
        L.append(f"{'Te0':>6} | " + " | ".join(f"{'d=' + format(d, 'g'):>18}" for d in DS))
        for te in TES:
            parts = []
            for d in DS:
                o = A.get(("frozen", te, d), {})
                n, k = len(o), sum(outcome(r, crit) for r in o.values())
                parts.append(fmt_p(k, n))
                if n:
                    P[crit][(te, d)] = k / n
                    lo, hi = wilson(k, n)
                    cells_out.append(dict(campaign="A", arm="frozen", criterion=crit, peak_Te=f"{te:g}",
                                          d=f"{d:g}", n=n, k=k, P=f"{k/n:.3f}", lo=f"{lo:.3f}", hi=f"{hi:.3f}"))
            L.append(f"{te:6g} | " + " | ".join(f"{x:>18}" for x in parts))
        L.append("")

    # ---- A3 d_c with bootstrap
    L.append(f"== A3: d_c(Te0): grid = smallest d with P >= 0.5; interp = linear crossing of 0.5 "
             f"(bootstrap over reps, {B_BOOT} resamples)")
    L.append("   '<=2' means P >= 0.5 already at d = 2; '>8' means never reached on the grid")
    rng = random.Random(RNG_SEED)
    for crit in CRIT:
        L.append(f"-- criterion {crit}")
        L.append(f"{'Te0':>6} | {'grid':>5} | {'interp':>6} | {'boot 95% interval':>17} | boot frac >8")
        boot = defaultdict(list)                       # te -> list of interp d_c (inf for none)
        # per-cell outcome vectors
        vec = {(te, d): [outcome(r, crit) for r in A.get(("frozen", te, d), {}).values()] for te in TES for d in DS}
        for _ in range(B_BOOT):
            for te in TES:
                Pb = {}
                for d in DS:
                    v = vec[(te, d)]
                    if v:
                        Pb[d] = sum(v[rng.randrange(len(v))] for _ in v) / len(v)
                x = dc_interp(Pb, DS)
                boot[te].append(x if x is not None else math.inf)
        for te in TES:
            Pt = {d: P[crit][(te, d)] for d in DS if (te, d) in P[crit]}
            g, x = dc_grid(Pt, DS), dc_interp(Pt, DS)
            gs = "<=2" if g == DS[0] else (f"{g:g}" if g is not None else ">8")
            xs = "<=2" if x == DS[0] else (f"{x:.2f}" if x is not None else ">8")
            bt = boot[te]
            fin = [b for b in bt if math.isfinite(b)]
            frac_inf = 1 - len(fin) / len(bt)
            lo, hi = pct(bt, 0.025), pct(bt, 0.975)
            f2 = lambda v: f"{v:.2f}" if math.isfinite(v) else ">8"     # noqa: E731
            iv = f"[{f2(lo)},{f2(hi)}]"
            L.append(f"{te:6g} | {gs:>5} | {xs:>6} | {iv:>17} | {frac_inf:.3f}")
            dc_out.append(dict(campaign="A", arm="frozen", criterion=crit, peak_Te=f"{te:g}", dc_grid=gs,
                               dc_interp=xs, boot_lo=f"{lo:.3f}" if math.isfinite(lo) else "inf",
                               boot_hi=f"{hi:.3f}" if math.isfinite(hi) else "inf",
                               boot_frac_none=f"{frac_inf:.4f}"))
        # monotonicity: fraction of bootstrap replicas in which d_c is non-increasing in Te0
        mono = sum(all(boot[TES[i]][b] >= boot[TES[i + 1]][b] for i in range(len(TES) - 1))
                   for b in range(B_BOOT)) / B_BOOT
        up = [f"{TES[i]:g}->{TES[i+1]:g}: "
              f"{sum(boot[TES[i+1]][b] > boot[TES[i]][b] for b in range(B_BOOT)) / B_BOOT:.3f}"
              for i in range(len(TES) - 1)]
        L.append(f"   bootstrap fraction with d_c non-increasing in Te0 (all steps): {mono:.3f}")
        L.append("   bootstrap P(d_c increases) per step: " + ", ".join(up))
        L.append("")

    # ---- A4 late changes and final state
    L.append("== A4: changes between t_end (0.8 d ps) and 20 ps, and final-state diagnostics")
    L.append(f"{'Te0':>6} {'d':>3} | {'n':>3} | tend->final: lost gained | sign but not prod_final | "
             f"mean|Gd|last2 mean|Fe|last2 | Fe sign unstable")
    tot = defaultdict(int)
    for te in TES:
        for d in DS:
            o = list(A.get(("frozen", te, d), {}).values())
            if not o:
                continue
            lost = sum(1 for r in o if int(r["sw_prod_tend"]) and not int(r["sw_prod_final"]))
            gain = sum(1 for r in o if not int(r["sw_prod_tend"]) and int(r["sw_prod_final"]))
            sig = sum(1 for r in o if int(r["sw_sign_last2"]) and not int(r["sw_prod_final"]))
            uns = sum(1 for r in o if not int(r["fe_sign_stable"]))
            g = sum(abs(float(r["gd_last2"])) for r in o) / len(o)
            f = sum(abs(float(r["fe_last2"])) for r in o) / len(o)
            for k_, v in (("n", len(o)), ("lost", lost), ("gain", gain), ("sig", sig), ("uns", uns)):
                tot[k_] += v
            L.append(f"{te:6g} {d:3g} | {len(o):3d} | {lost:16d} {gain:6d} | {sig:23d} | "
                     f"{g:13.3f} {f:12.3f} | {uns:16d}")
    L.append(f"total: n={tot['n']} lost={tot['lost']} gained={tot['gain']} "
             f"sign-but-not-prod_final={tot['sig']} Fe-sign-unstable={tot['uns']}")
    L.append("")

# ================================================================ campaign B
B = out["B"]
if B:
    e2 = load_e2()
    ARMS = ["frozen", "live_eta0", "live_eta3", "live_eta6"]
    TES = sorted({k[1] for k in B})
    DS = sorted({k[2] for k in B})

    for crit in CRIT:
        L.append(f"== B1: P(switch), cutoff 3.0 A, criterion {crit}  [Wilson 95% CI]; "
                 f"McNemar p vs frozen (eta0/eta3/eta6)")
        L.append(f"{'Te0':>6} {'d':>3} | " + " | ".join(f"{a:>18}" for a in ARMS) + " | p")
        for te in TES:
            for d in DS:
                parts, ps = [], []
                fz = B.get(("frozen", te, d), {})
                for a in ARMS:
                    o = B.get((a, te, d), {})
                    n, k = len(o), sum(outcome(r, crit) for r in o.values())
                    parts.append(fmt_p(k, n))
                    row = None
                    if n:
                        lo, hi = wilson(k, n)
                        row = dict(campaign="B", arm=a, criterion=crit, peak_Te=f"{te:g}", d=f"{d:g}", n=n,
                                   k=k, P=f"{k/n:.3f}", lo=f"{lo:.3f}", hi=f"{hi:.3f}")
                    if a != "frozen":
                        reps = sorted(set(fz) & set(o))
                        _, _, _, _, b, c, p = paired([(outcome(fz[i], crit), outcome(o[i], crit)) for i in reps])
                        ps.append(f"{p:.2f}" if reps else "--")
                        if row:
                            row.update(frozen_only=b, live_only=c, mcnemar_p=f"{p:.4f}")
                    if row:
                        cells_out.append(row)
                L.append(f"{te:6g} {d:3g} | " + " | ".join(f"{x:>18}" for x in parts) + " | " + "/".join(ps))
        L.append("pooled paired live - frozen (all cells present):")
        for a in ARMS[1:]:
            pr = []
            for te in TES:
                for d in DS:
                    fz, o = B.get(("frozen", te, d), {}), B.get((a, te, d), {})
                    pr += [(outcome(fz[i], crit), outcome(o[i], crit)) for i in sorted(set(fz) & set(o))]
            n, dp, lo, hi, b, c, p = paired(pr)
            L.append(f"  {a:10s}: n={n:3d} frozen-only={b:3d} live-only={c:3d} dP={dp:+.3f} "
                     f"[{lo:+.3f},{hi:+.3f}] McNemar p={p:.3g}")
        L.append("")

    # ---- B2 cutoff comparison against E2 (E2 = production criterion at t_end, cutoff 3.4)
    L.append("== B2: cutoff 3.4 A (E2) vs 3.0 A (B), production criterion at t_end, same seeds")
    for a in ARMS:
        pr = []
        for (arm, te, d), o in B.items():
            if arm == a:
                pr += [(e2[(a, te, d, i)], int(o[i]["sw_prod_tend"])) for i in o if (a, te, d, i) in e2]
        n, dp, lo, hi, b, c, p = paired(pr)
        L.append(f"  {a:10s}: n={n:3d} P(3.4)={sum(x for x, _ in pr)/max(n,1):.3f} "
                 f"P(3.0)={sum(y for _, y in pr)/max(n,1):.3f} dP={dp:+.3f} [{lo:+.3f},{hi:+.3f}] "
                 f"McNemar p={p:.3g}")
    L.append("  live - frozen dP at each cutoff (pairs where all four outcomes exist):")
    for a in ARMS[1:]:
        p34, p30 = [], []
        for (arm, te, d), o in B.items():
            if arm != a:
                continue
            fz = B.get(("frozen", te, d), {})
            for i in o:
                if i in fz and (a, te, d, i) in e2 and ("frozen", te, d, i) in e2:
                    p34.append((e2[("frozen", te, d, i)], e2[(a, te, d, i)]))
                    p30.append((int(fz[i]["sw_prod_tend"]), int(o[i]["sw_prod_tend"])))
        r34, r30 = paired(p34), paired(p30)
        L.append(f"  {a:10s}: n={r34[0]:3d}  dP(3.4)={r34[1]:+.3f} [{r34[2]:+.3f},{r34[3]:+.3f}] p={r34[6]:.3g}"
                 f"  |  dP(3.0)={r30[1]:+.3f} [{r30[2]:+.3f},{r30[3]:+.3f}] p={r30[6]:.3g}")
    L.append("")

    # ---- B3 coordination and lattice temperature
    L.append("== B3: mean coordination (time-averaged, per run) and final lattice temperature, live arms")
    L.append(f"{'arm':>10} | {'n':>4} | {'coord<3.0':>9} {'coord<3.4':>9} | {'T_l final':>9}")
    for a in ARMS[1:]:
        o = [r for (arm, _, _), v in B.items() if arm == a for r in v.values()]
        c30 = [float(r["coord30"]) for r in o if r["coord30"]]
        c34 = [float(r["coord34"]) for r in o if r["coord34"]]
        tl = [float(r["tl_final"]) for r in o if r["tl_final"]]
        mean = lambda x: sum(x) / len(x) if x else float("nan")   # noqa: E731
        L.append(f"{a:>10} | {len(o):4d} | {mean(c30):9.4f} {mean(c34):9.4f} | {mean(tl):9.1f}")
    L.append("")

# ---------------------------------------------------------------- write
fn = ["campaign", "arm", "criterion", "peak_Te", "d", "n", "k", "P", "lo", "hi", "frozen_only", "live_only",
      "mcnemar_p"]
with open(RES / "lt_cells.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=fn)
    w.writeheader()
    w.writerows(cells_out)
if dc_out:
    with open(RES / "lt_dc.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(dc_out[0].keys()))
        w.writeheader()
        w.writerows(dc_out)
txt = "\n".join(L) + "\n"
(RES / "lt_summary.txt").write_text(txt, encoding="utf-8")
print(txt)
