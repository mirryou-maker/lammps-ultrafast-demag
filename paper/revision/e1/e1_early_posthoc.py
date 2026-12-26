"""POST HOC, descriptive (not pre-registered; written 2026-12-09 after all
verdicts): the pre-registered statistic (e1_ens_decide.py) drops the first
0.5 ps (running-mean edge), so it is blind to 0 <= t < 0.5 ps. Here: raw
(unsmoothed) per-frame <|m|>, frames 0-0.5 ps, same regions and same exact
permutation over C(16,8) of S = max_t |Dbar|. Also the raw-frame minimum
<|m|> (any t) per arm."""
import itertools, sys
from pathlib import Path
import numpy as np
from e1_analyze import load
DT, FRONT, SEEDS = 1e-4, 5, range(21, 29)
ens = Path(sys.argv[1])
out = []
for a_, b_ in (("slope", "flat"), ("slope", "frozen"), ("frozen", "uniform")):
    R = {a: [load(ens / f"{a}_s{s}" / "prof.txt") for s in SEEDS] for a in (a_, b_)}
    nt = min(len(d["t"]) for v in R.values() for d in v)
    t = R[a_][0]["t"][:nt] * DT
    w = t <= 0.5 + 1e-9
    for name, sl in (("slab", slice(None)), ("front", slice(0, FRONT))):
        Y = np.array([d["m"][:nt, sl].mean(1) for a in (a_, b_) for d in R[a]])
        lab = np.array([a_] * 8 + [b_] * 8)
        db = Y[:8].mean(0) - Y[8:].mean(0)
        k = np.argmax(np.abs(db) * w); s_obs = np.abs(db[w]).max()
        sp = []
        for g in itertools.combinations(range(16), 8):
            m = np.zeros(16, bool); m[list(g)] = True
            sp.append(np.abs(Y[m].mean(0)[w] - Y[~m].mean(0)[w]).max())
        sp = np.array(sp); p = np.mean(sp >= s_obs - 1e-15)
        mins = Y.min(1); tmin = t[Y.argmin(1)]
        out.append(f"{a_}-{b_} {name:5s} 0-0.5ps raw: max|Dbar|={s_obs:.4f} at t={t[k]:.2f} "
                   f"(Dbar={db[k]:+.4f}) p={p:.4f} q95={np.quantile(sp, .95):.4f} | raw min "
                   f"{a_} {mins[:8].mean():.3f}@{tmin[:8].mean():.2f}ps {b_} {mins[8:].mean():.3f}@{tmin[8:].mean():.2f}ps")
txt = "\n".join(out); print(txt)
(ens / "e1_early_posthoc.txt").write_text(txt + "\n")

# raw (unsmoothed) 8-seed ensemble means of every arm, for Fig. S9 (b,c)
cols, keys = {}, []
for a in ("slope", "flat", "frozen", "uniform"):
    D = [load(ens / f"{a}_s{s}" / "prof.txt") for s in SEEDS]
    nt = min(len(d["t"]) for d in D)
    cols.setdefault("t_ps", D[0]["t"][:nt] * DT)
    for name, sl in (("slab", slice(None)), ("front", slice(0, FRONT))):
        cols[f"{name}_{a}_raw"] = np.mean([d["m"][:nt, sl].mean(1) for d in D], 0)
n = min(len(v) for v in cols.values())
np.savetxt(ens / "e1_raw_means.csv", np.column_stack([v[:n] for v in cols.values()]),
           delimiter=",", header=",".join(cols), comments="", fmt="%.6g")
