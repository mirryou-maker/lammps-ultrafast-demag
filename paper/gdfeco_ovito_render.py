"""OVITO-based rendering of the representative GdFeCo switching figure
(replaces the matplotlib version, per user request -- the matplotlib
originals are preserved in analysis/archive_matplotlib_figures/).

Uses the same dump trajectory as gdfeco_representative_replot.py
(gdfeco_repfig_seed5.dump: STRATEGY.md 9.54/9.55 final condition,
T_e=1400K, duration_mult=2.0, literal literature J1_FeGd, re-derived
radial exchange shape). Renders 4 snapshots (t=0, end of pulse,
mid-relaxation, final switched state) as true OVITO scene renders (sphere
glyphs, OVITO's own color-coding/lighting) instead of matplotlib scatter
markers, then composites them into one figure with PIL/matplotlib text
overlay for labels.

Must run under the project's isolated OVITO venv
(D:\\Claude-Code-R\\LAMMPS-Ultfafast-Demag\\.ovito_venv) -- the system/anaconda
Python's PySide6 install fails to load Qt6Core.dll on this machine
(ICU export mismatch between the wheel's bundled Qt and the OS's built-in
icuuc.dll); the venv pins PySide6-Essentials==6.8.0.2 instead of ovito's
default (6.11.1), which does not hit this problem.
"""

import numpy as np
from pathlib import Path

from ovito.io import import_file
from ovito.vis import Viewport, OpenGLRenderer, ParticlesVis, ColorLegendOverlay
from ovito.modifiers import ColorCodingModifier, SliceModifier, SelectTypeModifier

HERE = Path(__file__).resolve().parent
DUMP_PATH = HERE / "gdfeco" / "gdfeco_repfig_seed5.dump"
OUT_DIR = HERE / "ovito_frames"
OUT_DIR.mkdir(exist_ok=True)

DT = 0.0002
PEAK_TE = 1400.0
DURATION_MULT = 2.0
J1_FEGD = -0.006803

LATTICE_A = 3.6
Z_SLAB = 1.0 * LATTICE_A   # single atomic layer, matches the matplotlib version


def add_spinz(frame, data):
    sp = np.array(data.particles["c_outsp[3]"])
    data.particles_.create_property("SpinZ", data=sp)


def build_pipeline():
    pipeline = import_file(str(DUMP_PATH))
    pipeline.add_to_scene()

    pipeline.modifiers.append(add_spinz)

    # thin single-layer slab (z < Z_SLAB), same crop as the matplotlib version
    pipeline.modifiers.append(SliceModifier(
        normal=(0, 0, 1), distance=Z_SLAB, slab_width=2 * Z_SLAB, inverse=False))

    # distinguish species by glyph shape: Fe=sphere, Gd=cube
    def set_shapes(frame, data):
        ptypes = data.particles_.particle_types_
        type_fe = ptypes.type_by_id_(1)
        type_gd = ptypes.type_by_id_(2)
        type_fe.shape = ParticlesVis.Shape.Sphere
        type_gd.shape = ParticlesVis.Shape.Box
        type_fe.radius = 0.85
        type_gd.radius = 1.05

    pipeline.modifiers.append(set_shapes)

    # color by spin z-projection (red=+z/Fe initial dir, blue=-z/Gd initial dir)
    cc = ColorCodingModifier(property="SpinZ", start_value=-1.0, end_value=1.0,
                              gradient=ColorCodingModifier.BlueWhiteRed())
    pipeline.modifiers.append(cc)

    return pipeline


def render_frame(pipeline, frame_index, out_path):
    pipeline.compute(frame_index)
    vp = Viewport(type=Viewport.Type.Ortho, camera_dir=(0, 0, -1))
    vp.zoom_all()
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

    # composite the 4 rendered panels into one figure with matplotlib
    # (only for layout/labels/colorbar -- the particle imagery itself is
    # 100% OVITO-rendered, not matplotlib-drawn)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.image as mpimg
    import matplotlib.cm as cm
    import matplotlib.colors as mcolors

    fig, axes = plt.subplots(1, 4, figsize=(21, 5.6))
    for ax, path, label in zip(axes, panel_paths, labels):
        img = mpimg.imread(path)
        ax.imshow(img)
        ax.set_title(label, fontsize=10)
        ax.axis("off")

    fig.subplots_adjust(left=0.01, right=0.90, top=0.78, bottom=0.02, wspace=0.03)

    norm = mcolors.Normalize(vmin=-1, vmax=1)
    # matches ColorCodingModifier.BlueWhiteRed(): blue=-1 (Gd initial dir), red=+1 (Fe initial dir)
    bwr_cmap = mcolors.LinearSegmentedColormap.from_list(
        "ovito_bwr", ["blue", "white", "red"])
    sm = cm.ScalarMappable(norm=norm, cmap=bwr_cmap)
    sm.set_array([])
    cax = fig.add_axes([0.915, 0.08, 0.015, 0.68])
    cbar = fig.colorbar(sm, cax=cax)
    cbar.set_label(r"$s_z$ (spin z-projection)")

    fig.suptitle(
        "GdFeCo heat-induced magnetization switching: representative spin map (OVITO render)\n"
        f"(N=8788 atoms, single atomic layer shown; $J_{{Fe-Gd}}$={J1_FEGD} eV, "
        f"peak $T_e$={PEAK_TE:.0f} K, cooling duration $\\times${DURATION_MULT} "
        "-- STRATEGY.md 9.57)\nGlyph shape = species (Fe sphere / Gd cube), "
        "color = $s_z$ (blue-white-red, red = +z / Fe initial, blue = -z / Gd initial)",
        fontsize=11)
    png_path = HERE / "gdfeco_representative_spin_map_ovito.png"
    fig.savefig(png_path, dpi=200)
    print(f"Saved {png_path}")


if __name__ == "__main__":
    main()
