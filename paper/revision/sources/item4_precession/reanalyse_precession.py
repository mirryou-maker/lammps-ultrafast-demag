"""Alternative analysis of the same stored trajectory (paper/longprecession.csv).
The analysis in make_longprecession.py compares against references evaluated at
the INITIAL angle (cos theta0 = <m_z> of the first 20 rows; exponential decay of
m_perp at rate alpha*omega(theta0)), while theta relaxes from 20 deg to ~4.5 deg
during the 1 ns. Here the references follow the angle:
 (1) precession phase: phi(t)=unwrap(atan2(my,mx)) vs  int_0^t (2K/hbar) m_z(t')/(1+a^2) dt'
     (instantaneous frequency omega = (2K/hbar)cos theta(t)/(1+alpha^2), m_z = cos theta for |m|~1)
 (2) damping: for uniaxial anisotropy the LLG solution is exactly
     tan theta(t) = tan theta0 * exp(-lambda*omega0*t), lambda = alpha/(1+alpha^2), omega0 = 2K/hbar,
     so the slope of ln(m_perp/m_z) vs t is compared with lambda*omega0."""
import math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[3]
DT, K, ALPHA, HBAR = 0.0002, 5.0384e-5, 0.01, 6.582119569e-4
d = np.loadtxt(P / "longprecession.csv", delimiter=",", skiprows=1)
t = d[:, 0] * DT; mx, my, mz = d[:, 1], d[:, 2], d[:, 3]   # t in ps
w0 = 2 * K / HBAR; lam = ALPHA / (1 + ALPHA**2)
m = np.sqrt(mx**2 + my**2 + mz**2)
print(f"|m| range {m.min():.6f}..{m.max():.6f};  theta: {math.degrees(math.acos(mz[0]/m[0])):.2f} -> {math.degrees(math.acos(mz[-1]/m[-1])):.2f} deg")
phi = np.unwrap(np.arctan2(my, mx))
cz = mz / m
phi_ref = np.concatenate([[0], np.cumsum(0.5 * (cz[1:] + cz[:-1]) * np.diff(t))]) * w0 / (1 + ALPHA**2)
s = np.sign(phi[-1])
print(f"precession sense sign {s:+.0f}; total phase after {t[-1]:.0f} ps: measured {abs(phi[-1]):.4f} rad, reference {phi_ref[-1]:.4f} rad, rel err {abs(abs(phi[-1])-phi_ref[-1])/phi_ref[-1]:.2e}  ({abs(phi[-1])/2/math.pi:.1f} periods)")
for a, b in [(0, 500), (500, 1000), (0, 1000)]:
    sel = (t >= a) & (t <= b)
    wm = np.polyfit(t[sel], phi[sel], 1)[0]; wr = w0 * cz[sel].mean() / (1 + ALPHA**2)
    print(f"  window {a}-{b} ps: mean omega measured {abs(wm):.5f}, reference w0*<cos theta>/(1+a^2) {wr:.5f}, rel err {abs(abs(wm)-wr)/wr:.2e}")
y = np.log(np.hypot(mx, my) / mz)
slope = -np.polyfit(t, y, 1)[0]
res = y - np.polyval(np.polyfit(t, y, 1), t)
print(f"damping: slope of ln tan theta = {slope:.6f} /ps, reference lambda*w0 = {lam*w0:.6f} /ps, rel err {abs(slope-lam*w0)/(lam*w0):.2e} (max |resid| {np.abs(res).max():.2e})")
