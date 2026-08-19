"""Review2 response: (1) correctly name/report fix ttm's C_e and electron-phonon
friction gamma_p (previously mislabeled as "G_ep"); (2) empirically tune gamma_p
so the lattice equilibrates on Fe's physically expected ~2-3 ps timescale;
(3) use a larger N to reduce compute-spin shot noise in T_spin.

fix ttm syntax: seed C_e rho_e kappa_e gamma_p gamma_s v0 Nx Ny Nz
  C_e = electronic specific heat (energy/(electron*temperature))
  gamma_p = friction coefficient due to electron-ion interactions (mass/time)
    -- this is the actual electron-phonon coupling knob, NOT C_e.

Usage: LMP_EXE=... python gdfeco_threetemp_tuned.py <gamma_p> <n_side> [nsteps]
  n_side: bcc box is n_side x n_side x n_side cells (4 atoms/cell... no, bcc=2/cell)
"""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import gdfeco_switching as gfc

HERE = Path(__file__).resolve().parent
RUN = HERE / "threetemp_tuned_runs"
RUN.mkdir(exist_ok=True)
DT = 0.0002
OUTEVERY = 500
EAM = (HERE / "Fe_Mishin2006.eam.alloy").as_posix()
C_E = 2.2e-5  # electron specific heat (unchanged; this part was already fine)


def make_script(gamma_p, n_side, nsteps, label, seed=48279):
    return f"""units metal
atom_style spin
atom_modify map array
boundary p p p
lattice bcc 2.8665
region box block 0 {n_side} 0 {n_side} 0 {n_side}
create_box 1 box
create_atoms 1 box
mass 1 55.845
set group all spin 2.2 0.0 0.0 1.0
pair_style hybrid/overlay eam/alloy spin/exchange 3.5
pair_coeff * * eam/alloy {EAM} Fe
pair_coeff * * spin/exchange exchange 3.4 0.02726 0.2171 1.841
fix 1 all precession/spin zeeman 0.0 0.0 0.0 1.0
fix 2 all nve/spin lattice moving
timestep {DT}
velocity all create 300.0 4928459
fix 3 all ttm {seed} {C_E} 1.0 1.0 {gamma_p} 0.0 100.0 2 2 2 infile Te_init.txt outfile {OUTEVERY} Te_snap_{label}
fix 4 all langevin/spin/ttm 0.05 {seed+1} 3
compute s all spin
variable tspin equal c_s[6]
compute tlat all temp
thermo_style custom step c_tlat v_tspin
thermo 200
run {nsteps}
"""


def parse_thermo(stdout):
    rows, on = [], False
    for line in stdout.splitlines():
        if re.match(r"\s*Step\s+c_tlat", line):
            on = True
            continue
        if on:
            p = line.split()
            if len(p) == 3 and re.match(r"^-?\d+$", p[0]):
                rows.append([float(v) for v in p])
            elif p and p[0] == "Loop":
                on = False
    return np.array(rows)


def read_te_snapshots(label):
    te = []
    for f in sorted(RUN.glob(f"Te_snap_{label}.*"), key=lambda p: int(p.suffix[1:])):
        vals = []
        for line in f.read_text().splitlines():
            p = line.split()
            if len(p) >= 4 and not line.startswith("#"):
                try:
                    vals.append(float(p[-1]))
                except ValueError:
                    pass
        if vals:
            te.append((int(f.suffix[1:]) * DT, float(np.mean(vals))))
    return np.array(te)


def run_one(gamma_p, n_side, nsteps):
    label = f"g{gamma_p:g}_n{n_side}"
    for old in RUN.glob(f"Te_snap_{label}.*"):
        old.unlink()
    # grid is hardcoded 2x2x2 in make_script (Nx Ny Nz = 2 2 2), independent
    # of the atom lattice n_side -- valid grid indices are always 1..2
    (RUN / "Te_init.txt").write_text(
        "\n".join(f"{i} {j} {k} 1500.0" for i in range(1, 3)
                  for j in range(1, 3) for k in range(1, 3)) + "\n")
    script = make_script(gamma_p, n_side, nsteps, label)
    (RUN / f"threetemp_{label}.in").write_text(script)
    r = subprocess.run([str(gfc.LMP_EXE), "-in", f"threetemp_{label}.in"], cwd=str(RUN),
                       capture_output=True, text=True)
    (RUN / f"threetemp_{label}.log").write_text(r.stdout[-500000:] + "\n=== STDERR ===\n" + r.stderr)
    if r.returncode != 0:
        raise RuntimeError(r.stdout[-2000:])
    th = parse_thermo(r.stdout)
    t = th[:, 0] * DT
    te = read_te_snapshots(label)
    # lattice equilibration time: first t where T_lattice reaches 90% of its
    # final-value approach (simple diagnostic, not a fit)
    tl = th[:, 1]
    t_target = tl[0] + 0.9 * (tl[-1] - tl[0])
    above = np.where(tl >= t_target)[0]
    t_eq = t[above[0]] if len(above) else float("nan")
    print(f"gamma_p={gamma_p:g} N={4*(n_side)**3 if False else 2*n_side**3}: "
          f"T_lattice 0->{tl[-1]:.0f}K, ~90%-of-range reached at t={t_eq:.2f} ps", flush=True)
    return t, th, te, label, t_eq


def main():
    gamma_p = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    n_side = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    nsteps = int(sys.argv[3]) if len(sys.argv) > 3 else 75000  # 15 ps
    t, th, te, label, t_eq = run_one(gamma_p, n_side, nsteps)

    fig, ax = plt.subplots(figsize=(8, 5.5))
    if len(te):
        ax.plot(te[:, 0], te[:, 1], lw=2.2, color="tab:red", label=r"$T_e$")
    ax.plot(t, th[:, 1], lw=2, color="tab:green", label=r"$T_{lattice}$")
    ax.plot(t, th[:, 2], lw=0.5, color="tab:blue", alpha=0.3)
    w = min(21, max(3, len(t) // 20))
    smooth = np.convolve(th[:, 2], np.ones(w) / w, mode="same")
    ax.plot(t, smooth, lw=2, color="tab:blue", label=r"$T_{spin}$ (smoothed)")
    ax.axvline(t_eq, color="0.5", ls="--")
    ax.set_xlabel("time (ps)"); ax.set_ylabel("temperature (K)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(HERE / f"fig_threetemp_tuned_{label}.png", dpi=200)
    print("saved", f"fig_threetemp_tuned_{label}.png")


if __name__ == "__main__":
    main()
