"""E1 v2 decision helper (criterion fixed 2026-12-08, BEFORE the v2 result).

Question: at the v2 fluence, does the live lattice with a distance-dependent
exchange J(r) ("slope") change the spin response measurably relative to the
live lattice with flat J ("flat"), given one seed per arm?

Noise scale sigma: from the no-laser arm ("nolaser"), the standard deviation
of the slab-averaged |m| and of the front-region |m| over the run (after
subtracting a linear trend). This is the single-seed fluctuation level.

Signal: Delta(t) = <|m|>_slope - <|m|>_flat, for the slab average and for the
front region (first FRONT coarse bins = heated side).

Verdict (pre-registered):
  DETECTED   : max_t |Delta| over a 0.5 ps running mean > 3 sigma_smoothed
               in either the slab average or the front region.
  NOT DETECTED otherwise -> one seed cannot resolve the effect; options:
     A) ensemble (>= 8 seeds/arm) and/or higher fluence, on iREMB workq;
     B) reduce E1 to a qualitative strain-pulse/echo demonstration
        (replaces Supplementary S8) and carry the reviewer point with E2;
     C) drop E1.
Usage: python e1_v2_decide.py <v2_dir>   (expects nolaser_s1, slope_s1, flat_s1)

Amendment (2026-12-08 14:20, before flat_s2 finished; the sigma above is an
equilibrium fluctuation and may underestimate trajectory divergence during
the laser transient):
  If flat_s2 exists, the seed-to-seed null difference is
  D_seed(t) = <|m|>_flat_s1 - <|m|>_flat_s2 (0.5 ps running mean), which has
  the same variance as Delta under "no effect". Over the transient window
  0-5 ps:
  SEED-DETECTED : max|Delta| > 3 * rms(D_seed)  AND  max|Delta| > max|D_seed|
  otherwise SEED-NOT DETECTED. The SEED verdict supersedes the sigma one.
"""
import sys
from pathlib import Path

import numpy as np

from e1_analyze import load

DT = 1e-4          # ps per step
FRONT = 5          # coarse bins (~5.7 nm) on the heated side
WIN_PS = 0.5       # running-mean window


def series(d):
    t = d["t"] * DT
    return t, d["m"].mean(1), d["m"][:, :FRONT].mean(1)


def run_mean(y, t, win):
    n = max(1, int(round(win / np.median(np.diff(t)))))
    k = np.ones(n) / n
    return np.convolve(y, k, mode="same"), n


def detrended_std(t, y):
    p = np.polyfit(t, y, 1)
    return np.std(y - np.polyval(p, t))


def main(v2):
    v2 = Path(v2)
    D = {a: load(v2 / f"{a}_s1" / "prof.txt") for a in ("nolaser", "slope", "flat")}
    S = {a: series(d) for a, d in D.items()}
    t0, slab0, front0 = S["nolaser"]
    nt = min(len(S[a][0]) for a in S)
    t = S["slope"][0][:nt]
    out = []
    for name, idx, base in (("slab", 1, slab0), ("front", 2, front0)):
        sig_raw = detrended_std(t0, base)
        base_s, n = run_mean(base, t0, WIN_PS)
        sl = slice(n, len(base_s) - n)
        sig_s = detrended_std(t0[sl], base_s[sl])
        delta = S["slope"][idx][:nt] - S["flat"][idx][:nt]
        delta_s, _ = run_mean(delta, t, WIN_PS)
        ds = np.abs(delta_s[n:nt - n])
        k = int(np.argmax(ds))
        verdict = "DETECTED" if ds[k] > 3 * sig_s else "NOT DETECTED"
        out.append(f"{name:5s}: sigma_raw={sig_raw:.4f} sigma_{WIN_PS}ps={sig_s:.4f} "
                   f"max|Delta|_{WIN_PS}ps={ds[k]:.4f} at t={t[n + k]:.2f} ps "
                   f"-> ratio {ds[k] / sig_s:.1f} sigma: {verdict}")
        for a in ("slope", "flat", "nolaser"):
            y = S[a][idx]
            out.append(f"       {a:7s} min <|m|>={y.min():.3f} at t={S[a][0][np.argmin(y)]:.2f} ps, "
                       f"final={y[-1]:.3f}")
        s2 = v2 / "flat_s2" / "prof.txt"
        try:
            t2, *f2 = series(load(s2)) if s2.exists() else (None,)
        except (ValueError, IndexError):
            t2 = None
        if t2 is not None and len(t2) > 3 * n:
            m = min(nt, len(t2))
            w = (t[:m] <= 5.0)
            w[:n] = False
            w[m - n:] = False
            dseed, _ = run_mean(S["flat"][idx][:m] - f2[idx - 1][:m], t[:m], WIN_PS)
            dl, _ = run_mean(delta[:m], t[:m], WIN_PS)
            rms_s, max_s, max_d = (np.sqrt(np.mean(dseed[w] ** 2)),
                                   np.abs(dseed[w]).max(), np.abs(dl[w]).max())
            ok = max_d > 3 * rms_s and max_d > max_s
            out.append(f"       SEED test 0-5 ps (flat_s2 to t={t2[m - 1]:.2f} ps): "
                       f"max|Delta|={max_d:.4f}, rms(D_seed)={rms_s:.4f}, max|D_seed|={max_s:.4f} "
                       f"-> {'SEED-DETECTED' if ok else 'SEED-NOT DETECTED'}")
    txt = "\n".join(out)
    print(txt)
    (v2 / "e1_v2_decision.txt").write_text(txt + "\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
