"""Fig. 1: conceptual flow of ultrafast demagnetization research and where
this work sits. Fonts sized for readability at single-column width in a
Word/PDF page (effective ~2x the earlier version)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

FS = 19          # body text
FS_BOLD = 19     # highlight box

fig, ax = plt.subplots(figsize=(16, 11))
ax.set_xlim(0, 10); ax.set_ylim(-0.35, 10); ax.axis("off")

def box(x, y, w, h, text, fc, fontsize=FS, weight="normal"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.10",
                                fc=fc, ec="0.25", lw=1.4))
    ax.text(x + w/2, y + h/2, text, ha="center", va="center",
            fontsize=fontsize, weight=weight, linespacing=1.25)

def arrow(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=24, lw=2.0, color="0.25"))

# Row 1: discovery / experiment
box(0.15, 8.35, 4.6, 1.35, "Discovery & experiments\nsub-ps demagnetization in Ni\n(Beaurepaire 1996); TR-MOKE, XMCD", "#dbeafe")
box(5.25, 8.35, 4.6, 1.35, "All-optical switching (AOS)\nGdFeCo: Stanciu 2007, Radu 2011,\nOstler 2012 (heat-driven)", "#dbeafe")

# Row 2: phenomenological models
box(0.15, 6.35, 9.7, 1.1, "Phenomenological models\n2TM / 3TM, M3TM, LLB micromagnetics", "#fef3c7")
arrow(2.45, 8.35, 2.45, 7.6); arrow(7.55, 8.35, 7.55, 7.6)

# Row 3: atomistic simulation, two branches
box(0.15, 4.0, 4.6, 1.6, "Atomistic spin dynamics\n(VAMPIRE): spins on a\nFIXED lattice —\nno phonons / strain", "#fde2e2")
box(5.25, 4.0, 4.6, 1.6, "LAMMPS SPIN (2018):\nspin + lattice MD, but\nspin bath = one GLOBAL\nconstant temperature", "#fde2e2")
arrow(3.4, 6.35, 2.45, 5.75); arrow(6.6, 6.35, 7.55, 5.75)

# Row 4: this work
box(0.6, 1.45, 8.8, 1.85,
    "THIS WORK: 3-temperature spin–lattice dynamics in LAMMPS\n"
    "(i) new fix: spin bath follows local $T_e(\\mathbf{r},t)$ of fix ttm\n"
    "(ii) missing per-atom (1/$\\mu_i$) prefactor diagnosed + corrected\n"
    "GdFeCo AOS: P(switch) 0.30 → 0.90, $\\tau_{Gd}/\\tau_{Fe}$ restored",
    "#dcfce7", fontsize=FS_BOLD, weight="bold")
arrow(2.45, 4.0, 3.6, 3.35); arrow(7.55, 4.0, 6.4, 3.35)

# Row 5: outlook
box(1.4, 0.05, 7.2, 0.95, "Outlook: magnetoelastic AOS, HAMR, THz spintronics,\nalloys & interfaces with full lattice dynamics", "#ede9fe")
arrow(5.0, 1.45, 5.0, 1.05)

fig.tight_layout()
fig.savefig(r"d:\Claude-Code-R\LAMMPS-Ultfafast-Demag\paper\fig1_concept_flow.png", dpi=300)
print("saved")
