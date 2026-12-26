"""POST HOC (2026-12-09, after all verdicts): residual <|m|> correlation of
matched-seed runs (same seed number) between arms, vs mismatched pairs.
Supports the "unpaired permutation is conservative" note in SI S10.
Usage: python e1_paircorr_posthoc.py <ens_dir> -> <ens_dir>/e1_paircorr_posthoc.txt
"""
import sys
from pathlib import Path

import numpy as np

from e1_analyze import load

ens = Path(sys.argv[1])
SEEDS = range(21, 29)
NT = 301                     # 0-15 ps at 0.05 ps
out = []
for a, b in (("slope", "flat"), ("slope", "frozen"), ("frozen", "uniform")):
    for name, sl in (("slab", slice(None)), ("front", slice(0, 5))):
        Y = {x: np.array([load(ens / f"{x}_s{s}" / "prof.txt")["m"][:NT, sl].mean(1) for s in SEEDS])
             for x in (a, b)}
        R = {x: Y[x] - Y[x].mean(0) for x in Y}
        out.append(f"{a}-{b} {name} t=0 residual corr (matched): "
                   f"{np.corrcoef(R[a][:, 0], R[b][:, 0])[0, 1]:.2f}")
        for hi, lab in ((11, "0-0.5ps"), (NT, "0-15ps")):
            c = np.array([[np.corrcoef(R[a][i, :hi], R[b][j, :hi])[0, 1] for j in range(8)]
                          for i in range(8)])
            out.append(f"{a}-{b} {name} {lab}: matched {np.diag(c).mean():.3f} "
                       f"mismatched {c[~np.eye(8, dtype=bool)].mean():.3f}")
txt = "\n".join(out)
print(txt)
(ens / "e1_paircorr_posthoc.txt").write_text(txt + "\n")
