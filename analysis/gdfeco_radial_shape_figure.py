"""Methods figure (PAPER_STRATEGY.md 5.2 item 9): old (bcc-Fe-reused) vs
re-derived (STRATEGY.md 9.49) radial exchange shape g(r) for
pair_style spin/exchange, g(r) = 4*ra*(1-J2*ra)*exp(-ra), ra=(r/J3)^2.
Marks the fcc nearest-neighbor distance and the two curves' values there,
visualizing the ~66%->100% effective-coupling correction from 9.49.
"""

import numpy as np
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent

LATTICE_A = 3.6
R_NN = LATTICE_A / np.sqrt(2)   # fcc nearest-neighbor distance, 2.5456 A
R_2NN = LATTICE_A               # fcc second-neighbor distance, 3.6 A
CUTOFF = 3.4

J2_OLD, J3_OLD = 0.2171, 1.841      # reused from the bcc-Fe example (STRATEGY.md 9.27-9.48)
J2_NEW, J3_NEW = 0.4050, 3.1677     # re-derived for this fcc lattice (STRATEGY.md 9.49)


def g(r, J2, J3):
    ra = (r / J3) ** 2
    return 4 * ra * (1 - J2 * ra) * np.exp(-ra)


def main():
    r = np.linspace(0.01, 4.2, 500)
    g_old = g(r, J2_OLD, J3_OLD)
    g_new = g(r, J2_NEW, J3_NEW)

    g_old_nn = g(R_NN, J2_OLD, J3_OLD)
    g_new_nn = g(R_NN, J2_NEW, J3_NEW)

    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    ax.plot(r, g_old, color="tab:red", lw=2,
             label=f"old (bcc-Fe-reused): $J_2$={J2_OLD}, $J_3$={J3_OLD} $\\mathrm{{\\AA}}$")
    ax.plot(r, g_new, color="tab:blue", lw=2,
             label=f"re-derived (this work): $J_2$={J2_NEW}, $J_3$={J3_NEW} $\\mathrm{{\\AA}}$")

    ax.axvline(R_NN, color="gray", ls="--", lw=1)
    ax.axvline(R_2NN, color="gray", ls=":", lw=1)
    ax.axvline(CUTOFF, color="black", ls="-.", lw=1)
    ax.axhline(1.0, color="gray", lw=0.6)
    ax.axhline(0.0, color="gray", lw=0.6)

    ax.plot([R_NN], [g_old_nn], "o", color="tab:red", ms=9, zorder=5)
    ax.plot([R_NN], [g_new_nn], "o", color="tab:blue", ms=9, zorder=5)
    ax.annotate(f"g={g_old_nn:.3f} ({g_old_nn*100:.0f}% of nominal $J_1$)",
                xy=(R_NN, g_old_nn), xytext=(1.0, 0.45),
                fontsize=9, color="tab:red",
                arrowprops=dict(arrowstyle="->", color="tab:red", lw=0.8))
    ax.annotate(f"g={g_new_nn:.3f} (100% of nominal $J_1$, by construction)",
                xy=(R_NN, g_new_nn), xytext=(0.15, 1.15),
                fontsize=9, color="tab:blue",
                arrowprops=dict(arrowstyle="->", color="tab:blue", lw=0.8))

    ax.text(R_NN - 0.08, -0.30, "fcc 1st NN\n(2.546 $\\mathrm{\\AA}$)", ha="right", fontsize=8, color="gray")
    ax.text(R_2NN + 0.08, -0.30, "fcc 2nd NN\n(3.6 $\\mathrm{\\AA}$)", ha="left", fontsize=8, color="gray")
    ax.text(CUTOFF, -0.10, "cutoff (3.4 $\\mathrm{\\AA}$)", ha="center", fontsize=8, color="black",
             rotation=90, va="bottom")

    ax.set_xlim(0, 4.2)
    ax.set_ylim(-0.40, 1.25)
    ax.set_xlabel(r"interatomic distance $r$ [$\mathrm{\AA}$]")
    ax.set_ylabel(r"radial shape function $g(r) = J(r)/J_1$")
    ax.set_title("pair_style spin/exchange radial shape: geometry mismatch and its fix\n"
                 "(STRATEGY.md 9.49)")
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    png_path = HERE / "gdfeco_radial_shape_comparison.png"
    fig.savefig(png_path, dpi=200)
    print(f"Saved {png_path}")
    print(f"g_old(r_NN)={g_old_nn:.4f}, g_new(r_NN)={g_new_nn:.4f}")


if __name__ == "__main__":
    main()
