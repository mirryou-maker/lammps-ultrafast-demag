"""POST HOC (written 2026-12-09 after all verdicts; not pre-registered).
Matched seeds share inputs: frozen_sNN and uniform_sNN replay T_e from
slope_sNN, and slope_sNN/flat_sNN share all LAMMPS seeds. Residual <|m|>
correlation of matched pairs is up to ~0.4 (slab), so the pre-registered
unpaired permutation (e1_ens_decide.py) is conservative. Paired version:
same statistic (0.5 ps running mean, same windows as pre-registered,
S = max_t |mean_pairs (y_a - y_b)|), exact sign-flip null over 2^8 = 256.
Smallest attainable p = 2/256 = 0.0078."""
import itertools, sys
from pathlib import Path
import numpy as np
from e1_analyze import load
from e1_ens_decide import smooth, DT, FRONT, SEEDS
ens = Path(sys.argv[1]); out = []
for a_, b_, tmax in (("slope", "flat", 5.0), ("slope", "frozen", 15.0), ("frozen", "uniform", 15.0)):
    R = {a: [load(ens / f"{a}_s{s}" / "prof.txt") for s in SEEDS] for a in (a_, b_)}
    nt = min(len(d["t"]) for v in R.values() for d in v)
    t = R[a_][0]["t"][:nt] * DT
    for name, sl in (("slab", slice(None)), ("front", slice(0, FRONT))):
        Y = {a: np.array([smooth(d["m"][:nt, sl].mean(1), t)[0] for d in R[a]]) for a in R}
        n = smooth(np.zeros(nt), t)[1]
        w = t <= tmax; w[:n] = False; w[nt - n:] = False
        D = Y[a_] - Y[b_]
        s_obs = np.abs(D.mean(0)[w]).max(); k = np.argmax(np.abs(D.mean(0)) * w)
        sp = np.array([np.abs((np.array(sg)[:, None] * D).mean(0)[w]).max()
                       for sg in itertools.product((1, -1), repeat=len(D))])
        p = np.mean(sp >= s_obs - 1e-15)
        out.append(f"{a_}-{b_} {name:5s} 0.5-{tmax:g} ps PAIRED: max|Dbar|={s_obs:.4f} at t={t[k]:.2f} "
                   f"(Dbar={D.mean(0)[k]:+.4f}) p={p:.4f} null q95={np.quantile(sp, .95):.4f}")
txt = "\n".join(out); print(txt)
(ens / "e1_paired_posthoc.txt").write_text(txt + "\n")
