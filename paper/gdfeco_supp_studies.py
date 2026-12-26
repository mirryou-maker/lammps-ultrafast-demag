"""Final-code (v2: moment/scale/spin + FDT noise, set R literature params,
alpha_t=0.01) recompute of the remaining pre-FDT (v1) Results/Supplementary
sections: S1 energy conservation, S2 alpha_t/K sensitivity, S3 large-N
convergence, and the Ostler-2012-style 10 T opposing-field comparison.
Headline condition: Te0=1100K, d=6 (set R, full_a001 winner, P=1.00, n=20).

Usage: LMP_EXE=... python gdfeco_supp_studies.py s1|s2|s3|ostler [P2_WORKERS] [P2_WORKER]
"""
import csv
import re
import subprocess
import sys
from pathlib import Path

import gdfeco_switching as gfc
from gdfeco_tau_composition import apply_set_r, make_schedule, TE0, DMULT

HERE = Path(__file__).resolve().parent


def build_input_s1(data_path, seed_base, extra_steps=3000, zeeman_bz=0.0):
    """Pulse protocol (thermostat + ttm) then an adiabatic segment with both
    removed, tracking whole-system magnetic energy (compute spin field 5)."""
    sched = make_schedule(TE0, DMULT)
    header = f"""units metal
dimension 3
boundary p p p
atom_style spin
atom_modify map array

read_data {data_path}

pair_style spin/exchange {gfc.CUTOFF}
pair_coeff 1 1 exchange {gfc.CUTOFF} {gfc.J1_FEFE} {gfc.J2_COMMON} {gfc.J3_COMMON}
pair_coeff 2 2 exchange {gfc.CUTOFF} {gfc.J1_GDGD} {gfc.J2_COMMON} {gfc.J3_COMMON}
pair_coeff 1 2 exchange {gfc.CUTOFF} {gfc.J1_FEGD} {gfc.J2_COMMON} {gfc.J3_COMMON}

group fe type 1
group gd type 2

fix 1 all precession/spin zeeman {zeeman_bz} 0.0 0.0 1.0 anisotropy {gfc.ANISO_K} 0.0 0.0 1.0
fix 2 all nve/spin lattice frozen

timestep {gfc.DT}

fix 4a fe langevin/spin/ttm {gfc.ALPHA_FE} {seed_base+1} 3 mu_fdt {gfc.MOMENT_CORRECTION_MU_REF}
fix 4b gd langevin/spin/ttm {gfc.ALPHA_GD} {seed_base+2} 3 mu_fdt {gfc.MOMENT_CORRECTION_MU_REF}
fix 5 all moment/scale/spin {gfc.MOMENT_CORRECTION_MU_REF}

compute mag_fe fe spin
compute mag_gd gd spin
compute mag_all all spin
variable magz_fe equal c_mag_fe[3]
variable magz_gd equal c_mag_gd[3]
variable emag equal c_mag_all[5]

thermo_style custom step v_magz_fe v_magz_gd v_emag
thermo 40
"""
    stages = []
    for i, (Te, nsteps) in enumerate(sched):
        unfix = "unfix 3\n" if i > 0 else ""
        stages.append(f"{unfix}fix 3 all ttm {seed_base+3} 3.5 1.0 1.0 1.0 0.0 100.0 2 2 2 set {Te}\n"
                      f"run {nsteps}\n")
    tail = f"unfix 3\nunfix 4a\nunfix 4b\nrun {extra_steps}\n"
    return header + "\n".join(stages) + "\n" + tail


def parse_thermo3(stdout):
    rows = []
    in_table = False
    for line in stdout.splitlines():
        if re.match(r"\s*Step\s+v_magz_fe\s+v_magz_gd\s+v_emag", line):
            in_table = True
            continue
        if in_table:
            p = line.split()
            if len(p) == 4 and re.match(r"^-?\d+$", p[0]):
                rows.append((int(p[0]), float(p[1]), float(p[2]), float(p[3])))
            elif p and p[0] == "Loop":
                in_table = False
    return rows


