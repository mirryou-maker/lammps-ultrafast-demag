"""C1 (collaborator comment 1): plot the three temperatures T_e / T_lattice
/ T_spin of the bcc-Fe demonstration on one figure and mark when they meet.

Setup mirrors ttm_spin_demag.py's pulse case (EAM + spin/exchange, lattice
moving, Te(0)=1500 K electron grid), but with:
  - fix ttm ... outfile <N> <file>  -> electron-temperature grid snapshots
  - thermo: lattice kinetic temperature (temp) + spin temperature
    (compute spin element 6)
No source term: after t=0 the electron bath COOLS by feeding the lattice
(G_el) and the spin system (langevin/spin/ttm) until all three meet.
Single species -> the mu_fdt refinement is irrelevant here.
"""
import re
import subprocess
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import gdfeco_switching as gfc

HERE = Path(__file__).resolve().parent
RUN = HERE / "threetemp_runs"
RUN.mkdir(exist_ok=True)
DT = 0.0002
NSTEP = 150000         # 30 ps -- long enough for the three baths to meet
OUTEVERY = 1000
EAM = (HERE / "Fe_Mishin2006.eam.alloy").as_posix()

SCRIPT = f"""units metal
atom_style spin
atom_modify map array
boundary p p p
lattice bcc 2.8665
region box block 0 6 0 6 0 6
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
fix 3 all ttm 12345 2.2e-5 1.0 1.0 1.0 0.0 100.0 2 2 2 infile Te_init.txt outfile {OUTEVERY} Te_snap
fix 4 all langevin/spin/ttm 0.05 48279 3
compute s all spin
variable tspin equal c_s[6]
compute tlat all temp
thermo_style custom step c_tlat v_tspin
thermo 100
run {NSTEP}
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


def read_te_snapshots():
    te = []
    for f in sorted(RUN.glob("Te_snap.*"), key=lambda p: int(p.suffix[1:])):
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


def main():
    for old in RUN.glob("Te_snap.*"):
        old.unlink()
    # initial electron grid at 1500 K, FREE 2TM evolution afterwards
    # (the `set` keyword would instead HOLD Te fixed)
    (RUN / "Te_init.txt").write_text(
        "\n".join(f"{i} {j} {k} 1500.0" for i in range(1, 3) for j in range(1, 3)
                  for k in range(1, 3)) + "\n")
    (RUN / "threetemp.in").write_text(SCRIPT)
    r = subprocess.run([str(gfc.LMP_EXE), "-in", "threetemp.in"], cwd=str(RUN),
                       capture_output=True, text=True)
    (RUN / "threetemp.log").write_text(r.stdout + "\n=== STDERR ===\n" + r.stderr)
    if r.returncode != 0:
        raise RuntimeError(r.stdout[-2000:])

    th = parse_thermo(r.stdout)
    t = th[:, 0] * DT
    te = read_te_snapshots()

    fig, ax = plt.subplots(figsize=(9, 6))
    if len(te):
        ax.plot(te[:, 0], te[:, 1], lw=2.5, color="tab:red",
                label=r"$T_e$ (electron grid)")
    ax.plot(t, th[:, 1], lw=2, color="tab:green", label=r"$T_{lattice}$ (kinetic)")
    # spin-temperature estimator is noisy for 432 spins: raw (faint) + moving avg
    ax.plot(t, th[:, 2], lw=0.6, color="tab:blue", alpha=0.3)
    w = 21
    smooth = np.convolve(th[:, 2], np.ones(w) / w, mode="same")
    ax.plot(t, smooth, lw=2, color="tab:blue",
            label=r"$T_{spin}$ (compute spin, smoothed)")
    # convergence time: first t where all three within 10%
    if len(te):
        te_i = np.interp(t, te[:, 0], te[:, 1])
        spread = (np.max([te_i, th[:, 1], th[:, 2]], axis=0)
                  - np.min([te_i, th[:, 1], th[:, 2]], axis=0))
        mean3 = np.mean([te_i, th[:, 1], th[:, 2]], axis=0)
        conv = np.where(spread < 0.1 * mean3)[0]
        if len(conv):
            tc = t[conv[0]]
            ax.axvline(tc, color="0.5", ls="--")
            ax.annotate(f"3 temperatures meet\n(within 10%) at {tc:.1f} ps",
                        (tc, mean3[conv[0]]), textcoords="offset points",
                        xytext=(15, 40), fontsize=13)
            print(f"three temperatures converge (10%) at t = {tc:.2f} ps")
    ax.set_xlabel("time (ps)", fontsize=16)
    ax.set_ylabel("temperature (K)", fontsize=16)
    ax.tick_params(labelsize=13)
    ax.legend(fontsize=13)
    ax.set_title("bcc Fe, 3-temperature dynamics after a $T_e$ = 1500 K pulse",
                 fontsize=15)
    fig.tight_layout()
    fig.savefig(HERE / "fig_threetemp.png", dpi=200)
    print("saved fig_threetemp.png")


if __name__ == "__main__":
    main()
