"""Attempt to recover the cell of the manuscript's seed-14154651 run: write inputs for
every phase-2 'quick' cell (2 sets x 4 Te x 4 d, alpha=0.05, N_side=13) with seed_base
14154651 and alloy seed 14154651+7 (phase2_campaign.one_run convention)."""
import os, sys
from pathlib import Path
H = Path(__file__).resolve().parent; P = H.parents[2]
sys.path.insert(0, str(P)); os.environ.setdefault("LMP_EXE", sys.executable)
import gdfeco_switching as gfc, phase2_campaign as pc
SEED = 14154651
out = H / "scan_inputs"; out.mkdir(exist_ok=True)
for sname in ("O", "R"):
    pc.apply_set(sname); gfc.ALPHA_FE = gfc.ALPHA_GD = 0.05; gfc.N_SIDE = 13
    data = f"alloy_{sname}.data"
    gfc.build_data_file(out / data, seed=SEED + 7)
    for te in (1100.0, 1400.0, 2000.0, 2600.0):
        for d in (0.75, 1.25, 1.75, 2.25):
            lab = f"{sname}_T{te:g}_d{d:g}"
            (out / f"{lab}.in").write_text(gfc.make_input(data, pc.make_schedule(te, d), lab, seed_base=SEED))
print(len(list(out.glob("*.in"))), "inputs")
