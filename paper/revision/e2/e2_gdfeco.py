"""E2 (JMMM revision, 2026-12): GdFeCo all-optical switching with a FROZEN
vs a MOVING lattice, otherwise identical to the production model.

Arms (paired: every arm of a given rep uses the same alloy configuration and
the same RNG seeds, so arm differences are not alloy/seed noise):
  frozen      : production model unchanged (nve/spin lattice frozen)
  live_eta<e> : lattice moving; model Morse lattice (fit_morse.py) + real
                masses; exchange J(r) with logarithmic slope eta at r1
                (jshape.py; eta=0 is the production flat shape, J(r1) is the
                literature value in every arm); lattice heated by the same
                prescribed T_e(t) step profile through fix ttm's
                electron-phonon friction gamma_p.

The prescribed T_e(t) is unchanged: fix ttm's C_e*rho_e (3.5 eV/K/A^3 per the
production input) is so large that energy given to the lattice does not
lower T_e measurably (checked by the te-check output, see --te-check).

Usage:
  python e2_gdfeco.py one --arm live --eta 3 --te 1100 --d 6 --rep 0 [--gp 20]
  python e2_gdfeco.py one --arm frozen --te 1100 --d 6 --rep 0
Writes one CSV row to stdout-compatible ledger file given by --ledger.
"""
import argparse
import csv
import glob
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))      # paper/
import gdfeco_switching as gfc                 # noqa: E402
import phase2_campaign as p2                   # noqa: E402
from jshape import shape                       # noqa: E402

# Morse fit (fit_morse.py 4.2 100 6.0): fcc a0=3.6 A, Ec=4.2 eV/atom, B=100 GPa
MORSE = {100: (0.284367, 0.946432, 3.193000), 70: (0.206115, 0.699494, 3.561251),
         140: (0.369138, 1.204107, 2.935086)}
MORSE_RC = 6.0

COLS = ["arm", "eta", "bulk", "gp", "set", "alpha", "peak_Te", "dmult", "nside", "rep",
        "seed", "switched", "final_fe", "final_gd", "tl_final", "te_final", "wall_s"]


def build_input(base, arm, eta, bulk, gp, te_check, seed_v=4711):
    s = base
    if arm == "live":
        J3, fac = shape(eta)
        D, al, r0 = MORSE[bulk]
        old_ps = f"pair_style spin/exchange {gfc.CUTOFF}"
        assert old_ps in s
        s = s.replace(old_ps, f"pair_style hybrid/overlay morse {MORSE_RC} spin/exchange {gfc.CUTOFF}")
        for a, b, J1 in ((1, 1, gfc.J1_FEFE), (2, 2, gfc.J1_GDGD), (1, 2, gfc.J1_FEGD)):
            old = f"pair_coeff {a} {b} exchange {gfc.CUTOFF} {J1} {gfc.J2_COMMON} {gfc.J3_COMMON}"
            assert old in s, old
            s = s.replace(old, f"pair_coeff {a} {b} spin/exchange exchange {gfc.CUTOFF} "
                               f"{J1 * fac:.8g} {gfc.J2_COMMON} {J3:.6f}")
        s = s.replace("\ngroup fe type 1", f"\npair_coeff * * morse {D} {al} {r0}\n"
                      "neighbor 1.0 bin\nneigh_modify every 5 check yes delay 0\n\ngroup fe type 1", 1)
        assert "fix 2 all nve/spin lattice frozen" in s
        s = s.replace("fix 2 all nve/spin lattice frozen",
                      f"velocity all create 600.0 {seed_v} mom yes rot yes dist gaussian\n"
                      "fix 2 all nve/spin lattice moving")
        # lattice heated by fix ttm's electron-phonon friction gamma_p
        s = s.replace(" 3.5 1.0 1.0 1.0 0.0 100.0 ", f" 3.5 1.0 1.0 {gp} 0.0 100.0 ")
    s = s.replace("thermo 40\n", "thermo 40\nfix tl all ave/time 40 1 40 c_thermo_temp file tl.txt\n")
    if te_check:
        # dump the electron grid every 1000 steps of every stage (te.txt.<step>)
        s = re.sub(r"( set [0-9.]+)\n", r"\1 outfile 1000 te.txt\n", s)
    return s


