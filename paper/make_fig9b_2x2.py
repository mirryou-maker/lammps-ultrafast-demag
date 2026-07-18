"""Fig. 9(b) rebuilt as a 2x2 grid with ~2x larger fonts, composed from the
existing per-frame OVITO renders (analysis/ovito_frames_quiver_crop_corrected/
panel_0..3.png) -- no OVITO rerun needed. Same four snapshots as Fig. 9(a):
t = 0 / 0.40 / 0.60 / 1.60 ps (peak T_e = 1400 K, d = 2.0, corrected run).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
FRAMES = HERE.parent / "analysis" / "ovito_frames_quiver_crop_corrected"

FE_COLOR = (0.90, 0.45, 0.0)
GD_COLOR = (0.45, 0.0, 0.55)

LABELS = [
    "t = 0 (initial antiparallel order)",
    "t = 0.40 ps (end of peak pulse)",
    "t = 0.60 ps (mid-relaxation)",
    "t = 1.60 ps (final, switched)",
]

fig, axes = plt.subplots(2, 2, figsize=(15, 15))
for i, (ax, label) in enumerate(zip(axes.flat, LABELS)):
    img = mpimg.imread(FRAMES / f"panel_{i}.png")
    ax.imshow(img)
    ax.set_title(label, fontsize=20, pad=10)
    ax.axis("off")

legend_elems = [
    Line2D([0], [0], color=FE_COLOR, lw=6, label="Fe"),
    Line2D([0], [0], color=GD_COLOR, lw=6, label="Gd"),
]
axes[0, 0].legend(handles=legend_elems, loc="upper left", fontsize=18,
                  framealpha=0.9)

fig.subplots_adjust(left=0.01, right=0.99, top=0.96, bottom=0.01,
                    wspace=0.03, hspace=0.10)
fig.savefig(HERE / "fig9b_ovito_render.png", dpi=200)
print("saved fig9b 2x2")
