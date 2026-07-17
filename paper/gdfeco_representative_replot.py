"""Re-render the representative-figure dump (STRATEGY.md 9.46) as a
cleaner, publication-style 2D "spin map" (top-down view, marker shape =
species, marker color = spz) instead of the overplotted 3D quiver version,
which was too dense to read. Reuses the dump file already produced by
gdfeco_representative_figure.py (no new LAMMPS run).
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from gdfeco_representative_figure import parse_dump, DT, PEAK_TE, J1_FEGD, DURATION_MULT
import gdfeco_switching as gfc

HERE = Path(__file__).resolve().parent
DUMP_PATH = HERE / "gdfeco" / "gdfeco_repfig_seed5.dump"

# thin single-layer slab so individual atoms/markers are distinguishable
Z_SLAB_MAX = 1.0 * gfc.LATTICE_A


def main():
    frames = parse_dump(DUMP_PATH)
    steps_sorted = sorted(frames.keys())

    base = int(1000 * DURATION_MULT)
    hold = int(2000 * DURATION_MULT)
    target_steps = [0, base, base + base // 2, base + base + hold]
    snap_steps = [min(steps_sorted, key=lambda s: abs(s - t)) for t in target_steps]

    stage_labels = [
        "t=0\n(initial antiparallel order)",
        f"t={snap_steps[1]*DT:.3f} ps\n(end of peak pulse, $T_e$={PEAK_TE:.0f} K)",
        f"t={snap_steps[2]*DT:.3f} ps\n(mid-relaxation)",
        f"t={snap_steps[3]*DT:.3f} ps\n(final, switched state)",
    ]

    fig, axes = plt.subplots(1, 4, figsize=(21, 5), sharex=True, sharey=True)

    for ax, step, label in zip(axes, snap_steps, stage_labels):
        data = frames[step]
        mask = data[:, 4] < Z_SLAB_MAX
        d = data[mask]
        ids, types, x, y, z, spx, spy, spz = d.T

        fe_mask = types == 1
        gd_mask = types == 2

        sc = ax.scatter(x[fe_mask], y[fe_mask], c=spz[fe_mask], cmap="RdBu_r",
                         vmin=-1, vmax=1, marker="o", s=55, edgecolors="k",
                         linewidths=0.3, label="Fe (circle)")
        ax.scatter(x[gd_mask], y[gd_mask], c=spz[gd_mask], cmap="RdBu_r",
                    vmin=-1, vmax=1, marker="^", s=75, edgecolors="k",
                    linewidths=0.3, label="Gd (triangle)")

        ax.set_title(label, fontsize=10)
        ax.set_xlabel(r"x [$\mathrm{\AA}$]")
        ax.set_aspect("equal")
        ax.grid(alpha=0.2)

    axes[0].set_ylabel(r"y [$\mathrm{\AA}$]")
    axes[0].legend(loc="upper right", fontsize=8, framealpha=0.9)

    fig.subplots_adjust(left=0.035, right=0.90, top=0.78, bottom=0.08, wspace=0.08)
    cbar = fig.colorbar(sc, ax=axes, shrink=0.85, pad=0.02)
    cbar.set_label(r"$s_z$ (spin z-projection)")

    fig.suptitle(
        f"GdFeCo heat-induced magnetization switching: representative spin map\n"
        f"(N=8788 atoms, single atomic layer shown; $J_{{Fe-Gd}}$={J1_FEGD} eV, "
        f"peak $T_e$={PEAK_TE:.0f} K, cooling duration $\\times${DURATION_MULT} "
        "-- STRATEGY.md 9.46)\nMarker shape = species (Fe circle / Gd triangle), "
        "color = $s_z$ (red = +z / Fe's initial direction, blue = -z / Gd's initial direction)",
        fontsize=11)
    png_path = HERE / "gdfeco_representative_spin_map.png"
    fig.savefig(png_path, dpi=200)
    print(f"Saved {png_path}")


if __name__ == "__main__":
    main()
