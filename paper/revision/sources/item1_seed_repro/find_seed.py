"""Search which campaign job key produces seed 14154651 under PYTHONHASHSEED=0,
by enumerating the job generators of the campaign drivers that use
seed = abs(hash(key)) % 10_000_000 + 10_000_000. Run: PYTHONHASHSEED=0 python find_seed.py"""
import os, sys
from pathlib import Path
assert os.environ.get("PYTHONHASHSEED") == "0"
P = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(P))
os.environ.setdefault("LMP_EXE", sys.executable)  # only so the import does not fail
import phase2_campaign as pc
TARGET = 14154651
stages = ["quick", "tau", "full", "attrib_v1", "extd", "extd_a05", "extd_fine", "full_a001", "conv"]
n = 0
for st in stages:
    for (stage, sname, alpha, te, d, nside, rep) in pc.jobs_for(st):
        n += 1
        s = (abs(hash((stage, sname, round(alpha, 3), te, d, nside, rep))) % 10_000_000) + 10_000_000
        if s == TARGET: print("MATCH phase2", stage, sname, alpha, te, d, nside, rep)
print("phase2 keys checked:", n)
