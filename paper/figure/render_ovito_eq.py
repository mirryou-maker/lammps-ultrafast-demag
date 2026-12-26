"""Per-atom rendering of the headline GdFeCo run from the 300 K start (main-text microscopic figure).

Input: ../revision/longtail/runs_r8_ovito/r8_eq_T1100_d6_r0/ovito_eq.dump (copied from iREMB),
       written by lt_r8_ovito.py every 1000 steps (0.2 ps) from the pulse start; that re-run reproduces
       the ledger run's m_z(t) (check.txt next to the dump).
Rendering as in ../render_ovito_switch.py (submitted version): spin arrows, orange = Fe, purple = Gd,
thin z-slab, central crop. Panel titles give the time after the pulse start and the sublattice m_z of
the whole system in that frame (computed from the dump).
Output: fig_microscopic_eq.png (this folder), panels in ovito_frames_eq/.
"""
from pathlib import Path

import numpy as np
from ovito.io import import_file
from ovito.modifiers import SliceModifier
from ovito.vis import OpenGLRenderer, VectorVis, Viewport

HERE = Path(__file__).resolve().parent
DUMP = HERE.parent / "revision" / "longtail" / "runs_r8_ovito" / "r8_eq_T1100_d6_r0" / "ovito_eq.dump"
OUT_DIR = HERE / "ovito_frames_eq"
OUT_DIR.mkdir(exist_ok=True)
DT = 0.0002
N_PULSE = 35000
N_SIDE, A = 13, 3.6
L = N_SIDE * A
Z_SLAB = 2.5 * A
CROP_SIDE = L / np.sqrt(5.0)
CENTER = L / 2.0
FE_COLOR = (0.90, 0.45, 0.0)
GD_COLOR = (0.45, 0.0, 0.55)
TARGETS = [(0.0, "pulse start (300 K equilibrium)"), (1.2, r"end of $T_e^0$ stage"),
           (2.2, "both sublattices near zero"), (20.0, "end of run")]


def spins(data):
    def col(i):
        for k in (f"c_outsp.{i}", f"c_outsp[{i}]"):
            if k in data.particles:
                return np.array(data.particles[k])
        raise KeyError(i)
    return np.column_stack([col(1), col(2), col(3)])


def add_spin_vectors(frame, data):
    vec = spins(data)
    types = np.array(data.particles.particle_types)
    vfe = vec.copy(); vfe[types != 1] = 0.0
    vgd = vec.copy(); vgd[types != 2] = 0.0
    p = data.particles_.create_property("SpinVecFe", data=vfe)
    p.vis = VectorVis(color=FE_COLOR, width=0.20, scaling=2.13, alignment=VectorVis.Alignment.Center)
    p = data.particles_.create_property("SpinVecGd", data=vgd)
    p.vis = VectorVis(color=GD_COLOR, width=0.20, scaling=2.13, alignment=VectorVis.Alignment.Center)
    pt = data.particles_.particle_types_
    pt.type_by_id_(1).radius = 0.12
    pt.type_by_id_(2).radius = 0.12
    data.cell_.vis.enabled = False


def main():
    src = import_file(str(DUMP))
    n = src.source.num_frames
    steps, mz = [], []
    for f in range(n):
        d = src.compute(f)
        steps.append(int(d.attributes["Timestep"]))
        s, ty = spins(d), np.array(d.particles.particle_types)
        mz.append((s[ty == 1, 2].mean(), s[ty == 2, 2].mean()))
    t = (np.array(steps) - N_PULSE) * DT
    print(f"{n} frames, t = {t[0]:.2f} .. {t[-1]:.2f} ps")

    pipe = src
    pipe.add_to_scene()
    pipe.modifiers.append(add_spin_vectors)
    pipe.modifiers.append(SliceModifier(normal=(0, 0, 1), distance=Z_SLAB, slab_width=2 * Z_SLAB))
    pipe.modifiers.append(SliceModifier(normal=(1, 0, 0), distance=CENTER, slab_width=CROP_SIDE))
    pipe.modifiers.append(SliceModifier(normal=(0, 1, 0), distance=CENTER, slab_width=CROP_SIDE))

    paths, labels, lines = [], [], []
    for k, (tt, what) in enumerate(TARGETS):
        fi = int(np.argmin(np.abs(t - tt)))
        pipe.compute(fi)
        vp = Viewport(type=Viewport.Type.Perspective, camera_dir=(-1, -1, -0.6), camera_pos=(60, 60, 40))
        vp.zoom_all()
        vp.fov = 0.55
        out = OUT_DIR / f"panel_{k}.png"
        vp.render_image(filename=str(out), size=(900, 900), frame=fi, renderer=OpenGLRenderer(),
                        background=(1, 1, 1))
        paths.append(out)
        labels.append(f"t = {t[fi]:.1f} ps: {what}\n"
                      f"$m_{{z,\\mathrm{{Fe}}}}={mz[fi][0]:+.2f}$, $m_{{z,\\mathrm{{Gd}}}}={mz[fi][1]:+.2f}$")
        lines.append(f"panel {k}: frame {fi}, t = {t[fi]:.2f} ps, m_Fe {mz[fi][0]:+.4f}, m_Gd {mz[fi][1]:+.4f}")
    (OUT_DIR / "panels.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.image as mpimg
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 7.8))
    for ax, p, lab in zip(axes.flat, paths, labels):
        ax.imshow(mpimg.imread(p))
        ax.set_title(lab, fontsize=8.5)
        ax.axis("off")
    axes.flat[0].legend(handles=[Line2D([0], [0], color=FE_COLOR, lw=4, label="Fe"),
                                 Line2D([0], [0], color=GD_COLOR, lw=4, label="Gd")],
                        loc="upper left", fontsize=8, framealpha=0.9)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.01, wspace=0.03, hspace=0.16)
    fig.savefig(HERE / "fig_microscopic_eq.png", dpi=300)
    print(HERE / "fig_microscopic_eq.png")


if __name__ == "__main__":
    main()
