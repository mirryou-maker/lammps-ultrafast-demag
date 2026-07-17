"""Cropped-region version of gdfeco_ovito_render_quiver.py (STRATEGY.md
9.58): same OVITO VectorVis quiver rendering, but restricted to a central
xy region of the box, area ~= L^2/5 of the full box (so linear side
~= L/sqrt(5)), addressing the readability problem noted in 9.58 (arrow
density too high across the full box to see the net reversal clearly).

The full-box version (gdfeco_representative_spin_figure_ovito.png) is
preserved untouched; this script writes a separate file.
"""

import numpy as np
from pathlib import Path

from ovito.io import import_file
from ovito.vis import Viewport, OpenGLRenderer, VectorVis
from ovito.modifiers import SliceModifier

HERE = Path(__file__).resolve().parent
DUMP_PATH = HERE / "gdfeco" / "gdfeco_repfig_seed5.dump"
OUT_DIR = HERE / "ovito_frames_quiver_crop"
OUT_DIR.mkdir(exist_ok=True)

DT = 0.0002
PEAK_TE = 1400.0
DURATION_MULT = 2.0
J1_FEGD = -0.006803

N_SIDE = 13
LATTICE_A = 3.6
L = N_SIDE * LATTICE_A         # 46.8 A, full box side
Z_SLAB = 2.5 * LATTICE_A       # same z-slab thickness as the full-box version

# central crop: area ~= L^2 / 5 -> side = L / sqrt(5), centered on the box
CROP_SIDE = L / np.sqrt(5.0)
CROP_HALF = CROP_SIDE / 2.0
CENTER = L / 2.0

FE_COLOR = (0.90, 0.45, 0.0)   # orange
GD_COLOR = (0.45, 0.0, 0.55)   # purple


def add_spin_vectors(frame, data):
    sx = np.array(data.particles["c_outsp[1]"])
    sy = np.array(data.particles["c_outsp[2]"])
    sz = np.array(data.particles["c_outsp[3]"])
    types = np.array(data.particles.particle_types)
    vec = np.column_stack([sx, sy, sz])

    vec_fe = vec.copy()
    vec_fe[types != 1] = 0.0
    vec_gd = vec.copy()
    vec_gd[types != 2] = 0.0

    # STRATEGY.md 9.60: arrow size reduced to ~2/3 of the 9.59 crop version
    # (width 0.30->0.20, scaling 3.2->2.13) per user request
    p_fe = data.particles_.create_property("SpinVecFe", data=vec_fe)
    p_fe.vis = VectorVis(color=FE_COLOR, width=0.20, scaling=2.13,
                          alignment=VectorVis.Alignment.Center)
    p_gd = data.particles_.create_property("SpinVecGd", data=vec_gd)
    p_gd.vis = VectorVis(color=GD_COLOR, width=0.20, scaling=2.13,
                          alignment=VectorVis.Alignment.Center)

    ptypes = data.particles_.particle_types_
    ptypes.type_by_id_(1).radius = 0.12
    ptypes.type_by_id_(2).radius = 0.12

    data.cell_.vis.enabled = False


def build_pipeline():
    pipeline = import_file(str(DUMP_PATH))
    pipeline.add_to_scene()
    pipeline.modifiers.append(add_spin_vectors)
    # z-slab
    pipeline.modifiers.append(SliceModifier(
        normal=(0, 0, 1), distance=Z_SLAB, slab_width=2 * Z_SLAB, inverse=False))
    # central xy crop, area ~= L^2/5
    pipeline.modifiers.append(SliceModifier(
        normal=(1, 0, 0), distance=CENTER, slab_width=CROP_SIDE, inverse=False))
    pipeline.modifiers.append(SliceModifier(
        normal=(0, 1, 0), distance=CENTER, slab_width=CROP_SIDE, inverse=False))
    return pipeline


def render_frame(pipeline, frame_index, out_path):
    pipeline.compute(frame_index)
    vp = Viewport(type=Viewport.Type.Perspective, camera_dir=(-1, -1, -0.6),
                  camera_pos=(60, 60, 40))
    vp.zoom_all()
    vp.fov = 0.55
    vp.render_image(
        filename=str(out_path),
        size=(900, 900),
        frame=frame_index,
        renderer=OpenGLRenderer(),
        background=(1, 1, 1),
    )


def main():
    pipeline = build_pipeline()
    n_frames = pipeline.source.num_frames
    print(f"Loaded {n_frames} frames from {DUMP_PATH.name}")
    print(f"Full box side L={L:.2f} A, cropped central region side="
          f"{CROP_SIDE:.2f} A (area ~= L^2/5)")

    base = int(1000 * DURATION_MULT)
    hold = int(2000 * DURATION_MULT)
    target_steps = [0, base, base + base // 2, base + base + hold]
    all_steps = [i * 100 for i in range(n_frames)]
    frame_indices = [min(range(n_frames), key=lambda i: abs(all_steps[i] - t))
                      for t in target_steps]
    print("target steps:", target_steps, "-> frame indices:", frame_indices)

    labels = [
        "t=0 (initial antiparallel order)",
        f"t={frame_indices[1]*100*DT:.3f} ps (end of peak pulse, T_e={PEAK_TE:.0f} K)",
        f"t={frame_indices[2]*100*DT:.3f} ps (mid-relaxation)",
        f"t={frame_indices[3]*100*DT:.3f} ps (final, switched state)",
    ]

    panel_paths = []
    for i, fidx in enumerate(frame_indices):
        out_path = OUT_DIR / f"panel_{i}.png"
        render_frame(pipeline, fidx, out_path)
        panel_paths.append(out_path)
        print(f"Rendered frame {fidx} -> {out_path}")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.image as mpimg
    from matplotlib.lines import Line2D

    fig, axes = plt.subplots(1, 4, figsize=(20, 5.8))
    for ax, path, label in zip(axes, panel_paths, labels):
        img = mpimg.imread(path)
        ax.imshow(img)
        ax.set_title(label, fontsize=10)
        ax.axis("off")

    legend_elems = [
        Line2D([0], [0], color=FE_COLOR, lw=3, label="Fe"),
        Line2D([0], [0], color=GD_COLOR, lw=3, label="Gd"),
    ]
    axes[0].legend(handles=legend_elems, loc="upper left", fontsize=9, framealpha=0.9)

    fig.suptitle(
        "GdFeCo heat-induced magnetization switching: representative spin evolution "
        "(OVITO render, central-region crop)\n"
        f"(N=8788 atoms overall; central ~1/5-area region shown, thin z-slab; "
        f"$J_{{Fe-Gd}}$={J1_FEGD} eV, peak $T_e$={PEAK_TE:.0f} K, "
        f"cooling duration $\\times${DURATION_MULT} -- STRATEGY.md 9.59)\n"
        "Arrows = spin orientation (OVITO VectorVis), orange=Fe, purple=Gd. "
        "Atom positions are static (lattice frozen, spin-only dynamics).",
        fontsize=11)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.80, bottom=0.02, wspace=0.03)
    png_path = HERE / "gdfeco_representative_spin_figure_ovito_crop.png"
    fig.savefig(png_path, dpi=200)
    print(f"Saved {png_path}")


if __name__ == "__main__":
    main()
