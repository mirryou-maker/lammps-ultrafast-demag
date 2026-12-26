"""POST HOC (written 2026-12-23 after the independent review of that day; not pre-registered).

Question: the 300 K start states have m_z,Fe ~ 0.66-0.70 at the pulse start, below the
equilibrium |m_Fe| = 0.745 of the thermostat test (fdt_summary.txt, PROD 300 K), i.e. the
order parameter is tilted by a common angle (finite-size, Goldstone-like). Does the
start-state m_z,Fe predict switching?

Data: EQ phase-diagram runs (eq_ledger_w*.csv campaign PD plus the identical r8 runs),
sign criterion at 20 ps (sw_sign_last2). Non-saturated cells only (0 < k < n).
Statistic: sum over cells of the switched runs' centred start m_z,Fe (cell mean removed);
null: outcomes permuted within each cell (stratified), two-sided.
Usage: python eq_tilt_check.py   -> results/eq_tilt_check.txt
"""
import csv
import glob
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
NPERM = 20000


def load(pattern):
    return [r for f in sorted(glob.glob(str(RES / pattern))) for r in csv.DictReader(open(f, newline=""))]


rows = [r for r in load("eq_ledger_w*.csv") if r["campaign"] == "PD"] + load("r8_ledger_w*.csv")
cells = defaultdict(list)
for r in rows:
    cells[(float(r["peak_Te"]), float(r["dmult"]))].append((float(r["fe_start"]), float(r["gd_start"]),
                                                            int(r["sw_sign_last2"])))
fe = np.array([x[0] for c in cells.values() for x in c])
gd = np.array([x[1] for c in cells.values() for x in c])
out = [__doc__.strip().splitlines()[0],
       f"PD runs: {len(fe)} in {len(cells)} cells; start m_z,Fe mean {fe.mean():.3f} (sd {fe.std(ddof=1):.3f}), "
       f"m_z,Gd mean {gd.mean():.3f} (sd {gd.std(ddof=1):.3f})"]
mfe, mgd = 0.7452, 0.5492        # fdt_summary.txt, PROD 300 K, |m| per sublattice
out.append(f"ratio to equilibrium |m| (PROD 300 K: Fe {mfe}, Gd {mgd}): Fe {fe.mean() / mfe:.3f}, "
           f"Gd {abs(gd.mean()) / mgd:.3f} -> common tilt ~ {math.degrees(math.acos(fe.mean() / mfe)):.0f} deg")

ns = [(np.array([x[0] for x in c]), np.array([x[2] for x in c])) for c in cells.values()]
ns = [(x - x.mean(), s) for x, s in ns if 0 < s.sum() < len(s)]
obs = sum(x[s == 1].sum() for x, s in ns)
diff = (sum(x[s == 1].sum() for x, s in ns) / sum(s.sum() for _, s in ns)
        - sum(x[s == 0].sum() for x, s in ns) / sum((1 - s).sum() for _, s in ns))
rng = np.random.default_rng(20261223)
null = np.array([sum(x[rng.permutation(s) == 1].sum() for x, s in ns) for _ in range(NPERM)])
p = (np.sum(np.abs(null) >= abs(obs) - 1e-12) + 1) / (NPERM + 1)
out.append(f"non-saturated cells: {len(ns)} ({sum(len(s) for _, s in ns)} runs); centred start m_z,Fe, "
           f"switched minus unswitched = {diff:+.4f}; stratified permutation p = {p:.3f} ({NPERM} permutations)")
txt = "\n".join(out)
print(txt)
(RES / "eq_tilt_check.txt").write_text(txt + "\n")
