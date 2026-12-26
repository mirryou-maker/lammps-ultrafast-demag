"""GdFeCo all-optical switching at the manuscript's headline condition.

One realization with the production settings of the JMMM manuscript:
- set R parameters, with the FDT-consistent moment correction on (`mu_fdt`, `moment/scale/spin`, mu_ref = 1.92);
- frozen lattice, N = 8788 atoms, x_Gd = 0.25, alpha_t = 0.01;
- 300 K preparation: 5 ps at alpha = 0.1, then 2 ps at alpha_t;
- step pulse T_e0 = 1100 K with cooling-duration multiplier d = 6;
- 20 ps after the pulse start.

The input is built by the same code that produced the manuscript runs
(paper/revision/longtail/lt_eq.py, campaign PD).

Usage (LMP_EXE = LAMMPS built with this repository's fixes, see README):
  python run_headline.py                 # rep 0, about 40 min on one core
  python run_headline.py --rep 2         # another manuscript seed (reps 0-19)
  python run_headline.py --quick         # smoke test of the build (d = 1, 1.6 ps), about 2-3 min
  python run_headline.py --dry-run       # only write the LAMMPS input (out/<label>/in.lt)

Expected result for rep 0 (manuscript run ledger, results/r8_ledger_*.csv): switched by the sign
criterion, last-2-ps averages m_z,Fe = -0.660, m_z,Gd = +0.477. Runs on another machine or build
are not bit-identical (Supplementary S5/S6), so a single run can differ.
At this condition the manuscript reports P = 17/20 switched (sign criterion).
"""
import argparse
import csv
import glob
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LONGTAIL = HERE.parents[1] / "paper" / "revision" / "longtail"
sys.path.insert(0, str(LONGTAIL))
os.environ.setdefault("PYTHONHASHSEED", "0")

import lt_eq  # noqa: E402  (also imports paper/gdfeco_switching.py, which checks LMP_EXE)

TE, D = 1100.0, 6.0


def manuscript_row(rep):
    for f in glob.glob(str(LONGTAIL / "results" / "r8_ledger_w*.csv")):
        for r in csv.DictReader(open(f, newline="")):
            if r["peak_Te"] == "1100" and r["dmult"] == "6" and r["rep"] == str(rep):
                return r
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rep", type=int, default=0, help="manuscript replica 0-19 (sets the seed)")
    ap.add_argument("--quick", action="store_true", help="smoke test: d = 1, 1.0 ps after a 0.6 ps preparation (checks the build, not the physics)")
    ap.add_argument("--dry-run", action="store_true", help="write the input only")
    a = ap.parse_args()

    ref = manuscript_row(a.rep)
    if ref is None:
        sys.exit(f"rep {a.rep}: no manuscript seed found in {LONGTAIL / 'results'}")
    # the step pulse at d = 6 lasts 2.4 ps, longer than the 1 ps smoke test, hence d = 1 there
    j = lt_eq.job(campaign="PD", te=TE, d=1.0 if a.quick else D, rep=a.rep, seed=int(ref["seed"]))
    times = dict(t_total=1.0, t_eq=0.4, t_settle=0.2) if a.quick else {}
    out = HERE / "out"
    if a.dry_run:
        s, _, _ = lt_eq.build(j, **times)
        rdir = out / lt_eq.label_of(j)
        rdir.mkdir(parents=True, exist_ok=True)
        (rdir / "in.lt").write_text(s)
        lt_eq.gfc.build_data_file(rdir / "alloy.data", seed=j["seed"] + 7)
        print(f"wrote {rdir / 'in.lt'} and alloy.data (run: cd {rdir} && $LMP_EXE -in in.lt)")
        return
    ledger = out / "headline_ledger.csv"
    out.mkdir(exist_ok=True)
    lt_eq.one(j, str(ledger), rundir=str(out), **times)
    row = list(csv.DictReader(open(ledger, newline="")))[-1]
    print(f"\nthis run : switched(sign)={row['sw_sign_last2']}  m_z,Fe={row['fe_last2']}  m_z,Gd={row['gd_last2']}")
    if not a.quick:
        print(f"manuscript: switched(sign)={ref['sw_sign_last2']}  m_z,Fe={ref['fe_last2']}  m_z,Gd={ref['gd_last2']}")
    print(f"time series: {out / lt_eq.label_of(j) / 'magz_all.csv'} (steps of 0.2 fs; pulse starts after the preparation)")


if __name__ == "__main__":
    main()
