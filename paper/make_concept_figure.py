"""Fig. 1: conceptual flow of ultrafast demagnetization research and where
this work sits (three-temperature atomistic spin-lattice dynamics in LAMMPS)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(10, 6.4))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")

def box(x, y, w, h, text, fc, fontsize=9, weight="normal"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.12",
                                fc=fc, ec="0.25", lw=1.1))
    ax.text(x + w/2, y + h/2, text, ha="center", va="center",
            fontsize=fontsize, weight=weight)

def arrow(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=16, lw=1.3, color="0.25"))

# Row 1: discovery / experiment
box(0.3, 8.3, 4.4, 1.3, "Discovery & experiments\nsub-ps demagnetization in Ni (Beaurepaire 1996)\nTR-MOKE, XMCD, THz emission", "#dbeafe", 9)
box(5.3, 8.3, 4.4, 1.3, "All-optical switching (AOS)\nGdFeCo: Stanciu 2007, Radu 2011,\nOstler 2012 (heat-driven, helicity-independent)", "#dbeafe", 9)

# Row 2: phenomenological models
box(0.3, 6.2, 9.4, 1.2, "Phenomenological / macroscopic models\ntwo- and three-temperature models (2TM/3TM), M3TM, LLB micromagnetics", "#fef3c7", 9)
arrow(2.5, 8.3, 2.5, 7.5); arrow(7.5, 8.3, 7.5, 7.5)

# Row 3: atomistic simulation, two branches
box(0.3, 3.9, 4.4, 1.5, "Atomistic spin dynamics (ASD)\nVAMPIRE, Ostler 2012\nspins on a FIXED lattice\n(no phonon / strain dynamics)", "#fde2e2", 9)
box(5.3, 3.9, 4.4, 1.5, "LAMMPS SPIN (Tranchida 2018)\ncoupled spin + lattice MD, but\nspin bath = single GLOBAL constant T\n(no local electron-temperature coupling)", "#fde2e2", 9)
arrow(3.5, 6.2, 2.5, 5.4); arrow(6.5, 6.2, 7.5, 5.4)

# Row 4: this work
box(1.3, 1.5, 7.4, 1.7,
    "THIS WORK: three-temperature atomistic spin-lattice dynamics in LAMMPS\n"
    "(i) fix langevin/spin/ttm: local, time-varying electron-temperature spin bath ($T_e(\\mathbf{r},t)$ from fix ttm)\n"
    "(ii) diagnosis + correction of the missing per-atom (1/$\\mu_i$) prefactor (fix moment/scale/spin)\n"
    "validated on GdFeCo AOS: switching probability 0.30 → 0.90, $\\tau_{Gd}/\\tau_{Fe}$ restored",
    "#dcfce7", 9, weight="bold")
arrow(2.5, 3.9, 3.6, 3.2); arrow(7.5, 3.9, 6.4, 3.2)

# Row 5: outlook
box(1.8, 0.1, 6.4, 0.9, "Outlook: magnetoelastic effects in AOS, HAMR media, THz spintronics,\nheterogeneous alloys and interfaces with full lattice dynamics", "#ede9fe", 9)
arrow(5.0, 1.5, 5.0, 1.0)

fig.tight_layout()
fig.savefig(r"d:\Claude-Code-R\LAMMPS-Ultfafast-Demag\paper\fig1_concept_flow.png", dpi=300)
print("saved")
