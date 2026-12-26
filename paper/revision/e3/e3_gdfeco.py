"""E3 (JMMM revision, 2026-12): GdFeCo switching driven by a self-consistent
two-temperature model (fix ttm/mod source term) instead of the prescribed
T_e step profile, with a moving lattice (the electron energy can only relax
into a lattice that can take it up).

2TM parameter sets (see twotm_params_sources.md; no set traces back to a
measurement, so two sets are run):
  JA22 : Jakobs & Atxitia arXiv:2206.13593 Sec. II.C
         gamma_e = 600 J m^-3 K^-2, G_ep = 7e17 W m^-3 K^-1, 55 fs pulse
  VAMP : VAMPIRE src/simulate/sim.cpp defaults (commit 525bc27)
         gamma_e = 222, G_ep = 6.6e17, 50 fs pulse
C_l is NOT a free parameter here: the classical MD lattice has the
Dulong-Petit heat capacity 3 n k_B = 3.55e6 J m^-3 K^-1 for fcc a=3.6 A
(JA22 quotes 3.8e6, VAMPIRE 2.3e6).

Mapping to fix ttm/mod (metal units), verified against fix_ttm_mod.cpp:
  C_e(vol) = rho_e * (a0 + a1*Te/1000) * exp(-(A*Te/1000)^2) + rho_e*C0
  -> A = 0, a0 = C0 = 0, a1 = 1000*gamma_e/rho_e (per electron)
  electron-phonon: Langevin friction gamma_p on each atom; mean power per atom
  = 3 k_B gamma_p / m (Te - Tl)  ->  G_ep = n * 3 k_B gamma_p <1/m>
  -> gamma_p = G_ep / (3 k_B n <1/m>)  (one gamma_p for both species)
  laser: rectangular pulse of width tau (ttm/mod has no Gaussian option),
  uniform heating (skin depth >> box), absorbed energy density E_abs:
  volumetric power = I0/(dx*skin) -> I0 = E_abs*dx*skin/tau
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
sys.path.insert(0, str(HERE.parents[1]))          # paper/
sys.path.insert(0, str(HERE.parent / "e2"))
import gdfeco_switching as gfc                     # noqa: E402
import phase2_campaign as p2                       # noqa: E402
import e2_gdfeco as e2                             # noqa: E402

EV = 1.602176634e-19
KB = 8.617333262e-5          # eV/K
A_LAT = 3.6
N_AT = 4 / A_LAT**3          # atoms / A^3
SETS = {"JA22": dict(gamma_e=600.0, G=7e17, tau=0.055),
        "VAMP": dict(gamma_e=222.0, G=6.6e17, tau=0.050)}
NGRID = 2
SKIN = 1000000               # grid units -> exp(-ix/skin) = 1 (uniform)


def si_to_metal_vol(x_si_per_m3):
    """J m^-3 (times anything) -> eV A^-3"""
    return x_si_per_m3 / EV / 1e30


def ttm_params(setname, e_abs, gd_frac, box_len):
    s = SETS[setname]
    rho_e = N_AT                                            # 1 'electron' per atom (bookkeeping)
    a1 = 1000.0 * si_to_metal_vol(s["gamma_e"]) / rho_e     # eV/K/electron
    g_atom = si_to_metal_vol(s["G"]) / 1e12 / N_AT          # eV/(ps K) per atom
    inv_m = (1 - gd_frac) / 55.845 + gd_frac / 157.25
    gamma_p = g_atom / (3 * KB * inv_m)                     # g/mol/ps (metal mass/time)
    dx = box_len / NGRID
    i0 = si_to_metal_vol(e_abs) * dx * SKIN / s["tau"]      # eV/(ps A^2)
    vals = [("a_0", 0.0), ("a_1", a1), ("a_2", 0.0), ("a_3", 0.0), ("a_4", 0.0), ("C_0", 0.0),
            ("A", 0.0), ("rho_e", rho_e), ("D_e", 1000.0), ("gamma_p", gamma_p), ("gamma_s", 0.0),
            ("v_0", 0.0), ("I_0", i0), ("lsurface", 0), ("rsurface", NGRID), ("l_skin", SKIN),
            ("tau", s["tau"]), ("B", 0.0), ("lambda", 0.0), ("n_ion", N_AT),
            ("surface_movement", 0), ("T_e_min", 0.0)]
    return "".join(f"{k}\n{v}\n" for k, v in vals), gamma_p


COLS = ["tset", "e_abs", "eta", "bulk", "rep", "seed", "switched", "final_fe", "final_gd",
        "te_peak", "tl_final", "te_final", "wall_s"]


def one(p):
    p2.apply_set("R")
    gfc.ALPHA_FE = gfc.ALPHA_GD = p.alpha_eq    # equilibration damping (header fixes)
    gfc.N_SIDE = p.nside
    gfc.CUTOFF = getattr(p, "cutoff", 3.4)    # 3.0 for the corrected re-run (lt_scans.py E3c)
    if os.environ.get("PYTHONHASHSEED") != "0":
        raise SystemExit("set PYTHONHASHSEED=0")
    seed = (abs(hash(("e3", p.tset, p.e_abs, p.rep))) % 10_000_000) + 10_000_000
    label = f"e3_{p.tset}_E{p.e_abs:g}_eta{p.eta:g}_B{p.bulk}_r{p.rep}"
    rdir = Path(p.rundir) / label
    rdir.mkdir(parents=True, exist_ok=True)
    gfc.build_data_file(rdir / "alloy.data", seed=seed + 7)
    box = gfc.N_SIDE * gfc.LATTICE_A
    neq0 = int(round(p.t_eq / gfc.DT))
    nset = int(round(p.t_settle / gfc.DT))
    neq = neq0 + nset                     # the pulse starts at this step
    nrun = int(round(p.t_run / gfc.DT))
    base = gfc.make_input("alloy.data", [(300.0, neq0)], label, seed_base=seed)
    txt, gamma_p = ttm_params(p.tset, p.e_abs, gfc.GD_FRACTION, box)
    s = e2.build_input(base, "live", p.eta, p.bulk, gamma_p, False, seed_v=seed + 9)
    (rdir / "gdfeco.ttm_mod").write_text(txt)
    (rdir / "te300.txt").write_text("".join(f"{i} {j} {k} 300.0\n" for i in range(1, NGRID + 1)
                                            for j in range(1, NGRID + 1) for k in range(1, NGRID + 1)))
    nout = 250
    # sublattice |m| (norm) alongside m_z: separates a collective tilt of the
    # order parameter (m_z changes, |m| constant) from true (de)magnetization
    s = s.replace("thermo 40\n", "thermo 40\nfix mnorm all ave/time 40 1 40 c_mag_fe[4] c_mag_gd[4] "
                                 "file mnorm.txt\n", 1)
    # equilibration used alpha_eq (fast thermalization of the slow Gd sublattice);
    # switch both baths to the production alpha and let the spins settle at 300 K.
    # moment/scale/spin must stay the LAST spin fix, so it is re-created after them.
    mu = gfc.MOMENT_CORRECTION_MU_REF
    s += (f"\n# ---- switch spin damping alpha_eq={p.alpha_eq} -> alpha={p.alpha} ----\n"
          f"unfix 5\nunfix 4a\nunfix 4b\n"
          f"fix 4a fe langevin/spin/ttm {p.alpha} {seed + 21} 3 mu_fdt {mu}\n"
          f"fix 4b gd langevin/spin/ttm {p.alpha} {seed + 22} 3 mu_fdt {mu}\n"
          f"fix 5 all moment/scale/spin {mu}\n"
          f"run {nset}\n")
    s += (f"\n# ---- 2TM-driven pulse (fix ttm/mod source term) ----\n"
          f"unfix 3\n"
          f"fix 3 all ttm/mod {seed + 3} gdfeco.ttm_mod {NGRID} {NGRID} {NGRID} infile te300.txt "
          f"outfile {nout} te.txt\n"
          f"run {nrun}\n")
    (rdir / "in.e3").write_text(s)
    t0 = time.time()
    r = subprocess.run([str(gfc.LMP_EXE), "-in", "in.e3", "-log", "log.lammps"], cwd=rdir,
                       capture_output=True, text=True)
    wall = time.time() - t0
    if r.returncode != 0:
        raise RuntimeError(f"LAMMPS failed in {rdir}:\n{r.stdout[-1500:]}")
    rows = [x for x in gfc.parse_thermo(r.stdout) if x[0] >= neq]   # pulse stage only
    sw, mfe, mgd = gfc.classify_switching(rows)
    (rdir / "magz.csv").write_text("step,mz_fe,mz_gd\n" + "".join(f"{a},{b},{c}\n" for a, b, c in rows))
    tef = sorted(glob.glob(str(rdir / "te.txt.*")), key=lambda f: int(f.rsplit(".", 1)[1]))
    te_t = []
    for f in tef:
        vals = [float(l.split()[3]) for l in Path(f).read_text().splitlines()
                if l.strip() and l[0] != "#"]
        te_t.append((int(f.rsplit(".", 1)[1]), sum(vals) / len(vals)))
    (rdir / "te_t.csv").write_text("step,te\n" + "".join(f"{a},{b}\n" for a, b in te_t))
    for f in tef:
        os.remove(f)
    (rdir / "alloy.data").unlink(missing_ok=True)
    tl = [l.split() for l in (rdir / "tl.txt").read_text().splitlines() if l and l[0] != "#"]
    row = dict(tset=p.tset, e_abs=f"{p.e_abs:g}", eta=f"{p.eta:g}", bulk=p.bulk, rep=p.rep,
               seed=seed, switched=int(sw), final_fe=f"{mfe:.4f}", final_gd=f"{mgd:.4f}",
               te_peak=f"{max(t for _, t in te_t):.1f}" if te_t else "",
               tl_final=tl[-1][1] if tl else "", te_final=f"{te_t[-1][1]:.1f}" if te_t else "",
               wall_s=f"{wall:.0f}")
    new = not Path(p.ledger).exists()
    with open(p.ledger, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        if new:
            w.writeheader()
        w.writerow(row)
    print(row, f"gamma_p={gamma_p:.3f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("one")
    o.add_argument("--tset", choices=sorted(SETS), default="JA22")
    o.add_argument("--e-abs", dest="e_abs", type=float, default=5e8)   # absorbed J/m^3
    o.add_argument("--eta", type=float, default=0.0)
    o.add_argument("--bulk", type=int, default=100)
    o.add_argument("--alpha", type=float, default=0.01)
    o.add_argument("--nside", type=int, default=13)
    o.add_argument("--rep", type=int, default=0)
    o.add_argument("--t-eq", dest="t_eq", type=float, default=5.0)
    o.add_argument("--alpha-eq", dest="alpha_eq", type=float, default=0.1)
    o.add_argument("--t-settle", dest="t_settle", type=float, default=2.0)
    o.add_argument("--t-run", dest="t_run", type=float, default=20.0)
    o.add_argument("--rundir", default="runs")
    o.add_argument("--ledger", default="e3_ledger.csv")
    one(ap.parse_args())
