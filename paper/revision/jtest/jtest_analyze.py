"""Analyse the J_FeFe 0.4% sensitivity test (jtest.py ledgers in results/).

sw: per cell, P(switch) for J_prod and J_Radu with Wilson 95% CI, and an exact
    two-sided McNemar test on the paired (same alloy + seed) outcomes.
eq: m_Fe, m_Gd (last-5-ps average) per T for both J, and their differences.
Writes results/jtest_summary.txt and results/jtest_merged.csv.
"""
import csv
import glob
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "results"


def wilson(k, n, z=1.959964):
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
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


rows = []
for f in sorted(glob.glob(str(RES / "jtest_ledger_w*.csv"))):
    with open(f, newline="") as fh:
        rows += list(csv.DictReader(fh))
with open(RES / "jtest_merged.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(sorted(rows, key=lambda r: (r["stage"], float(r["peak_Te"]), float(r["dmult"]),
                                            int(r["rep"]), r["jtag"])))

out = []
out.append(f"J values: prod {rows and [r['j1fefe'] for r in rows if r['jtag']=='prod'][0]} eV, "
           f"radu {[r['j1fefe'] for r in rows if r['jtag']=='radu'][0]} eV")
out.append("\n== sw: switching probability (frozen lattice, set R, alpha 0.01, N=8788) ==")
out.append("peak_Te  dmult  n   P_prod [95% CI]          P_radu [95% CI]          "
           "both  prod-only  radu-only  neither  McNemar p")
sw = [r for r in rows if r["stage"] == "sw"]
cells = sorted({(float(r["peak_Te"]), float(r["dmult"])) for r in sw})
tot_b = tot_c = 0
for te, d in cells:
    cell = [r for r in sw if float(r["peak_Te"]) == te and float(r["dmult"]) == d]
    by = {}
    for r in cell:
        by.setdefault(int(r["rep"]), {})[r["jtag"]] = int(r["switched"])
    seeds_ok = all(len({r["seed"] for r in cell if int(r["rep"]) == k}) == 1 for k in by)
    pairs = [(v["prod"], v["radu"]) for v in by.values() if "prod" in v and "radu" in v]
    n = len(pairs)
    kp = sum(a for a, _ in pairs)
    kr = sum(b for _, b in pairs)
    both = sum(1 for a, b in pairs if a and b)
    b_ = sum(1 for a, b in pairs if a and not b)
    c_ = sum(1 for a, b in pairs if b and not a)
    nei = n - both - b_ - c_
    tot_b += b_
    tot_c += c_
    lp, hp = wilson(kp, n)
    lr, hr = wilson(kr, n)
    out.append(f"{te:7g}  {d:5g}  {n:2d}  {kp/n:.3f} [{lp:.3f},{hp:.3f}]   "
               f"{kr/n:.3f} [{lr:.3f},{hr:.3f}]   {both:4d}  {b_:9d}  {c_:9d}  {nei:7d}  "
               f"{mcnemar_exact(b_, c_):.3f}   seeds_paired={seeds_ok}")
out.append(f"pooled discordant pairs: prod-only {tot_b}, radu-only {tot_c}, "
           f"exact McNemar p = {mcnemar_exact(tot_b, tot_c):.3f}")

out.append("\n== eq: equilibrium sublattice magnetization (alpha 0.1, avg over 10-15 ps) ==")
out.append("T_e    mFe_prod  mFe_radu  dFe       mGd_prod  mGd_radu  dGd")
eq = [r for r in rows if r["stage"] == "eq"]
for t in sorted({float(r["peak_Te"]) for r in eq}):
    v = {r["jtag"]: r for r in eq if float(r["peak_Te"]) == t}
    fp, fr = float(v["prod"]["mfe_avg"]), float(v["radu"]["mfe_avg"])
    gp, gr = float(v["prod"]["mgd_avg"]), float(v["radu"]["mgd_avg"])
    out.append(f"{t:5g}  {fp:8.4f}  {fr:8.4f}  {fr-fp:+.4f}   {gp:8.4f}  {gr:8.4f}  {gr-gp:+.4f}")

txt = "\n".join(out)
print(txt)
(RES / "jtest_summary.txt").write_text(txt + "\n", encoding="utf-8")

# pooled paired difference P_radu - P_prod with Wald CI for paired proportions
n_tot = 40 * len(cells)
dlt = (tot_c - tot_b) / n_tot
se = math.sqrt(tot_b + tot_c - (tot_c - tot_b) ** 2 / n_tot) / n_tot
line = f"pooled paired dP (radu-prod) = {dlt:+.3f}, 95% CI [{dlt-1.96*se:+.3f}, {dlt+1.96*se:+.3f}]"
print(line)
with open(RES / "jtest_summary.txt", "a", encoding="utf-8") as fh:
    fh.write(line + "\n")
