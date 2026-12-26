"""Phase 2 recalculation campaign (REVISION_PLAN_v2): v2 code
(moment correction + FDT noise), two parameter sets, ledger-based and
RESUMABLE -- every completed run is appended to phase2_ledger.csv
immediately and is never recomputed.

Stages (CLI arg):
  quick  4x4 grid x n=10, alpha=0.05, both sets            (~320 runs)
  tau    representative cell tau extraction, n=20,
         alphas 0.01/0.05/0.10, both sets                  (~120 runs)
  full   8x8 grid x n=20, alpha=0.05, both sets            (~2560 runs)
  conv   size scan N_side 5/9/13, n=20, both sets          (~120 runs)
  extd   literature alpha=0.01, extended cooling duration
         (d up to 8x) at each set's best full-scan Te,
         n=20                                              (~400 runs)
  extd_a05  same Te/d grid as extd but alpha=0.05 (contingency
         if extd shows no switching recovery)               (~400 runs)
  extd_fine boundary refinement: d in {4.5,5,5.5,6.5,7,7.5}
         (skips the already-computed 4/6/8 grid points),
         same 4 (set,Te) combos as extd, alpha=0.01          (~480 runs)
  full_a001  genuine 8x8 (Te x d) phase diagram at literature
         alpha=0.01, d re-scoped to [1..8] (extd showed d<3
         is empty at alpha=0.01), n=20, both sets           (~2560 runs)

Usage:  LMP_EXE=... python phase2_campaign.py quick
Ledger columns: stage,set,alpha,peak_Te,dmult,nside,rep,seed,switched,
                final_fe,final_gd
"""
import csv
import sys
from pathlib import Path

import gdfeco_switching as gfc

HERE = Path(__file__).resolve().parent
LEDGER = HERE / "phase2_ledger.csv"
COLS = ["stage", "set", "alpha", "peak_Te", "dmult", "nside", "rep", "seed",
        "switched", "final_fe", "final_gd"]

SETS = {
    "O": dict(J1_FEFE=0.028087, MOM_FE=2.217),   # v1-draft combination
    "R": dict(J1_FEFE=0.01762, MOM_FE=1.92),     # user-specified Radu/Ostler-PRB
}


def make_schedule(peak_te, dmult):
    base = int(1000 * dmult)
    hold = int(2000 * dmult)
    return [(peak_te, base), (peak_te / 2.0, base), (300.0, hold)]


def load_ledger():
    done = set()
    if LEDGER.exists():
        with open(LEDGER, newline="") as f:
            for r in csv.DictReader(f):
                done.add((r["stage"], r["set"], r["alpha"], r["peak_Te"],
                          r["dmult"], r["nside"], r["rep"]))
    else:
        with open(LEDGER, "w", newline="") as f:
            csv.writer(f).writerow(COLS)
    return done


def append_ledger(row):
    with open(LEDGER, "a", newline="") as f:
        csv.writer(f).writerow([row[c] for c in COLS])


def apply_set(name):
    p = SETS[name]
    gfc.J1_FEFE = p["J1_FEFE"]
    gfc.MOM_FE = p["MOM_FE"]
    gfc.MOMENT_CORRECTION_MU_REF = p["MOM_FE"]
    gfc.MOMENT_CORRECTION = True
    gfc.MOMENT_FDT = True


def one_run(stage, sname, alpha, te, dmult, nside, rep):
    apply_set(sname)
    # attribution control: stages ending in _v1 disable the FDT noise fix
    # (isolates the effect of the 1/sqrt(mu) noise change)
    if stage.endswith("_v1"):
        gfc.MOMENT_FDT = False
    gfc.ALPHA_FE = gfc.ALPHA_GD = alpha
    gfc.N_SIDE = nside
    seed = (abs(hash((stage, sname, round(alpha, 3), te, dmult, nside, rep)))
            % 10_000_000) + 10_000_000
    # per-replica random alloy configuration (Phase 0.3); file name carries
    # the full key so parallel workers never collide
    label = f"p2_{stage}_{sname}_a{alpha:g}_T{te:g}_d{dmult:g}_ns{nside}_r{rep}"
    data_path = gfc.RUN_DIR / f"{label}.data"
    gfc.build_data_file(data_path, seed=seed + 7)
    rows = gfc.run_case(data_path, make_schedule(te, dmult), label, seed_base=seed)
    switched, mfe, mgd = gfc.classify_switching(rows)
    return dict(stage=stage, set=sname, alpha=f"{alpha:g}", peak_Te=f"{te:g}",
                dmult=f"{dmult:g}", nside=str(nside), rep=str(rep), seed=str(seed),
                switched=int(switched), final_fe=f"{mfe:.4f}", final_gd=f"{mgd:.4f}")


