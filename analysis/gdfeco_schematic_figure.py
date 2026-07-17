"""Methods figure (PAPER_STRATEGY.md 5.2 item 8): schematic diagram of
the three-temperature (electron-lattice-spin) coupling architecture
implemented in this project -- fix_ttm's electron-temperature grid feeding
into the new fix langevin/spin/ttm, which drives each atom's spin bath
locally (STRATEGY.md 9.26, 9.56). Pure conceptual diagram, no simulation
data.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent


def box(ax, xy, w, h, text, fc, ec="black", fontsize=10, textcolor="black"):
    x, y = xy
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                         linewidth=1.5, edgecolor=ec, facecolor=fc)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
             fontsize=fontsize, color=textcolor, wrap=True)
    return (x, y, w, h)


def arrow(ax, p1, p2, text=None, color="black", style="-|>", connectionstyle="arc3,rad=0.0",
          text_offset=(0, 0.15)):
    a = FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=18,
                         linewidth=1.8, color=color, connectionstyle=connectionstyle)
    ax.add_patch(a)
    if text:
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        ax.text(mx + text_offset[0], my + text_offset[1], text, ha="center", va="center",
                 fontsize=8.5, color=color)


def main():
    fig, ax = plt.subplots(figsize=(10, 7.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")

    # --- top row: three temperature subsystems ---
    box(ax, (0.4, 6.0), 2.8, 1.3,
        "Electron subsystem\n$T_e(\\mathbf{r}, t)$\n(fix ttm, EXTRA-FIX,\nfinite-difference grid)",
        fc="#ffe0b3", fontsize=9.5)
    box(ax, (3.6, 6.0), 2.8, 1.3,
        "Lattice subsystem\n$T_l(\\mathbf{r}, t)$\n(fix ttm grid + fix nve/spin\n\"lattice moving\", optional)",
        fc="#c9e8c9", fontsize=9.5)
    box(ax, (6.8, 6.0), 2.8, 1.3,
        "Spin subsystem\n$\\mathbf{S}_i(t)$ per atom\n(pair_style spin/exchange,\nfix precession/spin)",
        fc="#c9d9f2", fontsize=9.5)

    # electron-lattice coupling (native to fix ttm)
    arrow(ax, (3.2, 6.65), (3.6, 6.65), color="black")
    ax.text(3.4, 7.05, "$G_{el}(T_e-T_l)$\n(native fix ttm)", ha="center", fontsize=8, color="black")

    # electron-spin coupling: THIS PROJECT'S NEW LINK (curved, highlighted)
    arrow(ax, (1.6, 6.0), (8.2, 6.0), color="#c0392b",
          connectionstyle="arc3,rad=-0.35", style="-|>")
    ax.text(5.0, 4.55, "get_T_electron(x)  [NEW: exposes fix_ttm's\nlocal grid temperature to external code]",
            ha="center", fontsize=8.5, color="#c0392b")

    # --- middle: the new fix itself ---
    box(ax, (2.6, 3.2), 4.8, 1.15,
        "fix langevin/spin/ttm  (NEW C++, this project)\n"
        "per-atom, per-step: query local $T_e$ -> recompute\n"
        "damping/noise -> apply to that atom's spin",
        fc="#f5c6c6", ec="#c0392b", fontsize=9)

    arrow(ax, (5.0, 6.0), (5.0, 4.35), color="#c0392b", connectionstyle="arc3,rad=0.0")

    arrow(ax, (5.0, 3.2), (5.0, 2.2), color="#c0392b")

    # --- bottom: spin bath / LLG integration ---
    box(ax, (2.6, 1.0), 4.8, 1.05,
        "fix nve/spin  (stock LAMMPS)\n"
        "Landau-Lifshitz-Gilbert integration of each\n"
        "atom's spin, driven by exchange field + local thermostat",
        fc="#dfe6f0", fontsize=9)

    # legend
    legend_elems = [
        Line2D([0], [0], color="black", lw=1.8, label="native LAMMPS data flow"),
        Line2D([0], [0], color="#c0392b", lw=1.8, label="new coupling added in this project"),
    ]
    ax.legend(handles=legend_elems, loc="lower right", fontsize=9, frameon=True)

    ax.set_title(
        "Three-temperature (electron-lattice-spin) coupling architecture\n"
        "implemented in LAMMPS for this work (STRATEGY.md 9.26, 9.56)",
        fontsize=12)

    fig.tight_layout()
    png_path = HERE / "gdfeco_ttm_spin_schematic.png"
    fig.savefig(png_path, dpi=200)
    print(f"Saved {png_path}")


if __name__ == "__main__":
    main()
