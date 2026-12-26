"""Transient same-sign (ferromagnetic-like) interval: 300 K start (R8 = EQ PD runs) vs T = 0 start
(campaign A, same seeds), at the five R8 cells. Written after the EQ results (not pre-stated).

Two definitions already in use in this project:
  def05 : longest contiguous interval with sign(m_Fe) = sign(m_Gd) and both |m_z| > 0.05
          (v2_final_analysis.py; the headline statistic of the submitted manuscript), counted if > 1 sample
  def02 : total time with sign(m_Fe) = sign(m_Gd) and both |m_z| > 0.02 (e3/e3_analyze.py, E3/E3c)
Also: depth = max over same-sign samples of min(|m_Fe|, |m_Gd|) (no threshold).
Inputs: runs_r8_local/runs_r8/r8_eq_T*_d*_r*/magz_all.csv (pulse starts at step 35000),
        runs/ltA_frozen_T*_d*_r*/magz.csv (pulse starts at step 0); ledgers for the sign outcome.
Output: results/eq_fm_compare.txt
"""
import csv
import glob
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
DT = 0.0002
CELLS = [(800, 5), (800, 6), (1100, 3), (1100, 6), (2600, 7)]


def read(path, n0):
    seen, t, fe, gd = set(), [], [], []
    for r in csv.DictReader(open(path, newline="")):
        s = int(r["step"])
        if s < n0 or s in seen:
            continue
        seen.add(s)
        t.append((s - n0) * DT); fe.append(float(r["mz_fe"])); gd.append(float(r["mz_gd"]))
    o = np.argsort(t)
    return np.array(t)[o], np.array(fe)[o], np.array(gd)[o]


def metrics(t, fe, gd):
    same = np.sign(fe) == np.sign(gd)
    a = same & (np.abs(fe) > 0.05) & (np.abs(gd) > 0.05)
    idx = np.where(a)[0]
    d05 = 0.0
    if idx.size:
        run = max(np.split(idx, np.where(np.diff(idx) > 1)[0] + 1), key=len)
        d05 = t[run[-1]] - t[run[0]]
    b = same & (np.abs(fe) > 0.02) & (np.abs(gd) > 0.02)
    d02 = b.sum() * (t[1] - t[0])
    depth = float(np.max(np.minimum(np.abs(fe), np.abs(gd))[same])) if same.any() else 0.0
    return d05, d02, depth


def ledger(pattern, key):
    out = {}
    for f in glob.glob(str(RES / pattern)):
        for r in csv.DictReader(open(f, newline="")):
            k = key(r)
            if k:
                out[k] = r
    return out


eq_led = ledger("r8_ledger_w*.csv", lambda r: (int(float(r["peak_Te"])), int(float(r["dmult"])), int(r["rep"])))
a_led = {}
for r in csv.DictReader(open(RES / "lt_merged.csv", newline="")):
    if r["campaign"] == "A":
        a_led[(int(float(r["peak_Te"])), int(float(r["dmult"])), int(r["rep"]))] = r

L = [__doc__.strip().splitlines()[0], ""]
for te, d in CELLS:
    for name, led, path, n0 in [("T=0 ", a_led, "runs/ltA_frozen_T{te}_d{d}_r{r}/magz.csv", 0),
                                ("300K", eq_led, "runs_r8_local/runs_r8/r8_eq_T{te}_d{d}_r{r}/magz_all.csv", 35000)]:
        rows = []
        for rep in range(20):
            f = HERE / path.format(te=te, d=d, r=rep)
            t, fe, gd = read(f, n0)
            sw = int(led[(te, d, rep)]["sw_sign_last2"])
            rows.append((sw,) + metrics(t, fe, gd))
        sw = [r for r in rows if r[0]]
        f05 = sum(1 for r in sw if r[1] > 0.008)
        f02 = sum(1 for r in sw if r[2] > 0.008)
        med = lambda v: f"{np.median(v):.2f}" if v else "-"
        L.append(f"{te:5d} K d{d} {name}: sign-switched {len(sw):2d}/20 | def05 {f05:2d}/{len(sw):2d} "
                 f"(median {med([r[1] for r in sw if r[1] > 0.008])} ps) | def02 {f02:2d}/{len(sw):2d} "
                 f"(median {med([r[2] for r in sw if r[2] > 0.008])} ps) | depth median {med([r[3] for r in sw])}")
    L.append("")
(RES / "eq_fm_compare.txt").write_text("\n".join(L) + "\n")
print("\n".join(L))
