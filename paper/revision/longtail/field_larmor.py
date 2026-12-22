"""Larmor test for the field scale (FIELD2 plan, 2026-12-22).

Uniform tilted state (Fe at 30 deg from +z, Gd antiparallel), T = 0, no thermostat, no anisotropy, frozen
lattice, set-R exchange; nominal 10 T along z. Exchange exerts no torque on this state, so each sublattice
precesses about z at the Larmor frequency of the model. Physical value: gamma_e/2pi = 27.99 GHz/T.
Run on ubuntu98 2026-12-22 (output in results/field_larmor.txt):
  without moment/scale/spin: Fe 47.6, Gd 47.2 GHz/T (state not uniform-preserving; not used)
  with moment/scale/spin 1.92 (production): Fe = Gd = 53.75 GHz/T = 1.92 x 27.99
Usage: LMP_EXE=... python field_larmor.py   (runs in runs_field2_test/larmor)
"""
import subprocess, sys, os, math
import lt_eq  # noqa: F401  (sets up gfc/p2 paths)
from lt_campaign import HERE
_d = HERE / "runs_field2_test" / "larmor"
_d.mkdir(parents=True, exist_ok=True)
os.chdir(_d)
from lt_campaign import gfc, p2
p2.apply_set("R"); gfc.GD_FRACTION = 0.25; gfc.N_SIDE = 8; gfc.CUTOFF = 3.4
gfc.build_data_file("alloy.data", seed=5)
LMP = os.environ.get("LMP_EXE", os.path.expanduser("~/repos/lammps/build/lmp"))
for B in (10.0, 5.0, 0.25):
  for scale in (False, True):
    s = f"""units metal
dimension 3
boundary p p p
atom_style spin
atom_modify map array
read_data alloy.data
pair_style spin/exchange 3.4
pair_coeff 1 1 exchange 3.4 0.01762 0.405 3.1677
pair_coeff 2 2 exchange 3.4 0.007864 0.405 3.1677
pair_coeff 1 2 exchange 3.4 -0.006803 0.405 3.1677
group fe type 1
group gd type 2
set group fe spin/atom 1.92 0.5 0.0 0.8660254
set group gd spin/atom 7.63 -0.5 0.0 -0.8660254
fix 1 all precession/spin zeeman {B} 0.0 0.0 1.0
fix 2 all nve/spin lattice frozen
{"fix 5 all moment/scale/spin 1.92" if scale else ""}
timestep 0.0002
compute mf fe spin
compute mg gd spin
thermo_style custom step c_mf[1] c_mf[2] c_mf[3] c_mg[1] c_mg[2] c_mg[3]
thermo 50
thermo_modify format float %.6f
run 25000
"""
    open("in.l","w").write(s)
    r = subprocess.run([LMP,"-in","in.l","-log","none"],capture_output=True,text=True)
    rows=[]
    for line in r.stdout.splitlines():
        p=line.split()
        if len(p)==7 and p[0].isdigit(): rows.append([float(x) for x in p])
    if not rows: print(r.stdout[-2000:]); continue
    for name,ix,iy in (("Fe",1,2),("Gd",4,5)):
        ph=[math.atan2(r_[iy],r_[ix]) for r_ in rows]
        un=[ph[0]]
        for a in ph[1:]:
            d=a-un[-1]; d=(d+math.pi)%(2*math.pi)-math.pi; un.append(un[-1]+d)
        t=[r_[0]*0.0002 for r_ in rows]
        w=(un[-1]-un[0])/(t[-1]-t[0])   # rad/ps
        f=abs(w)/(2*math.pi)*1e3       # GHz
        print(f"B={B} scale={scale} {name}: f={f:.2f} GHz  f/B={f/B:.3f} GHz/T  (gamma_e/2pi=27.99) mz_end={rows[-1][3 if name=='Fe' else 6]:.4f} |m|xy={math.hypot(rows[-1][ix],rows[-1][iy]):.4f}")
