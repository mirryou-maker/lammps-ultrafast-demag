"""Ostler 2012 Fig. 2 comparison run: heat-induced switching under a 10 T
applied field (REVISION_PLAN C1 / option 2).

Ostler et al., Nat. Commun. 3, 666 (2012), Fig. 2 computes sublattice
m_z(t) with fields of 10/40/50 T applied ALONG THE INITIAL Fe direction
(i.e., opposing the reversal) to demonstrate that heat-driven switching
is insensitive to applied fields. Here we reproduce the 10 T case with
our corrected LAMMPS setup: representative near-optimal pulse
(Te = 2500 K, d = 2.0), field 10 T along +z (initial Fe direction),
n = 10 replicas, moment correction ON, N = 8788.

Outputs:
  gdfeco_ostler_field10T.csv          -- all replica trajectories (long form)
  gdfeco_representative_transient_10T.csv -- first switched replica
     (time_ps, mz_fe, mz_gd, normalized to |m_z(0)|), the input expected by
     make_ostler_comparison.py
  gdfeco_ostler_field10T_plot.png     -- all trajectories + switching count

Field units: fix precession/spin zeeman H x y z takes H in Tesla
(fix_precession_spin.cpp: H_field *= 2*mub/hbar [rad THz/T]).
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import gdfeco_switching as gfc

gfc.MOMENT_CORRECTION = True

HERE = Path(__file__).resolve().parent
N_REPLICAS = 10
B_TESLA = 10.0
SCHEDULE = [(2500.0, 2000), (1200.0, 2000), (500.0, 2000), (300.0, 4000)]  # d=2.0

_orig_make_input = gfc.make_input


def make_input_with_field(data_path, schedule, label, seed_base=10000):
    text = _orig_make_input(data_path, schedule, label, seed_base=seed_base)
    old = "fix 1 all precession/spin zeeman 0.0 0.0 0.0 1.0"
    new = f"fix 1 all precession/spin zeeman {B_TESLA} 0.0 0.0 1.0"
    assert old in text, "zeeman line not found in template"
    return text.replace(old, new)


gfc.make_input = make_input_with_field


def main():
    gfc.RUN_DIR.mkdir(exist_ok=True)
    data_path = gfc.RUN_DIR / "gdfeco_ostler10T.data"
    gfc.build_data_file(data_path)

    all_traj, n_switched, rep_traj = [], 0, None
    for rep in range(N_REPLICAS):
        rows = gfc.run_case(data_path, SCHEDULE, f"ostler10T_r{rep}",
                            seed_base=990000 + rep * 449)
        switched, mfeF, mgdF = gfc.classify_switching(rows)
        n_switched += int(switched)
        print(f"rep {rep}: {'SWITCHED' if switched else 'no'} "
              f"(final Fe {mfeF:+.2f}, Gd {mgdF:+.2f})", flush=True)
        all_traj.append((rep, switched, rows))
        if switched and rep_traj is None:
            rep_traj = rows

    print(f"P(switch) under {B_TESLA} T opposing field: "
          f"{n_switched}/{N_REPLICAS}", flush=True)

    with open(HERE / "gdfeco_ostler_field10T.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["replica", "switched", "step", "time_ps", "mz_fe", "mz_gd"])
        for rep, sw, rows in all_traj:
            for step, mfe, mgd in rows:
                w.writerow([rep, int(sw), step, step * gfc.DT, mfe, mgd])

    if rep_traj is not None:
        mfe0, mgd0 = abs(rep_traj[0][1]), abs(rep_traj[0][2])
        with open(HERE / "gdfeco_representative_transient_10T.csv", "w",
                  newline="") as f:
            w = csv.writer(f)
            w.writerow(["time_ps", "mz_fe", "mz_gd"])
            for step, mfe, mgd in rep_traj:
                w.writerow([step * gfc.DT, mfe / mfe0, mgd / mgd0])

    fig, ax = plt.subplots(figsize=(7, 4.5))
    for rep, sw, rows in all_traj:
        t = [r[0] * gfc.DT for r in rows]
        style = dict(lw=1.6) if sw else dict(lw=0.7, alpha=0.4)
        ax.plot(t, [r[1] for r in rows], color="tab:blue", **style)
        ax.plot(t, [r[2] for r in rows], color="tab:red", **style)
    ax.axhline(0, color="0.7", lw=0.8)
    ax.set_xlabel("time (ps)")
    ax.set_ylabel(r"$m_z$ per sublattice")
    ax.set_title(f"GdFeCo pulse under B = {B_TESLA} T (+z, opposing reversal): "
                 f"{n_switched}/{N_REPLICAS} switched\n"
                 "blue: Fe, red: Gd; bold: switched replicas")
    fig.tight_layout()
    fig.savefig(HERE / "gdfeco_ostler_field10T_plot.png", dpi=200)
    print("Saved gdfeco_ostler_field10T_plot.png")


if __name__ == "__main__":
    main()