def run_raw(in_text, label):
    in_path = gfc.RUN_DIR / f"gdfeco_{label}.in"
    log_path = gfc.RUN_DIR / f"gdfeco_{label}.log"
    in_path.write_text(in_text)
    r = subprocess.run([str(gfc.LMP_EXE), "-in", str(in_path)], cwd=str(gfc.RUN_DIR),
                        capture_output=True, text=True)
    log_path.write_text(r.stdout + "\n=== STDERR ===\n" + r.stderr)
    if r.returncode != 0:
        raise RuntimeError(f"LAMMPS failed for {label}: {r.stdout[-1500:]}")
    return r.stdout


def stage_s1():
    apply_set_r()
    gfc.N_SIDE = 13
    gfc.GD_FRACTION = 0.25
    out_dir = HERE / "s1_energy"
    out_dir.mkdir(exist_ok=True)
    seed = 50_000_001
    label = "s1_headline"
    data_path = gfc.RUN_DIR / f"{label}.data"
    gfc.build_data_file(data_path, seed=seed + 7)
    stdout = run_raw(build_input_s1(data_path, seed), label)
    rows = parse_thermo3(stdout)
    with open(out_dir / "s1_trajectory.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["step", "time_ps", "magz_fe", "magz_gd", "emag_eV"])
        for step, mfe, mgd, e in rows:
            w.writerow([step, step * gfc.DT, mfe, mgd, e])
    # relative drift over the adiabatic tail (last 3000 steps)
    tail = [r for r in rows if r[0] > rows[-1][0] - 3000]
    e0, ef = tail[0][3], tail[-1][3]
    drift = abs(ef - e0) / abs(e0) if e0 else float("nan")
    print(f"s1: adiabatic drift |dE/E| = {drift:.3e} (E0={e0:.4f}, Ef={ef:.4f} eV)", flush=True)
    with open(out_dir / "s1_summary.csv", "w", newline="") as f:
        csv.writer(f).writerow(["E0_eV", "Ef_eV", "rel_drift"])
        csv.writer(f).writerow([e0, ef, drift])


def stage_s2(nw, wk):
    ledger = HERE / (f"s2_ledger_w{wk}.csv" if nw > 1 else "s2_ledger.csv")
    done = set()
    if ledger.exists():
        for r in csv.DictReader(open(ledger)):
            done.add((r["param"], r["scale"], r["rep"]))
    else:
        with open(ledger, "w", newline="") as f:
            csv.writer(f).writerow(["param", "scale", "rep", "switched"])
    scales = [0.5, 0.75, 1.0, 1.5]
    jobs = [(p, s, r) for p in ("alpha", "K") for s in scales for r in range(20)]
    todo = [(p, s, r) for i, (p, s, r) in enumerate(jobs)
            if i % nw == wk and (p, f"{s:g}", str(r)) not in done]
    print(f"s2: {len(todo)} runs to do", flush=True)
    for p, s, r in todo:
        apply_set_r()
        gfc.N_SIDE = 13
        gfc.GD_FRACTION = 0.25
        if p == "alpha":
            gfc.ALPHA_FE = gfc.ALPHA_GD = 0.01 * s
        else:
            gfc.ANISO_K = 5.0384e-5 * s
        seed = 60_000_000 + hash((p, s, r)) % 1_000_000
        label = f"s2_{p}_{s:g}_r{r}"
        data_path = gfc.RUN_DIR / f"{label}.data"
        gfc.build_data_file(data_path, seed=seed + 7)
        rows = gfc.run_case(data_path, make_schedule(TE0, DMULT), label, seed_base=seed)
        switched, _, _ = gfc.classify_switching(rows)
        with open(ledger, "a", newline="") as f:
            csv.writer(f).writerow([p, f"{s:g}", r, int(switched)])
        print(f"  {p} x{s:g} rep{r}: {'SW' if switched else '--'}", flush=True)
    print("s2 stage complete", flush=True)


def stage_s3(nw, wk):
    ledger = HERE / (f"s3_ledger_w{wk}.csv" if nw > 1 else "s3_ledger.csv")
    done = set()
    if ledger.exists():
        for r in csv.DictReader(open(ledger)):
            done.add((r["nside"], r["rep"]))
    else:
        with open(ledger, "w", newline="") as f:
            csv.writer(f).writerow(["nside", "rep", "switched"])
    jobs = [(ns, r) for ns in (13, 16, 18) for r in range(20)]
    todo = [(ns, r) for i, (ns, r) in enumerate(jobs)
            if i % nw == wk and (str(ns), str(r)) not in done]
    print(f"s3: {len(todo)} runs to do", flush=True)
    for ns, r in todo:
        apply_set_r()
        gfc.N_SIDE = ns
        gfc.GD_FRACTION = 0.25
        seed = 70_000_000 + ns * 1000 + r
        label = f"s3_ns{ns}_r{r}"
        data_path = gfc.RUN_DIR / f"{label}.data"
        gfc.build_data_file(data_path, seed=seed + 7)
        rows = gfc.run_case(data_path, make_schedule(TE0, DMULT), label, seed_base=seed)
        switched, _, _ = gfc.classify_switching(rows)
        with open(ledger, "a", newline="") as f:
            csv.writer(f).writerow([ns, r, int(switched)])
        print(f"  N_side={ns} rep{r}: {'SW' if switched else '--'}", flush=True)
    print("s3 stage complete", flush=True)


def stage_ostler(nw, wk, bz=10.0, tag="ostler"):
    """Field along the initial Fe direction (+z), opposing reversal.
    bz=10.0 reproduces the Ostler et al. (2012) opposing-field check;
    bz=0.5 reproduces the Radu et al. (2011) applied-field magnitude."""
    ledger = HERE / (f"{tag}_ledger_w{wk}.csv" if nw > 1 else f"{tag}_ledger.csv")
    done = set()
    if ledger.exists():
        done = {r["rep"] for r in csv.DictReader(open(ledger))}
    else:
        with open(ledger, "w", newline="") as f:
            csv.writer(f).writerow(["rep", "switched", "final_fe", "final_gd"])
    todo = [r for r in range(10) if r % nw == wk and str(r) not in done]
    print(f"{tag}: {len(todo)} runs to do", flush=True)
    for r in todo:
        apply_set_r()
        gfc.N_SIDE = 13
        gfc.GD_FRACTION = 0.25
        seed = 81_000_000 + r
        label = f"{tag}_r{r}"
        data_path = gfc.RUN_DIR / f"{label}.data"
        gfc.build_data_file(data_path, seed=seed + 7)
        stdout = run_raw(build_input_s1(data_path, seed, extra_steps=0, zeeman_bz=bz), label)
        rows = [(s, mfe, mgd) for s, mfe, mgd, _ in parse_thermo3(stdout)]
        switched, mfeF, mgdF = gfc.classify_switching(rows)
        with open(ledger, "a", newline="") as f:
            csv.writer(f).writerow([r, int(switched), f"{mfeF:.4f}", f"{mgdF:.4f}"])
        print(f"  rep{r}: {'SW' if switched else '--'}", flush=True)
    print(f"{tag} stage complete", flush=True)


def main():
    stage = sys.argv[1]
    nw = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    wk = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    gfc.RUN_DIR.mkdir(exist_ok=True)
    if stage == "s1":
        stage_s1()
    elif stage == "s2":
        stage_s2(nw, wk)
    elif stage == "s3":
        stage_s3(nw, wk)
    elif stage == "ostler":
        stage_ostler(nw, wk, bz=10.0, tag="ostler")
    elif stage == "radu":
        stage_ostler(nw, wk, bz=0.5, tag="radu")
    else:
        raise SystemExit(f"unknown stage {stage}")


if __name__ == "__main__":
    main()
