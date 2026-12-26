"""Compare the thermo tables of out_ubuntu94/ and out_ubuntu98/ line by line
and apply classify_switching of gdfeco_switching.py to each."""
import re
from pathlib import Path
H = Path(__file__).resolve().parent
def thermo(f):
    rows, on = [], False
    for l in f.read_text().splitlines():
        if re.match(r"\s*Step\s+v_magz_fe\s+v_magz_gd", l): on = True; continue
        if on:
            p = l.split()
            if len(p) == 3 and re.match(r"^-?\d+$", p[0]): rows.append(l.strip())
            elif p and p[0] == "Loop": on = False
    return rows
a, b = thermo(H / "out_ubuntu94" / "log.lammps"), thermo(H / "out_ubuntu98" / "log.lammps")
diff = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
print(f"thermo lines: ubuntu94 {len(a)}, ubuntu98 {len(b)}; differing lines: {len(diff)}" + (f" (first at {a[diff[0]]} vs {b[diff[0]]})" if diff else ""))
for name, r in (("ubuntu94", a), ("ubuntu98", b)):
    s0, f0, g0 = r[0].split(); s, f, g = r[-1].split(); f, g, f0, g0 = map(float, (f, g, f0, g0))
    sw = (f * f0 < 0 and abs(f) > 0.2) and (g * g0 < 0 and abs(g) > 0.2)
    print(f"{name}: final step {s}  m_z,Fe = {f:.4f}  m_z,Gd = {g:.4f}  switched = {int(sw)}  (raw '{r[-1]}')")
