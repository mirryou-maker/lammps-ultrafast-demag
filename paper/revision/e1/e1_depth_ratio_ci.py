"""POST HOC (written 2026-12-23; not pre-registered).

Confidence interval for the ratio of the slab-averaged demagnetization depth,
local (frozen) / depth-averaged (uniform) T_e, quoted as "10% larger" in the
manuscript (Sec. 3.1, Supplementary S10, response to reviewers).

The depth A_i is computed exactly as the SECONDARY read-out of e1_ens_decide.py
(A_i = raw first frame - min of the 0.5-ps smoothed <|m|>, smoothing edges
excluded), slab = all bins, seeds 21-28 per arm.

Intervals:
  (1) Fieller interval for mean(frozen)/mean(uniform), independent arms, t with
      Welch-Satterthwaite degrees of freedom.
  (2) Percentile bootstrap, seeds resampled independently within each arm.
  (3) Paired percentile bootstrap over matched seeds (frozen_sNN and
      uniform_sNN both replay T_e(x,t) of slope_sNN), as in e1_paired_posthoc.py.
Usage: python e1_depth_ratio_ci.py [ens_dir]   -> ens_dir/e1_depth_ratio_ci.txt
"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats

from e1_analyze import load
from e1_ens_decide import DT, SEEDS, smooth

NBOOT = 200_000


def main(ens):
    ens = Path(ens)
    runs = {arm: [load(ens / f"{arm}_s{s}" / "prof.txt") for s in SEEDS] for arm in ("frozen", "uniform")}
    nt = min(len(d["t"]) for r in runs.values() for d in r)
    t = runs["frozen"][0]["t"][:nt] * DT
    A = {}
    for arm, rr in runs.items():
        a = []
        for d in rr:
            raw = d["m"][:nt, :].mean(1)
            y, n = smooth(raw, t)
            a.append(raw[0] - y[n:nt - n].min())
        A[arm] = np.array(a)
    f, u = A["frozen"], A["uniform"]
    R = f.mean() / u.mean()
    out = [__doc__.strip().splitlines()[0],
           f"seeds {list(SEEDS)}; t_end {t[-1]:.2f} ps",
           "frozen depth per seed:  " + " ".join(f"{x:.4f}" for x in f),
           "uniform depth per seed: " + " ".join(f"{x:.4f}" for x in u),
           f"mean frozen {f.mean():.4f} (sd {f.std(ddof=1):.4f}), uniform {u.mean():.4f} (sd {u.std(ddof=1):.4f})",
           f"ratio frozen/uniform = {R:.4f}  (excess {100 * (R - 1):.1f}%)"]

    # (1) Fieller, independent arms
    m1, m2 = f.mean(), u.mean()
    v1, v2 = f.var(ddof=1) / len(f), u.var(ddof=1) / len(u)
    df = (v1 + v2 * R**2) ** 2 / ((v1**2) / (len(f) - 1) + (v2 * R**2) ** 2 / (len(u) - 1))
    tq = stats.t.ppf(0.975, df)
    g = tq**2 * v2 / m2**2
    half = tq / m2 * np.sqrt(v1 * (1 - g) + R**2 * v2)
    lo, hi = (R - half) / (1 - g), (R + half) / (1 - g)
    out.append(f"(1) Fieller 95% (independent arms, df {df:.1f}): [{lo:.4f}, {hi:.4f}]")

    rng = np.random.default_rng(20261223)
    i1 = rng.integers(0, len(f), (NBOOT, len(f)))
    i2 = rng.integers(0, len(u), (NBOOT, len(u)))
    rb = f[i1].mean(1) / u[i2].mean(1)
    out.append(f"(2) bootstrap 95% (independent arms, {NBOOT} resamples): "
               f"[{np.quantile(rb, 0.025):.4f}, {np.quantile(rb, 0.975):.4f}]")
    ip = rng.integers(0, len(f), (NBOOT, len(f)))
    rp = f[ip].mean(1) / u[ip].mean(1)
    out.append(f"(3) paired bootstrap 95% (matched seeds, {NBOOT} resamples): "
               f"[{np.quantile(rp, 0.025):.4f}, {np.quantile(rp, 0.975):.4f}]")
    out.append(f"matched-seed correlation of depths: r = {np.corrcoef(f, u)[0, 1]:+.3f}")
    txt = "\n".join(out)
    print(txt)
    (ens / "e1_depth_ratio_ci.txt").write_text(txt + "\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
