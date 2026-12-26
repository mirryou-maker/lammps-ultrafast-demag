"""Analysis of R8 (pre-equilibrated start) against campaign A, per R8_PLAN_2026-12-19.md.

Reads results/r8_ledger_*.csv (arm "eq") and results/lt_ledger_A_*.csv (reference, T = 0 start),
pairs runs by (T_e0, d, rep) (same production seed = same alloy configuration) and writes
results/r8_summary.txt and results/r8_cells.csv.
"""
import csv
import glob
import math
import random
from pathlib import Path

from lt_r8 import CELLS, N_REP

HERE = Path(__file__).resolve().parent
RES = HERE / "results"


def wilson(k, n, z=1.959964):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, c - h), min(1.0, c + h)


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def load(pattern, key_fields):
    out = {}
    for f in glob.glob(str(RES / pattern)):
        for r in csv.DictReader(open(f, newline="")):
            out[tuple(r[k] for k in key_fields)] = r
    return out


def main():
    eq = load("r8_ledger_*.csv", ("peak_Te", "dmult", "rep"))
    a = {k: v for k, v in load("lt_ledger_A_*.csv", ("peak_Te", "dmult", "rep")).items()}
    lines, cells, pairs = [], [], {"sign": [], "tend": []}
    lines.append("R8: pre-equilibrated start (eq) vs T=0 start (campaign A), frozen lattice, set R")
    lines.append(f"runs found: eq {len(eq)} / {len(CELLS) * N_REP}")
    hdr = (f"{'T_e0':>5} {'d':>3} {'n':>3}  {'crit':5}  {'P_A [95% CI]':22} {'P_eq [95% CI]':22} "
           f"{'dP':>6}  A-only eq-only  McNemar p   side change")
    lines.append(hdr)
    starts = []
    for te, d in CELLS:
        for crit, col in (("sign", "sw_sign_last2"), ("tend", "sw_prod_tend")):
            xa, xe = [], []
            for rep in range(N_REP):
                k = (f"{te:g}", f"{d:g}", str(rep))
                if k in eq and k in a:
                    if eq[k]["seed"] != a[k]["seed"]:
                        raise SystemExit(f"seed mismatch {k}")
                    xa.append(int(a[k][col]))
                    xe.append(int(eq[k][col]))
                    pairs[crit].append((xa[-1], xe[-1]))
                    if crit == "sign":
                        starts.append((float(eq[k]["fe_start"]), float(eq[k]["gd_start"])))
            n = len(xa)
            if n == 0:
                continue
            pa, pe = sum(xa) / n, sum(xe) / n
            la, ha = wilson(sum(xa), n)
            le, he = wilson(sum(xe), n)
            b = sum(1 for u, v in zip(xa, xe) if u and not v)
            c = sum(1 for u, v in zip(xa, xe) if v and not u)
            side = (pa - 0.5) * (pe - 0.5) < 0          # strictly opposite sides (a cell at exactly 0.5 is on neither)
            boundary = (te, d) != (1100.0, 6.0)
            lines.append(f"{te:5.0f} {d:3.0f} {n:3d}  {crit:5}  {pa:.2f} [{la:.2f},{ha:.2f}]       "
                         f"{pe:.2f} [{le:.2f},{he:.2f}]       {pe - pa:+.2f}  {b:6d} {c:7d}   "
                         f"{mcnemar_exact(b, c):8.3f}   {'YES' if side and boundary else ('yes (headline)' if side else 'no')}")
            cells.append(dict(peak_Te=f"{te:g}", d=f"{d:g}", criterion=crit, n=n, P_A=f"{pa:.3f}",
                              A_lo=f"{la:.3f}", A_hi=f"{ha:.3f}", P_eq=f"{pe:.3f}", eq_lo=f"{le:.3f}",
                              eq_hi=f"{he:.3f}", dP=f"{pe - pa:+.3f}", A_only=b, eq_only=c,
                              mcnemar_p=f"{mcnemar_exact(b, c):.4f}", side_change=int(side),
                              boundary_cell=int(boundary)))
    if starts:
        mf = sum(s[0] for s in starts) / len(starts)
        mg = sum(s[1] for s in starts) / len(starts)
        lines.append(f"\nmean m_z at the pulse start (eq arm, n={len(starts)}): Fe {mf:+.3f}, Gd {mg:+.3f}"
                     " (campaign A starts at +1/-1)")
    rng = random.Random(20261219)
    verdict = ""
    for crit in ("sign", "tend"):
        pr = pairs[crit]
        if not pr:
            continue
        n = len(pr)
        dp = sum(e - u for u, e in pr) / n
        boots = []
        for _ in range(20000):
            s = [pr[rng.randrange(n)] for _ in range(n)]
            boots.append(sum(e - u for u, e in s) / n)
        boots.sort()
        lo, hi = boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]
        b = sum(1 for u, e in pr if u and not e)
        c = sum(1 for u, e in pr if e and not u)
        lines.append(f"pooled {crit}: n={n} pairs, dP(eq-A) = {dp:+.3f} [{lo:+.3f}, {hi:+.3f}] "
                     f"(bootstrap 95%), A-only {b}, eq-only {c}, exact McNemar p = {mcnemar_exact(b, c):.4f}")
        if crit == "sign":
            side_any = any(c_["side_change"] and c_["boundary_cell"] for c_ in cells
                           if c_["criterion"] == "sign")
            if lo >= -0.10 and hi <= 0.10 and not side_any:
                verdict = "RULE 1 (no effect claimed): pooled interval within +-0.10 and no boundary cell changes side"
            elif lo > 0 or hi < 0 or side_any:
                verdict = ("RULE 2 (effect): " + ("pooled interval excludes 0; " if (lo > 0 or hi < 0) else "")
                           + ("a boundary cell changes side of P=0.5" if side_any else ""))
            else:
                verdict = "RULE 3 (inconclusive): interval includes 0 but exceeds +-0.10; no cell changes side"
    complete = len(eq) == len(CELLS) * N_REP
    lines.append(f"\nVERDICT (primary, sign at 20 ps){'' if complete else ' [INCOMPLETE DATA]'}: {verdict}")
    txt = "\n".join(lines)
    (RES / "r8_summary.txt").write_text(txt + "\n")
    with open(RES / "r8_cells.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cells[0].keys()))
        w.writeheader()
        w.writerows(cells)
    print(txt)


if __name__ == "__main__":
    main()
