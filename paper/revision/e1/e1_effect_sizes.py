"""POST HOC (written 2026-12-23; the numbers were first computed by hand on 2026-12-09).

Welch 95% intervals for the difference of the arm-mean minima of the regional
<|m|> (slope - flat: strain modulation of J; slope - frozen: lattice motion),
and the largest interval end relative to the demagnetization depth.
Quoted in the abstract, Sec. 3.1, Supplementary S10 and highlights
("at most ~5% (slab) and ~9% (front) of the depth").

Minima and depths are computed exactly as in e1_ens_decide.py (0.5-ps running
mean, smoothing edges excluded; depth = raw first frame - smoothed minimum).
Usage: python e1_effect_sizes.py [ens_dir]   -> ens_dir/e1_effect_sizes.txt
"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats

from e1_analyze import load
from e1_ens_decide import DT, FRONT, SEEDS, smooth

REGIONS = (("slab", slice(None)), ("front", slice(0, FRONT)))


def per_run(ens, arm, sl):
    mins, depth = [], []
    for s in SEEDS:
        d = load(Path(ens) / f"{arm}_s{s}" / "prof.txt")
        t = d["t"] * DT
        raw = d["m"][:, sl].mean(1)
        y, n = smooth(raw, t)
        m = y[n:len(y) - n].min()
        mins.append(m)
        depth.append(raw[0] - m)
    return np.array(mins), np.array(depth)


def welch(a, b):
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    df = (va + vb) ** 2 / (va**2 / (len(a) - 1) + vb**2 / (len(b) - 1))
    h = stats.t.ppf(0.975, df) * np.sqrt(va + vb)
    d = a.mean() - b.mean()
    return d, d - h, d + h, df


def main(ens):
    ens = Path(ens)
    out = [__doc__.strip().splitlines()[0], f"seeds {list(SEEDS)}"]
    for name, sl in REGIONS:
        data = {arm: per_run(ens, arm, sl) for arm in ("slope", "flat", "frozen")}
        depth = data["slope"][1].mean()
        out.append(f"{name}: depth (slope arm mean) = {depth:.3f}")
        worst = 0.0
        for a, b in (("slope", "flat"), ("slope", "frozen")):
            d, lo, hi, df = welch(data[a][0], data[b][0])
            rel = max(abs(lo), abs(hi)) / depth
            worst = max(worst, rel)
            out.append(f"  {a} - {b}: min<|m|> diff {d:+.4f} [{lo:+.4f}, {hi:+.4f}] (Welch df {df:.1f}); "
                       f"largest |end| / depth = {100 * rel:.1f}%")
        out.append(f"  largest over both comparisons: {100 * worst:.1f}% of the depth")
    txt = "\n".join(out)
    print(txt)
    (ens / "e1_effect_sizes.txt").write_text(txt + "\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
