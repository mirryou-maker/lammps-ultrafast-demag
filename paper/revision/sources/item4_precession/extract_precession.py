"""Recompute the Sec. 3.1 precession-benchmark relative errors from the stored
1-ns trajectory paper/longprecession.csv (written by paper/make_longprecession.py),
with exactly the analysis of make_longprecession.py (no LAMMPS rerun)."""
import math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[3]
DT, K, ALPHA, HBAR = 0.0002, 5.0384e-5, 0.01, 6.582119569e-4
d = np.loadtxt(P / "longprecession.csv", delimiter=",", skiprows=1)
t = d[:, 0] * DT / 1000.0; mx, my, mz = d[:, 1], d[:, 2], d[:, 3]
mperp = np.hypot(mx, my); tps = t * 1000
half = t < 0.5
zc = np.where(np.diff(np.sign(mx[half])))[0]
w = math.pi * (len(zc) - 1) / (tps[zc[-1]] - tps[zc[0]])
wref = 2 * K / HBAR * np.mean(mz[:20])
sel = mperp > 0.02
rate = -np.polyfit(tps[sel], np.log(mperp[sel]), 1)[0]
rref = ALPHA * wref / (1 + ALPHA**2)
print(f"rows {len(t)}, t_end = {t[-1]:.3f} ns")
print(f"omega = {w:.5f} rad/ps, ref {wref:.5f}, rel err {abs(w-wref)/wref:.2e}")
print(f"damping rate = {rate:.5f} /ps, ref {rref:.5f}, rel err {abs(rate-rref)/rref:.2e}")
print(f"periods in 1 ns at omega: {w*1000/(2*math.pi):.1f}; zero crossings used (first 0.5 ns): {len(zc)}")
