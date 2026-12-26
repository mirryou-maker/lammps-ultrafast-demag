"""Recompute the Sec. 3.1 three-temperature numbers (t90 of the lattice, late-time
temperatures) from the stored g20_n10 run (paper/threetemp_g20_n10.log and
paper/threetemp_tuned_runs_g20n10/Te_snap_g20_n10.*), using the same t90 rule as
paper/gdfeco_threetemp_tuned.py (first t where T_lattice >= T0 + 0.9*(Tend-T0))."""
import re, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[3]
DT = 0.0002
rows, on = [], False
for line in (P / "threetemp_g20_n10.log").read_text().splitlines():
    if re.match(r"\s*Step\s+c_tlat", line): on = True; continue
    if on:
        p = line.split()
        if len(p) == 3 and re.match(r"^-?\d+$", p[0]): rows.append([float(v) for v in p])
        elif p and p[0] == "Loop": on = False
th = np.array(rows); t = th[:, 0] * DT; tl = th[:, 1]; ts = th[:, 2]
tgt = tl[0] + 0.9 * (tl[-1] - tl[0]); t90 = t[np.where(tl >= tgt)[0][0]]
te = []
for f in (P / "threetemp_tuned_runs_g20n10").glob("Te_snap_g20_n10.*"):
    v = [float(l.split()[-1]) for l in f.read_text().splitlines() if l.strip() and not l.startswith("#")]
    te.append((int(f.suffix[1:]) * DT, np.mean(v)))
te = np.array(sorted(te))
print(f"thermo rows {len(t)}, t = {t[0]:.2f}..{t[-1]:.2f} ps")
print(f"T_lattice start {tl[0]:.1f} K, end {tl[-1]:.1f} K, 90% target {tgt:.1f} K -> t90 = {t90:.2f} ps")
for a, b in [(4.5, 5.5), (5, 7), (5, 10), (10, t[-1]), (15, t[-1])]:
    m = (t >= a) & (t <= b); me = (te[:, 0] >= a) & (te[:, 0] <= b)
    print(f"window {a:.1f}-{b:.1f} ps: <T_lat>={tl[m].mean():.0f}  <T_spin>={ts[m].mean():.0f} (sd {ts[m].std():.0f})  <T_e>={te[me,1].mean():.0f}")
