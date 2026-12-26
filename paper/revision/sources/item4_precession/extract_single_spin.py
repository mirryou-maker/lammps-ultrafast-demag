"""Single-spin precession test (Zeeman B=10 T, mu=2.2, LAMMPS convention omega=gyro*mu*B)
from the stored ubuntu94 logs ubuntu94_phase1_runs/prec_{free,damp}.log (paper/phase1_validation.py
test_precession, run 2026-07-27), same analysis as that function."""
import math, re
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent / "ubuntu94_phase1_runs"
GYRO, B, MU, A = 0.17608597, 10.0, 2.2, 0.1
def th(f):
    rows, on = [], False
    for l in (H / f).read_text().splitlines():
        if re.match(r"\s*Step\s", l): on = True; continue
        if on:
            p = l.split()
            if len(p) == 4 and re.match(r"^-?\d+$", p[0]): rows.append([float(v) for v in p])
            elif p and p[0] == "Loop": on = False
    return np.array(rows)
d = th("prec_free.log"); t = d[:, 0] * 0.0002; mx = d[:, 1]
zc = np.where(np.diff(np.sign(mx)))[0]
w = math.pi * (len(zc) - 1) / (t[zc[-1]] - t[zc[0]]); wr = GYRO * MU * B
print(f"undamped: omega {w:.6f}, analytic {wr:.6f}, rel err {abs(w-wr)/wr:.2e}; duration {t[-1]:.1f} ps = {w*t[-1]/2/math.pi:.1f} periods")
d2 = th("prec_damp.log"); t2 = d2[:, 0] * 0.0002; mp = np.hypot(d2[:, 1], d2[:, 2])
sel = (mp > 0.02) & (mp < 0.3)
r = -np.polyfit(t2[sel], np.log(mp[sel]), 1)[0]; rr = GYRO * MU * B * A / (1 + A * A)
print(f"damped (alpha=0.1): tail rate {r:.4f}, analytic {rr:.4f}, rel err {abs(r-rr)/rr:.2e}")
