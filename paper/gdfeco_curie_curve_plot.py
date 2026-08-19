"""Re-plot the Phase-1.2 bcc-Fe Curie-curve benchmark (phase1_validation.py,
test_curie(), run on ubuntu94, 2026-07-27) for inclusion as a new
Supplementary figure. No new simulation: this reads the existing
phase1_2_curie.csv (10-point M(T) scan, bcc Fe, EAM+spin/exchange hybrid,
Tranchida-2018 SPIN-example J parameterization) and redraws it with the
paper's standard figure style/font sizes.
"""
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent

d = np.genfromtxt(HERE / "phase1_2_curie.csv", delimiter=",", names=True)
temps, ms = d["T_K"], d["m_avg"]

# same "steepest-descent midpoint" Tc estimator used in phase1_validation.py
dm = np.diff(ms) / np.diff(temps)
i = np.argmin(dm)
tc_sim = 0.5 * (temps[i] + temps[i + 1])

fig, ax = plt.subplots(figsize=(7, 5))
ax.plot(temps, ms, "o-", ms=7, color="tab:blue", label=r"simulated $\langle|m|\rangle$")
ax.axvline(1043, color="0.5", ls="--", lw=1.3, label=r"expt. $T_C$(Fe) = 1043 K")
ax.axvline(tc_sim, color="tab:red", ls=":", lw=1.3, label=fr"sim. $T_C\approx${tc_sim:.0f} K")
ax.set_xlabel("bath temperature $T$ (K)")
ax.set_ylabel(r"$\langle|m|\rangle$")
ax.legend(fontsize=10)
fig.tight_layout()
fig.savefig(HERE / "figure" / "fig_curie_curve.png", dpi=300)
print(f"Tc (steepest-descent midpoint) = {tc_sim:.0f} K")
print("saved figure/fig_curie_curve.png")