def one(p):
    p2.apply_set(p.set)
    gfc.ALPHA_FE = gfc.ALPHA_GD = p.alpha
    gfc.N_SIDE = p.nside
    # same seed rule as phase2 (key excludes the arm -> paired across arms)
    seed = (abs(hash(("e2", p.set, round(p.alpha, 3), p.te, p.d, p.nside, p.rep)))
            % 10_000_000) + 10_000_000
    if os.environ.get("PYTHONHASHSEED") is None:
        raise SystemExit("set PYTHONHASHSEED=0 so seeds are reproducible and paired across arms")
    tag = f"{p.arm}" + (f"_eta{p.eta:g}_B{p.bulk}_gp{p.gp:g}" if p.arm == "live" else "")
    label = f"e2_{tag}_{p.set}_a{p.alpha:g}_T{p.te:g}_d{p.d:g}_ns{p.nside}_r{p.rep}"
    rdir = Path(p.rundir) / label
    rdir.mkdir(parents=True, exist_ok=True)
    data = rdir / "alloy.data"
    gfc.build_data_file(data, seed=seed + 7)
    base = gfc.make_input("alloy.data", p2.make_schedule(p.te, p.d), label, seed_base=seed)
    (rdir / "in.e2").write_text(build_input(base, p.arm, p.eta, p.bulk, p.gp, True, seed_v=seed + 9))
    t0 = time.time()
    r = subprocess.run([str(gfc.LMP_EXE), "-in", "in.e2", "-log", "log.lammps"], cwd=rdir,
                       capture_output=True, text=True)
    wall = time.time() - t0
    if r.returncode != 0:
        raise RuntimeError(f"LAMMPS failed in {rdir}:\n{r.stdout[-1500:]}")
    rows = gfc.parse_thermo(r.stdout)
    sw, mfe, mgd = gfc.classify_switching(rows)
    tl = [l.split() for l in (rdir / "tl.txt").read_text().splitlines() if l and l[0] != "#"]
    tef = sorted(glob.glob(str(rdir / "te.txt.*")), key=lambda f: int(f.rsplit(".", 1)[1]))
    te = [l.split() for l in Path(tef[-1]).read_text().splitlines()
          if l and l[0] != "#"] if tef else []
    row = dict(arm=p.arm, eta=f"{p.eta:g}" if p.arm == "live" else "", bulk=p.bulk if p.arm == "live" else "",
               gp=f"{p.gp:g}" if p.arm == "live" else "", set=p.set, alpha=f"{p.alpha:g}",
               peak_Te=f"{p.te:g}", dmult=f"{p.d:g}", nside=p.nside, rep=p.rep, seed=seed,
               switched=int(sw), final_fe=f"{mfe:.4f}", final_gd=f"{mgd:.4f}",
               tl_final=tl[-1][1] if tl else "", te_final=te[-1][3] if te else "",
               wall_s=f"{wall:.0f}")
    # keep the sublattice time series (small) for later analysis; drop bulky
    # regenerable files (alloy data is rebuilt from the seed; keep last T_e grid)
    (rdir / "magz.csv").write_text("step,mz_fe,mz_gd\n" + "".join(f"{a},{b},{c}\n" for a, b, c in rows))
    data.unlink(missing_ok=True)
    for f in tef[:-1]:
        os.remove(f)
    new = not Path(p.ledger).exists()
    with open(p.ledger, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        if new:
            w.writeheader()
        w.writerow(row)
    print(row)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("one")
    o.add_argument("--arm", choices=["frozen", "live"], required=True)
    o.add_argument("--eta", type=float, default=0.0)
    o.add_argument("--bulk", type=int, default=100, choices=sorted(MORSE))
    o.add_argument("--gp", type=float, default=20.0)
    o.add_argument("--set", default="R")
    o.add_argument("--alpha", type=float, default=0.01)
    o.add_argument("--te", type=float, default=1100.0)
    o.add_argument("--d", type=float, default=6.0)
    o.add_argument("--nside", type=int, default=13)
    o.add_argument("--rep", type=int, default=0)
    o.add_argument("--rundir", default="runs")
    o.add_argument("--ledger", default="e2_ledger.csv")
    one(ap.parse_args())
