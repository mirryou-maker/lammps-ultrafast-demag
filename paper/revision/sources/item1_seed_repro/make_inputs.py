"""Write ONE GdFeCo input (+ data file) with explicit seed 14154651, built by the
production code path of paper/phase2_campaign.py (one_run) but with the seed fixed
instead of derived from hash(). The same two files are then run unchanged on
ubuntu94 and ubuntu98 (run_on_hosts.sh), so the comparison tests only the LAMMPS
build/machine. Cell: phase-2 'quick' cell, set R, alpha=0.05, Te0=2600 K, d=1.25,
N_side=13 (8788 atoms), T=0 start (the phase-2 protocol of Aug 2026)."""
import os, sys
from pathlib import Path
H = Path(__file__).resolve().parent
P = H.parents[2]
sys.path.insert(0, str(P))
os.environ.setdefault("LMP_EXE", sys.executable)
import gdfeco_switching as gfc
import phase2_campaign as pc
SEED = 14154651
sname, alpha, te, d, nside = "R", 0.05, 2600.0, 1.25, 13
pc.apply_set(sname)
gfc.ALPHA_FE = gfc.ALPHA_GD = alpha
gfc.N_SIDE = nside
out = H / "inputs"; out.mkdir(exist_ok=True)
data = out / "repro.data"
n, ngd = gfc.build_data_file(data, seed=SEED + 7)
txt = gfc.make_input("repro.data", pc.make_schedule(te, d), "repro", seed_base=SEED)
(out / "repro.in").write_text(txt)
print(f"atoms {n} (Gd {ngd}); schedule {pc.make_schedule(te, d)}")
