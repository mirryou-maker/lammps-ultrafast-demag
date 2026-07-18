"""Fig. 2: three-temperature (electron-lattice-spin) coupling architecture
in LAMMPS. Clean rewrite with boxes sized to fit ~19pt text."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D

FS = 18
NEW = "#c0392b"   # red: new coupling added in this work

fig, ax = plt.subplots(figsize=(16, 11))
ax.set_xlim(0, 10); ax.set_ylim(-0.2, 10); ax.axis("off")

def box(x, y, w, h, text, fc, ec="0.2", fontsize=FS, lw=1.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.10",
                                fc=fc, ec=ec, lw=lw))
    ax.text(x + w/2, y + h/2, text, ha="center", va="center",
            fontsize=fontsize, linespacing=1.3)

def arrow(x1, y1, x2, y2, color="0.2", rad=0.0):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=24, lw=2.2, color=color,
                                 connectionstyle=f"arc3,rad={rad}"))

# --- top row: the three subsystems ---
box(0.15, 7.6, 3.0, 1.9, "Electron subsystem\n$T_e(\\mathbf{r},t)$\nfix ttm grid", "#fde8c8")
box(3.55, 7.6, 3.0, 1.9, "Lattice subsystem\n$T_l(\\mathbf{r},t)$\natom positions,\nEAM potential", "#d3ecd3")
box(6.80, 7.6, 3.0, 1.9, "Spin subsystem\n$\\mathbf{s}_i(t)$ per atom\npair spin/exchange,\nfix precession/spin", "#cfdcf0")

# native electron-lattice coupling
arrow(3.15, 8.55, 3.55, 8.55)
ax.text(3.35, 9.75, "$G_{el}(T_e-T_l)$\n(native fix ttm)", ha="center", fontsize=FS - 3)

# --- middle: the new fix ---
box(1.6, 4.1, 6.8, 1.9,
    "fix langevin/spin/ttm   (NEW, this work)\nper atom, per step: query local $T_e$ →\nrecompute damping & noise → apply to spin",
    "#f6d7d7", ec=NEW, lw=2.2)
arrow(1.65, 7.6, 3.6, 6.0, color=NEW, rad=0.15)
ax.text(1.15, 6.6, "get_T_electron(x)\nNEW: exposes the local\ngrid temperature", ha="left", fontsize=FS - 3, color=NEW)

# --- bottom: the integrator ---
box(1.6, 0.9, 6.8, 1.9,
    "fix nve/spin   (stock LAMMPS)\nLLG integration of every spin, driven by\nexchange field + local stochastic thermostat",
    "#e3e8ef")
arrow(5.0, 4.1, 5.0, 2.8, color=NEW)
arrow(8.45, 7.6, 7.1, 2.55, color="0.2", rad=-0.2)

legend = [Line2D([0], [0], color="0.2", lw=3, label="native LAMMPS data flow"),
          Line2D([0], [0], color=NEW, lw=3, label="new coupling (this work)")]
ax.legend(handles=legend, loc="lower left", fontsize=FS - 2, frameon=True)

fig.tight_layout()
fig.savefig(r"d:\Claude-Code-R\LAMMPS-Ultfafast-Demag\paper\fig2_ttm_spin_schematic.png", dpi=300)
print("saved fig2")