def jobs_for(stage):
    if stage == "quick":
        for sname in SETS:
            for te in [1100.0, 1400.0, 2000.0, 2600.0]:
                for d in [0.75, 1.25, 1.75, 2.25]:
                    for rep in range(10):
                        yield (stage, sname, 0.05, te, d, 13, rep)
    elif stage == "tau":
        # per-set representative cell = best cell of the quick scan
        for sname, te in [("O", 1400.0), ("R", 1100.0)]:
            for alpha in [0.01, 0.05, 0.10]:
                for rep in range(20):
                    yield (stage, sname, alpha, te, 2.25, 13, rep)
    elif stage == "full":
        for sname in SETS:
            for te in [800.0, 1100.0, 1400.0, 1700.0, 2000.0, 2300.0, 2600.0, 2900.0]:
                for d in [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25]:
                    for rep in range(20):
                        yield (stage, sname, 0.05, te, d, 13, rep)
    elif stage == "attrib_v1":
        # FDT off (v1 noise), otherwise identical to the best quick cells
        for sname, te in [("O", 1400.0), ("R", 1100.0)]:
            for rep in range(10):
                yield (stage, sname, 0.05, te, 2.25, 13, rep)
    elif stage in ("extd", "extd_a05"):
        alpha = 0.01 if stage == "extd" else 0.05
        # REVISION_PLAN_v2 / PARAMSET_COMPARISON.md follow-up: at literature
        # alpha=0.01 the step-profile Te(t) shows zero switching up to
        # d=2.25 (the full-scan range). Test whether a longer cooling
        # window recovers switching. Two representative Te per set: the
        # full-scan optimum plus one neighboring value, to hedge against
        # the optimum shifting together with the wider cooling window.
        reps_by_set = {"O": [1700.0, 1400.0], "R": [1100.0, 1400.0]}
        for sname, tes in reps_by_set.items():
            for te in tes:
                for d in [2.25, 3.0, 4.0, 6.0, 8.0]:
                    for rep in range(20):
                        yield (stage, sname, alpha, te, d, 13, rep)
    elif stage == "extd_fine":
        # boundary refinement between the extd grid points (4/6/8) where the
        # sharp P=0 -> P~1 transition occurs; also covers the anomalous dip
        # at set O, Te=1700K, d=8 (0.15 after rising to 0.65 at d=6)
        reps_by_set = {"O": [1700.0, 1400.0], "R": [1100.0, 1400.0]}
        for sname, tes in reps_by_set.items():
            for te in tes:
                for d in [4.5, 5.0, 5.5, 6.5, 7.0, 7.5]:
                    for rep in range(20):
                        yield (stage, sname, 0.01, te, d, 13, rep)
    elif stage == "full_a001":
        # genuine 8x8 phase diagram at literature alpha=0.01 (parity with
        # "full", but the d-grid is re-scoped to [1..8] instead of
        # [0.5..2.25]: extd showed P=0 for d<3 at alpha=0.01 across all
        # tested (set,Te) combos, so the original full-stage d-range would
        # be near-empty here. This also extends the extd/extd_fine
        # cooling-duration recovery study, previously run at only 2
        # representative Te per set, to the full 8-value Te grid.
        for sname in SETS:
            for te in [800.0, 1100.0, 1400.0, 1700.0, 2000.0, 2300.0, 2600.0, 2900.0]:
                for d in [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]:
                    for rep in range(20):
                        yield (stage, sname, 0.01, te, d, 13, rep)
    elif stage == "conv":
        for sname in SETS:
            for nside in [5, 9, 13]:
                for rep in range(20):
                    yield (stage, sname, 0.05, 1400.0, 2.0, nside, rep)
    else:
        raise SystemExit(f"unknown stage {stage}")


def main():
    stage = sys.argv[1] if len(sys.argv) > 1 else "quick"
    gfc.RUN_DIR.mkdir(exist_ok=True)
    # parallel workers: P2_WORKERS=N P2_WORKER=k (0-based) partitions jobs by
    # index stride; each worker writes its own ledger shard to avoid append
    # races (merge shards with: cat phase2_ledger_w*.csv >> phase2_ledger.csv)
    # P2_SET=O|R restricts to one parameter set (for splitting a stage across
    # two machines, e.g. set O on host A, set R on host B).
    # P2_HOST_TAG=<tag> namespaces the ledger shard filename
    # (phase2_ledger_<tag>_w{k}.csv) so shards from different machines never
    # collide when copied into the same directory for merging.
    import os
    nw = int(os.environ.get("P2_WORKERS", "1"))
    wk = int(os.environ.get("P2_WORKER", "0"))
    set_filter = os.environ.get("P2_SET")
    host_tag = os.environ.get("P2_HOST_TAG")
    global LEDGER
    main_done = load_ledger()          # skip anything already in main ledger
    if nw > 1:
        tag = f"{host_tag}_" if host_tag else ""
        LEDGER = HERE / f"phase2_ledger_{tag}w{wk}.csv"
    done = main_done | load_ledger()
    jobs = jobs_for(stage)
    if set_filter:
        jobs = (j for j in jobs if j[1] == set_filter)
    todo = [j for i, j in enumerate(jobs)
            if i % nw == wk
            and (j[0], j[1], f"{j[2]:g}", f"{j[3]:g}", f"{j[4]:g}", str(j[5]),
                 str(j[6])) not in done]
    print(f"stage={stage}: {len(todo)} runs to do (ledger has {len(done)})",
          flush=True)
    for k, job in enumerate(todo):
        row = one_run(*job)
        append_ledger(row)
        print(f"[{k + 1}/{len(todo)}] {job[1]} a={job[2]:g} Te={job[3]:g} "
              f"d={job[4]:g} ns={job[5]} r{job[6]}: "
              f"{'SW' if row['switched'] else '--'}", flush=True)
    print(f"stage {stage} complete", flush=True)


if __name__ == "__main__":
    main()
