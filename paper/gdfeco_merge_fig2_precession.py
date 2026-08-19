"""Merge the independent long-timescale (1 ns) precession benchmark
(make_longprecession.py, formerly Supplementary Fig. S6) into main-text
Fig. 2 as panels (c)/(d), natively plotted (not a raster inset) so the
time axis is not cropped and panel sizing matches (a)/(b) exactly.

Requires longprecession.csv (t/step, mx, my, mz), produced by a fixed
version of make_longprecession.py that no longer truncates its log/output.
"""
import math
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
FIGDIR = HERE / "figure"
DT = 0.0002
K_ANISO = 5.0384e-5
ALPHA = 0.01
HBAR = 6.582119569e-4

# --- panels (a)/(b): single-Fe demag/remag/tail trajectory ---
d = np.genfromtxt(HERE / "single_fe_dynamics.csv", delimiter=",", names=True)
t_ps, mz_fe, mnorm_fe = d["time_ps"], d["magz"], d["magnorm"]

# --- panels (c)/(d): long-precession benchmark, native re-plot ---
p = np.genfromtxt(HERE / "longprecession.csv", delimiter=",", names=True)
t_ns = p["step"] * DT / 1000.0
mx, my, mz_prec = p["mx"], p["my"], p["mz"]
mperp = np.hypot(mx, my)
w_ref = 2 * K_ANISO / HBAR * np.mean(mz_prec[:20])
rate_ref = ALPHA * w_ref / (1 + ALPHA ** 2)
env = mperp[0] * np.exp(-rate_ref * (t_ns * 1000.0))

fig, axes = plt.subplots(2, 2, figsize=(11, 8))
(axa, axb), (axc, axd) = axes

early = t_ps <= 5.0
axa.plot(t_ps[early], mz_fe[early], lw=1.2, color="tab:blue", label="$m_z$")
axa.plot(t_ps[early], mnorm_fe[early], lw=1.2, color="tab:gray", ls="--", label="$|m|$")
axa.axvspan(0, 0.2, color="tab:red", alpha=0.12, label="pulse (ultrafast demag)")
axa.axvspan(0.2, 1.0, color="tab:green", alpha=0.12, label="remagnetization")
axa.set_xlabel("time (ps)")
axa.set_ylabel("magnetization")
axa.text(-0.14, 1.05, "(a)", transform=axa.transAxes, fontsize=15, fontweight="bold")
axa.legend(fontsize=8)

axb.plot(t_ps / 1000.0, mz_fe, lw=0.5, color="tab:blue", label="$m_z$")
axb.plot(t_ps / 1000.0, mnorm_fe, lw=0.5, color="tab:gray", label="$|m|$")
axb.set_xlabel("time (ns)")
axb.set_ylabel("magnetization")
axb.text(-0.14, 1.05, "(b)", transform=axb.transAxes, fontsize=15, fontweight="bold")
axb.legend(fontsize=8)

axc.plot(t_ns, mx, lw=0.6, color="tab:blue")
axc.plot(t_ns, env, "--", color="tab:red", lw=1.6, label="LLG envelope")
axc.plot(t_ns, -env, "--", color="tab:red", lw=1.6)
axc.set_xlabel("time (ns)")
axc.set_ylabel("$m_x$")
axc.text(-0.14, 1.05, "(c)", transform=axc.transAxes, fontsize=15, fontweight="bold")
axc.legend(fontsize=8)

axd.plot(t_ns, mz_prec, lw=1, color="tab:blue")
axd.set_xlabel("time (ns)")
axd.set_ylabel("$m_z$")
axd.text(-0.14, 1.05, "(d)", transform=axd.transAxes, fontsize=15, fontweight="bold")

fig.tight_layout()
fig.savefig(FIGDIR / "fig_single_fe_dynamics.png", dpi=200)
print("saved 2x2 figure/fig_single_fe_dynamics.png (native re-plot, no raster insets)")
