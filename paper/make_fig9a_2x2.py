"""Fig. 9(a) rebuilt as a 2x2 panel grid with ~2x larger fonts, replotted
from the existing switched-replica dump of
gdfeco_representative_figure_corrected.py (analysis/gdfeco/
gdfeco_repfigcorr_seed0.dump) -- no LAMMPS rerun needed."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import gdfeco_switching as gfc
from gdfeco_representative_figure_corrected import parse_dump, make_schedule

HERE = Path(__file__).resolve().parent
DUMP = HERE.parent / "analysis" / "gdfeco" / "gdfeco_repfigcorr_seed0.dump"
PEAK_TE = 1400.0
DURATION_MULT = 2.0
DT = gfc.DT

plt.rcParams.update({
    "font.size": 20, "axes.labelsize": 22, "axes.titlesize": 19,
    "xtick.labelsize": 17, "ytick.labelsize": 17, "legend.fontsize": 17,
})


def main():
    frames = parse_dump(DUMP)
    steps_sorted = sorted(frames.keys())
    base = int(1000 * DURATION_MULT)
    hold = int(2000 * DURATION_MULT)
    target_steps = [0, base, base + base // 2, base + base + hold]
    snap_steps = [min(steps_sorted, key=lambda s: abs(s - t)) for t in target_steps]
    stage_labels = [
        "t = 0 (initial antiparallel order)",
        f"t = {snap_steps[1]*DT:.2f} ps (end of peak pulse)",
        f"t = {snap_steps[2]*DT:.2f} ps (mid-relaxation)",
        f"t = {snap_steps[3]*DT:.2f} ps (final, switched)",
    ]

    Z_SLAB = 1.0 * gfc.LATTICE_A
    fig, axes = plt.subplots(2, 2, figsize=(16, 15.5), sharex=True, sharey=True)
    for ax, step, label in zip(axes.flat, snap_steps, stage_labels):
        data = frames[step]
        d = data[data[:, 4] < Z_SLAB]
        ids, types, x, y, z, spx, spy, spz = d.T
        fe = types == 1
        gd = types == 2
        sc = ax.scatter(x[fe], y[fe], c=spz[fe], cmap="RdBu_r", vmin=-1, vmax=1,
                        marker="o", s=95, edgecolors="k", linewidths=0.4,
                        label="Fe (circle)")
        ax.scatter(x[gd], y[gd], c=spz[gd], cmap="RdBu_r", vmin=-1, vmax=1,
                   marker="^", s=125, edgecolors="k", linewidths=0.4,
                   label="Gd (triangle)")
        ax.set_title(label, pad=10)
        ax.set_aspect("equal")
        ax.grid(alpha=0.2)
    for ax in axes[1]:
        ax.set_xlabel(r"x [$\mathrm{\AA}$]")
    for ax in axes[:, 0]:
        ax.set_ylabel(r"y [$\mathrm{\AA}$]")
    axes[0, 0].legend(loc="upper right", framealpha=0.9)
    fig.subplots_adjust(left=0.07, right=0.88, top=0.95, bottom=0.05,
                        wspace=0.10, hspace=0.14)
    cbar = fig.colorbar(sc, ax=axes, shrink=0.8, pad=0.02)
    cbar.set_label(r"$s_z$ (spin z-projection)", fontsize=22)
    cbar.ax.tick_params(labelsize=17)
    fig.savefig(HERE / "fig9a_spin_map_corrected.png", dpi=200)
    print("saved fig9a 2x2")


if __name__ == "__main__":
    main()
