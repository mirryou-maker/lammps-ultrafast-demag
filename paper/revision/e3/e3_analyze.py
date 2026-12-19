"""Analyse the E3 absorbed-energy scan (2TM source-term pulse, live lattice).

Inputs (copied from iREMB): results/e3_ledger_w*.csv, results/runs/<label>/
{magz.csv, mnorm.txt, te_t.csv, tl.txt}.  Pulse starts at step 35000 (t=7 ps);
times below are measured from the pulse start.

Per run:
  sw_prod : production criterion (both sublattice m_z reversed, |m_z| > 0.2 at 20 ps)
  sw_sign : both sublattice m_z reversed in sign, averaged over the last 2 ps,
            with no sign change of m_z,Fe in that window (needed because the closed
            box has no heat sink, so at high E_abs the lattice ends near T_C and
            |m_z| < 0.2 even when the order parameter has reversed)
  fm_ps   : total time during which m_z,Fe and m_z,Gd share a sign with both
            |m_z| > 0.02 (transient ferromagnetic-like state)
  t_fe0   : first zero crossing of m_z,Fe
  mnorm_fe/gd_end : sublattice |m| (norm) averaged over the last 2 ps
Writes results/e3_runs.csv, results/e3_cells.csv, results/e3_summary.txt.

`python e3_analyze.py c30` analyses instead the repeat with the exchange cutoff at 3.0 A
(campaign E3c of ../longtail/lt_scans.py, same seeds): ledgers ../longtail/results/e3c_ledger_w*.csv,
runs ../longtail/runs_scans/E3c/<label>/, outputs results/e3c_runs.csv, e3c_cells.csv, e3c_summary.txt.
"""
import csv
import glob
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
STEP0, DT = 35000, 0.0002
LAST = 2.0
FM_EPS = 0.02
C30 = len(sys.argv) > 1 and sys.argv[1] == "c30"
LT = HERE.parent / "longtail"
LEDGERS = str(LT / "results" / "e3c_ledger_w*.csv") if C30 else str(RES / "e3_ledger_w*.csv")
RUNS = LT / "runs_scans" / "E3c" if C30 else RES / "runs"
PRE = "e3c" if C30 else "e3"
CUT = "3.0" if C30 else "3.4"


def wilson(k, n, z=1.959964):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def read_cols(path, skip_hash=True):
    out = []
    for line in Path(path).read_text().splitlines():
        if not line.strip() or line[0] == "#" or line[0].isalpha():
            continue
        out.append([float(x) for x in line.replace(",", " ").split()])
    return out


rows = [r for f in sorted(glob.glob(LEDGERS))
        for r in csv.DictReader(open(f, newline=""))]
runs = []
for r in rows:
    label = f"e3_{r['tset']}_E{float(r['e_abs']):g}_eta{float(r['eta']):g}_B{r['bulk']}_r{r['rep']}"
    d = RUNS / label
    mz = [(int(s), fe, gd) for s, fe, gd in read_cols(d / "magz.csv")]
    t = [(s - STEP0) * DT for s, _, _ in mz]
    tend = t[-1]
    last = [(fe, gd) for (s, fe, gd), tt in zip(mz, t) if tt >= tend - LAST]
    fe_l = sum(a for a, _ in last) / len(last)
    gd_l = sum(b for _, b in last) / len(last)
    fe0, gd0 = mz[0][1], mz[0][2]
    stable = all(a * fe_l > 0 for a, _ in last)
    sw_sign = int(fe_l * fe0 < 0 and gd_l * gd0 < 0 and stable)
    fm = 0.0
    for i in range(1, len(mz)):
        _, fe, gd = mz[i]
        if fe * gd > 0 and abs(fe) > FM_EPS and abs(gd) > FM_EPS:
            fm += t[i] - t[i - 1]
    t_fe0 = next((tt for (s, fe, gd), tt in zip(mz, t) if fe * fe0 < 0), float("nan"))
    mn = [(s, a, b) for s, a, b in read_cols(d / "mnorm.txt") if (s - STEP0) * DT >= tend - LAST]
    te = read_cols(d / "te_t.csv")
    runs.append(dict(tset=r["tset"], e_abs=float(r["e_abs"]), rep=int(r["rep"]),
                     sw_prod=int(r["switched"]), sw_sign=sw_sign,
                     mzfe_end=round(fe_l, 4), mzgd_end=round(gd_l, 4),
                     mnorm_fe_end=round(sum(a for _, a, _ in mn) / len(mn), 4),
                     mnorm_gd_end=round(sum(b for _, _, b in mn) / len(mn), 4),
                     fm_ps=round(fm, 3), t_fe0=round(t_fe0, 3),
                     te_peak=float(r["te_peak"]), t_te_peak=round((max(te, key=lambda x: x[1])[0] - STEP0) * DT, 3),
                     tl_final=float(r["tl_final"])))

