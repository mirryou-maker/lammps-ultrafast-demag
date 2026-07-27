"""Phase 1.5 (REVISION_PLAN_v2): qualitative longitudinal acoustic phonon
pulse. bcc-Fe slab (EAM, free z surfaces); a thin end region is given a
sudden thermal kick (impulsive heating stand-in); the resulting compressive
pulse should propagate at the Fe longitudinal sound velocity
(~5.9 km/s = 59 A/ps). Observable: bin-averaged v_z(z, t) map + front speed.

Qualitative scope per user decision. Pure lattice run (spin degrees not
needed for the demonstration; the same slab runs with the spin overlay).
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
RUN = HERE / "phase1_runs"
RUN.mkdir(exist_ok=True)
A = 2.8665
NZ = 80          # cells along z -> slab ~229 A
HOT = 6          # heated cells at the bottom
V_SOUND = 59.0   # A/ps, Fe longitudinal

SCRIPT = f"""units metal
atom_style atomic
boundary p p s
lattice bcc {A}
region box block 0 6 0 6 0 {NZ}
create_box 1 box
create_atoms 1 box
mass 1 55.845
pair_style eam/alloy
pair_coeff * * {(HERE / 'Fe_Mishin2006.eam.alloy').as_posix()} Fe
velocity all create 10.0 8251 mom yes
region hot block INF INF INF INF 0 {HOT}
group hot region hot
velocity hot create 2500.0 9151 mom yes
timestep 0.001
compute cz all chunk/atom bin/1d z lower {A} units box
fix prof all ave/chunk 20 1 20 cz vz file phonon.profile
fix i all nve
thermo 500
run 4000
"""


def main():
    if not (RUN / "phonon.profile").exists():
        (RUN / "phonon.in").write_text(SCRIPT)
        r = subprocess.run([str(gfc.LMP_EXE), "-in", "phonon.in"], cwd=str(RUN),
                           capture_output=True, text=True)
        (RUN / "phonon.log").write_text(r.stdout + "\n=== STDERR ===\n" + r.stderr)
        if r.returncode != 0:
            raise RuntimeError(r.stdout[-1500:])

    # parse fix ave/chunk profile: blocks of "timestep nchunk" then rows
    frames, times, cur = [], [], None
    for line in (RUN / "phonon.profile").read_text().splitlines():
        if line.startswith("#"):
            continue
        p = line.split()
        if len(p) == 3:  # section header: timestep nchunk totalcount
            if cur is not None:
                frames.append(cur)
            times.append(int(p[0]) * 0.001)
            cur = []
        elif len(p) == 4 and cur is not None:
            cur.append((float(p[1]), float(p[3])))  # z-coord, vz
    if cur:
        frames.append(cur)

    zs = np.array([c[0] for c in frames[0]])
    V = np.array([[c[1] for c in fr] for fr in frames])  # (t, z)
    times = np.array(times[:len(V)])

    # main-pulse position: z of the |vz| maximum outside the heated zone
    # (a max-z threshold detector instead latches onto the weak wave launched
    #  by the free TOP surface at t=0 -- see phase1 log)
    zmin = 40.0
    mask = zs >= zmin
    front = np.array([zs[mask][np.argmax(np.abs(row[mask]))] for row in V])
    sel = (times > 0.4) & (front > zmin + 5) & (front < zs.max() - 20)
    speed = np.polyfit(times[sel], front[sel], 1)[0] if sel.sum() > 3 else float("nan")
    print(f"1.5 LA pulse front speed ~ {speed:.0f} A/ps "
          f"(Fe longitudinal sound ~{V_SOUND:.0f} A/ps)", flush=True)

    fig, ax = plt.subplots(figsize=(8, 5.5))
    im = ax.imshow(V.T, origin="lower", aspect="auto", cmap="RdBu_r",
                   extent=[times[0], times[-1], zs[0], zs[-1]],
                   vmin=-np.abs(V).max(), vmax=np.abs(V).max())
    ax.plot(times[sel], front[sel], "k.", ms=3, label="front")
    ax.plot(times, times * V_SOUND + zs[HOT], "g--", lw=1.5,
            label=f"sound {V_SOUND:.0f} A/ps")
    ax.set_xlabel("time (ps)"); ax.set_ylabel("z (A)")
    ax.set_title(f"LA pulse after impulsive edge heating: front ~{speed:.0f} A/ps")
    ax.legend(loc="lower right", fontsize=11)
    fig.colorbar(im, ax=ax, label=r"$\langle v_z \rangle$ (A/ps)")
    fig.tight_layout()
    fig.savefig(HERE / "phase1_5_phonon.png", dpi=200)
    print("saved phase1_5_phonon.png", flush=True)


if __name__ == "__main__":
    main()
