"""Paired (same seed) comparison of the 2TM-source-term GdFeCo runs at exchange cutoff 3.4 A
(results/e3_runs.csv) and 3.0 A (results/e3c_runs.csv), sign criterion; exact McNemar per cell.
Quoted in Supplementary S11 ("exact McNemar p >= 0.37 in every cell").
Usage: python e3_cutoff_mcnemar.py   -> results/e3_cutoff_mcnemar.txt
"""
import csv
from pathlib import Path

from scipy.stats import binomtest

RES = Path(__file__).resolve().parent / "results"


def rows(name):
    return {(r["tset"], float(r["e_abs"]), r["rep"]): int(r["sw_sign"])
            for r in csv.DictReader(open(RES / name, newline=""))}


a, b = rows("e3_runs.csv"), rows("e3c_runs.csv")
cells = {}
for k in sorted(set(a) & set(b)):
    cells.setdefault(k[:2], []).append((a[k], b[k]))
out = ["tset  E_abs   n  k(3.4A) k(3.0A)  b  c  McNemar p"]
pmin = 1.0
for (ts, e), v in sorted(cells.items()):
    x = sum(p > q for p, q in v)
    y = sum(q > p for p, q in v)
    p = binomtest(x, x + y).pvalue if x + y else 1.0
    pmin = min(pmin, p)
    out.append(f"{ts}  {e:.0e}  {len(v)}  {sum(p_ for p_, _ in v)}  {sum(q for _, q in v)}  {x}  {y}  {p:.3f}")
out.append(f"smallest McNemar p over cells: {pmin:.3f}")
txt = "\n".join(out)
print(txt)
(RES / "e3_cutoff_mcnemar.txt").write_text(txt + "\n")