runs.sort(key=lambda x: (x["tset"], x["e_abs"], x["rep"]))
with open(RES / f"{PRE}_runs.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(runs[0].keys()))
    w.writeheader()
    w.writerows(runs)

cells = []
out = [f"{PRE.upper()}: exchange cutoff {CUT} A; 2TM source-term pulse, live lattice (model Morse, eta=0), set R, alpha 0.01, N=8788, "
       "uniform heating, no heat sink; 8 reps/cell; t measured from pulse start, 20 ps pulse stage",
       "tset  E_abs   P_prod [95% CI]        P_sign [95% CI]        Te_pk  Tl_end  "
       "|m|Fe_end |m|Gd_end  FM>0 runs  FM_ps(mean of FM runs)  t_Fe0(mean)"]
for key in sorted({(x["tset"], x["e_abs"]) for x in runs}):
    v = [x for x in runs if (x["tset"], x["e_abs"]) == key]
    n = len(v)
    kp = sum(x["sw_prod"] for x in v)
    ks = sum(x["sw_sign"] for x in v)
    fmr = [x["fm_ps"] for x in v if x["fm_ps"] > 0]
    tz = [x["t_fe0"] for x in v if not math.isnan(x["t_fe0"])]
    c = dict(tset=key[0], e_abs=key[1], n=n, k_prod=kp, P_prod=kp / n,
             P_prod_lo=wilson(kp, n)[0], P_prod_hi=wilson(kp, n)[1],
             k_sign=ks, P_sign=ks / n, P_sign_lo=wilson(ks, n)[0], P_sign_hi=wilson(ks, n)[1],
             te_peak=sum(x["te_peak"] for x in v) / n, tl_final=sum(x["tl_final"] for x in v) / n,
             mnorm_fe_end=sum(x["mnorm_fe_end"] for x in v) / n,
             mnorm_gd_end=sum(x["mnorm_gd_end"] for x in v) / n,
             n_fm=len(fmr), fm_ps_mean=(sum(fmr) / len(fmr)) if fmr else 0.0,
             t_fe0_mean=(sum(tz) / len(tz)) if tz else float("nan"))
    cells.append(c)
    out.append(f"{key[0]:4s}  {key[1]:.0e}  {kp}/{n} [{c['P_prod_lo']:.2f},{c['P_prod_hi']:.2f}]   "
               f"{ks}/{n} [{c['P_sign_lo']:.2f},{c['P_sign_hi']:.2f}]   {c['te_peak']:5.0f}  {c['tl_final']:5.0f}   "
               f"{c['mnorm_fe_end']:.3f}     {c['mnorm_gd_end']:.3f}     {len(fmr)}/{n}        "
               f"{c['fm_ps_mean']:.2f}                  {c['t_fe0_mean']:.2f}")
with open(RES / f"{PRE}_cells.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(cells[0].keys()))
    w.writeheader()
    w.writerows(cells)
txt = "\n".join(out)
print(txt)
(RES / f"{PRE}_summary.txt").write_text(txt + "\n", encoding="utf-8")
