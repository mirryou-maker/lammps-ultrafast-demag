"""Front speed of the LA strain pulse (SI S8 / Fig. S7) from the stored ubuntu94
profile ubuntu94_phase1_runs/phonon.profile (run 2026-07-27 by paper/phase1_phonon.py),
using exactly the detector and fit of phase1_phonon.py, plus a fit-window check."""
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent
frames, times, cur = [], [], None
for line in (H / "ubuntu94_phase1_runs" / "phonon.profile").read_text().splitlines():
    if line.startswith("#"): continue
    p = line.split()
    if len(p) == 3:
        if cur is not None: frames.append(cur)
        times.append(int(p[0]) * 0.001); cur = []
    elif len(p) == 4 and cur is not None: cur.append((float(p[1]), float(p[3])))
if cur: frames.append(cur)
zs = np.array([c[0] for c in frames[0]]); V = np.array([[c[1] for c in fr] for fr in frames]); times = np.array(times[:len(V)])
zmin = 40.0; mask = zs >= zmin
front = np.array([zs[mask][np.argmax(np.abs(row[mask]))] for row in V])
sel = (times > 0.4) & (front > zmin + 5) & (front < zs.max() - 20)
c, cov = np.polyfit(times[sel], front[sel], 1, cov=True)
print(f"frames {len(V)}, fit points {sel.sum()}, t {times[sel].min():.2f}-{times[sel].max():.2f} ps")
print(f"front speed (phase1_phonon.py rule) = {c[0]:.2f} A/ps (+- {np.sqrt(cov[0,0]):.2f} 1-sigma fit), {c[0]/59-1:+.1%} vs 59 A/ps")
for lo in (0.3, 0.6, 1.0):
    s2 = (times > lo) & (front > zmin + 5) & (front < zs.max() - 20)
    print(f"  window t>{lo}: {np.polyfit(times[s2], front[s2], 1)[0]:.2f} A/ps ({s2.sum()} pts)")
