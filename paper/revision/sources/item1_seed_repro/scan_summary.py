"""Final sublattice m_z of the 32 scan runs; flags any match to the manuscript values
(-0.4427, 0.1932)."""
import re
from pathlib import Path
H = Path(__file__).resolve().parent
for f in sorted((H / "scan_out").glob("*.log")):
    rows, on = [], False
    for l in f.read_text().splitlines():
        if re.match(r"\s*Step\s+v_magz_fe", l): on = True; continue
        if on:
            p = l.split()
            if len(p) == 3 and re.match(r"^-?\d+$", p[0]): rows.append(tuple(map(float, p)))
            elif p and p[0] == "Loop": on = False
    s, fe, gd = rows[-1]
    hit = "  <-- MATCH" if (f"{fe:.4f}", f"{gd:.4f}") == ("-0.4427", "0.1932") else ""
    print(f"{f.name[:-7]:18s} step {int(s):6d}  m_z,Fe {fe:+.4f}  m_z,Gd {gd:+.4f}{hit}")
