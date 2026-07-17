"""Energy-conservation validation for the GdFeCo production setup
(PAPER_STRATEGY.md item 5.1-3; paper Fig. 4 supplement).

Reviewer-proofing: so far energy conservation was verified only in the
single-species Fe demo (ttm_spin_demag.py). This script demonstrates the
integrator's correctness in the exact GdFeCo production configuration by
running, for 1-2 representative (peak Te, cooling) conditions:

  Stage A (thermostatted): the normal pulse protocol with
    fix langevin/spin/ttm active -- we log the magnetic energy and spin
    temperature to show they track the prescribed Te(t) bath.
  Stage B (adiabatic): thermostat and TTM unfixed, pure precessional
    dynamics -- total magnetic energy must be conserved to integrator
    precision. The relative drift over the stage is the headline number.

Outputs: gdfeco_energy_conservation.csv + _plot.png (2 panels:
magnetic energy / spin temperature vs time, adiabatic segment marked).

Requires lmp with the repo fixes compiled in (env var LMP_EXE or on PATH),
MOMENT_CORRECTION on. Runtime: ~2 runs x ~6000 steps at N=8788.
"""
import csv
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import gdfeco_switching as gfc

gfc.MOMENT_CORRECTION = True

HERE = Path(__file__).resolve().parent
RUN_DIR = gfc.RUN_DIR
RUN_DIR.mkdir(exist_ok=True)

# Representative conditions: near-optimal switching cell and a sub-threshold one
CONDITIONS = {
    "optimal_Te2500_d2": [(2500.0, 2000), (1200.0, 2000), (300.0, 2000)],
    "threshold_Te1400_d1": [(1400.0, 1000), (700.0, 1000), (300.0, 2000)],
}
ADIABATIC_STEPS = 3000   # stage B length

THERMO_RE = re.compile(r"\s*Step\s+v_magz_fe\s+v_magz_gd\s+v_emag\s+v_tspin")


def make_input(data_path, schedule, seed_base):
    """Variant of gfc.make_input with extended thermo (magnetic energy, spin
    temperature from compute spin) and a final adiabatic stage."""
    base = gfc.make_input(data_path, schedule, "energy", seed_base=seed_base)
    # extend thermo columns: compute spin gives [.., |m|, E_mag, T_spin]
    base = base.replace(
        "thermo_style custom step v_magz_fe v_magz_gd",
        "compute magall all spin\n"
        "variable emag equal c_magall[5]\n"
        "variable tspin equal c_magall[6]\n"
        "thermo_style custom step v_magz_fe v_magz_gd v_emag v_tspin",
    )
    # stage B: drop thermostat + TTM, pure conservative spin dynamics
    base += (
        "\n# --- adiabatic stage: energy must be conserved ---\n"
        "unfix 3\nunfix 4a\nunfix 4b\n"
        f"run {ADIABATIC_STEPS}\n"
    )
    return base


def parse(stdout):
    rows, in_table = [], False
    for line in stdout.splitlines():
        if THERMO_RE.match(line):
            in_table = True
            continue
        if in_table:
            parts = line.split()
            if len(parts) == 5 and re.match(r"^-?\d+$", parts[0]):
                rows.append(tuple(float(p) for p in parts))
            elif parts and parts[0] == "Loop":
                in_table = False
    return rows


def main():
    data_path = RUN_DIR / "gdfeco_energy.data"
    gfc.build_data_file(data_path)

    all_rows = {}
    for label, schedule in CONDITIONS.items():
        in_path = RUN_DIR / f"gdfeco_energy_{label}.in"
        in_path.write_text(make_input(data_path, schedule, seed_base=550000))
        import subprocess
        result = subprocess.run([str(gfc.LMP_EXE), "-in", str(in_path)],
                                cwd=str(RUN_DIR), capture_output=True, text=True)
        (RUN_DIR / f"gdfeco_energy_{label}.log").write_text(
            result.stdout + "\n=== STDERR ===\n" + result.stderr)
        if result.returncode != 0:
            raise RuntimeError(f"LAMMPS failed for {label}: {result.stdout[-2000:]}")
        rows = parse(result.stdout)
        all_rows[label] = rows

        n_thermo_steps = sum(n for _, n in schedule)
        adia = [r for r in rows if r[0] >= n_thermo_steps]
        e0, e1 = adia[0][3], adia[-1][3]
        drift = abs(e1 - e0) / abs(e0) if e0 else float("nan")
        print(f"{label}: adiabatic |dE/E| over {ADIABATIC_STEPS} steps = {drift:.3e}")

    with open(HERE / "gdfeco_energy_conservation.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["condition", "step", "magz_fe", "magz_gd", "emag_eV", "tspin_K"])
        for label, rows in all_rows.items():
            for r in rows:
                w.writerow([label, int(r[0]), *r[1:]])

    fig, axes = plt.subplots(2, 1, figsize=(7, 7), sharex=True)
    for label, rows in all_rows.items():
        t = [r[0] * gfc.DT for r in rows]
        axes[0].plot(t, [r[3] for r in rows], label=label)
        axes[1].plot(t, [r[4] for r in rows], label=label)
    n_thermo = sum(n for _, n in CONDITIONS["optimal_Te2500_d2"]) * gfc.DT
    for ax in axes:
        ax.axvline(n_thermo, color="0.5", ls="--", lw=0.8)
        ax.legend(fontsize=8)
    axes[0].set_ylabel("magnetic energy (eV)")
    axes[1].set_ylabel("spin temperature (K)")
    axes[1].set_xlabel("time (ps)")
    axes[0].set_title("GdFeCo production run: thermostatted -> adiabatic (right of dashed line)")
    fig.tight_layout()
    fig.savefig(HERE / "gdfeco_energy_conservation_plot.png", dpi=200)
    print("Saved gdfeco_energy_conservation_plot.png")


if __name__ == "__main__":
    main()
