"""Diagnose campaign-A runs that are NOT switched at 20 ps (post-hoc, 2026-12-16).

For every A run, smooth m_z(Fe), m_z(Gd) with a 0.2 ps running mean and classify
the trajectory:
  switched_final   : last-2-ps means have Fe<0 and Gd>0 (= sign criterion)
  never            : not switched at the end and the smoothed state never had
                     Fe<0 and Gd>0 at any time
  back_switched    : not switched at the end, but the smoothed state had Fe<0 and
                     Gd>0 for >= 0.5 ps at some earlier time
  brief            : not switched at the end, reversed state seen only < 0.5 ps
Also reports, for non-switched runs, the final signs (both original / Gd only /
Fe only reversed) and the time of the minimum |m_Gd|.

Output: results/lt_highte_diag.txt, results/lt_highte_diag.csv
Run: python lt_highte_diag.py   (needs runs/ltA_*/magz.csv)
"""
import csv
import glob
import os
import re

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DT_PS = 20.0 / 100000  # 100000 steps = 20 ps
SMOOTH_PS = 0.2
MIN_HOLD_PS = 0.5

pat = re.compile(r"ltA_frozen_T(\d+)_d(\d+)_r(\d+)$")
rows = []
for path in sorted(glob.glob(os.path.join(HERE, "runs", "ltA_*", "magz.csv"))):
    m = pat.search(os.path.basename(os.path.dirname(path)))
    if not m:
        continue
    te, d, r = map(int, m.groups())
    a = np.loadtxt(path, delimiter=",", skiprows=1)
    t = a[:, 0] * DT_PS
    dt = t[1] - t[0]
    w = max(1, int(round(SMOOTH_PS / dt)))
    k = np.ones(w) / w
    fe = np.convolve(a[:, 1], k, mode="valid")
    gd = np.convolve(a[:, 2], k, mode="valid")
    ts = t[w - 1:]
    last = ts >= ts[-1] - 2.0
    fe2, gd2 = a[t >= t[-1] - 2.0, 1].mean(), a[t >= t[-1] - 2.0, 2].mean()
    rev = (fe < 0) & (gd > 0)
    # longest contiguous reversed stretch
    longest, cur = 0, 0
    for v in rev:
        cur = cur + 1 if v else 0
        longest = max(longest, cur)
    hold_ps = longest * dt
    first_rev = float(ts[rev][0]) if rev.any() else float("nan")
    sw = fe2 < 0 and gd2 > 0
    if sw:
        cls = "switched_final"
    elif not rev.any():
        cls = "never"
    elif hold_ps >= MIN_HOLD_PS:
        cls = "back_switched"
    else:
        cls = "brief"
    if fe2 >= 0 and gd2 <= 0:
        fin = "both_original"
    elif fe2 < 0 and gd2 < 0:
        fin = "Fe_only_reversed"
    elif fe2 > 0 and gd2 > 0:
        fin = "Gd_only_reversed"
    else:
        fin = "both_reversed"
    tmin = float(ts[np.argmin(np.abs(gd))])
    rows.append(dict(Te0=te, d=d, rep=r, cls=cls, final=fin, fe_last2=round(fe2, 4),
                     gd_last2=round(gd2, 4), hold_ps=round(hold_ps, 3),
                     first_rev_ps=round(first_rev, 3), t_min_absGd_ps=round(tmin, 3)))

with open(os.path.join(HERE, "results", "lt_highte_diag.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0]))
    wr.writeheader()
    wr.writerows(rows)

L = [f"A runs: {len(rows)}; smoothing {SMOOTH_PS} ps; back_switched needs reversed hold >= {MIN_HOLD_PS} ps",
     "", f"{'Te0':>5} {'d':>2} | {'sw':>3} {'never':>5} {'back':>5} {'brief':>5} | "
     f"non-sw final: both_orig Fe_only Gd_only | median first_rev(back) median hold(back)"]
cells = sorted({(r["Te0"], r["d"]) for r in rows})
tot = {}
for te, d in cells:
    o = [r for r in rows if r["Te0"] == te and r["d"] == d]
    c = {k: sum(r["cls"] == k for r in o) for k in ("switched_final", "never", "back_switched", "brief")}
    ns = [r for r in o if r["cls"] != "switched_final"]
    fc = {k: sum(r["final"] == k for r in ns) for k in ("both_original", "Fe_only_reversed", "Gd_only_reversed")}
    b = [r for r in o if r["cls"] == "back_switched"]
    fr = np.median([r["first_rev_ps"] for r in b]) if b else float("nan")
    hd = np.median([r["hold_ps"] for r in b]) if b else float("nan")
    for k, v in list(c.items()) + list(fc.items()):
        tot[k] = tot.get(k, 0) + v
    if c["switched_final"] < len(o):
        L.append(f"{te:>5} {d:>2} | {c['switched_final']:>3} {c['never']:>5} {c['back_switched']:>5} "
                 f"{c['brief']:>5} | {fc['both_original']:>9} {fc['Fe_only_reversed']:>7} "
                 f"{fc['Gd_only_reversed']:>7} | {fr:>8.2f} {hd:>8.2f}")
L.append("")
L.append("totals: " + ", ".join(f"{k}={v}" for k, v in tot.items()))
L.append("(cells with all runs switched at 20 ps are omitted)")
open(os.path.join(HERE, "results", "lt_highte_diag.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
