"""Mechanism analysis over Phase-2 run logs (REVISION_PLAN_v2 2.2;
collaborator comment 4).

For every phase-2 LAMMPS log matching the given glob (default: the tau-stage
runs), parse the m_z(t) traces and quantify:
  - transient ferromagnetic-like (same-sign) intervals: count, longest
    duration, peak simultaneous amplitude min(|mFe|,|mGd|) within them
  - zero-crossing times of each sublattice (Fe first? by how much)
  - final state (switched or not)

Outputs phase2_mechanism.csv (one row per run) and a summary print, plus a
zoom figure of the best same-sign interval among switched runs (candidate
inset for the paper).

Usage: python phase2_mechanism.py ['p2_tau_*'] -- runs offline on stored logs.
"""
import csv
import re
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import gdfeco_switching as gfc

HERE = Path(__file__).resolve().parent
DT = gfc.DT
EPS = 0.05   # amplitude threshold for a "real" same-sign interval


def parse_log(path):
    rows, on = [], False
    for line in path.read_text(errors="replace").splitlines():
        if re.match(r"\s*Step\s+v_magz_fe\s+v_magz_gd", line):
            on = True
            continue
        if on:
            p = line.split()
            if len(p) == 3 and re.match(r"^-?\d+$", p[0]):
                rows.append((int(p[0]), float(p[1]), float(p[2])))
            elif p and p[0] == "Loop":
                on = False
    return np.array(rows) if rows else None


def analyze(d):
    t = d[:, 0] * DT
    fe, gd = d[:, 1], d[:, 2]
    same = (np.sign(fe) == np.sign(gd)) & (np.abs(fe) > EPS) & (np.abs(gd) > EPS)
    # contiguous intervals
    best = dict(n=0, dur=0.0, amp=0.0, t0=np.nan, t1=np.nan)
    i = 0
    while i < len(same):
        if same[i]:
            j = i
            while j + 1 < len(same) and same[j + 1]:
                j += 1
            dur = t[j] - t[i]
            amp = float(np.min(np.minimum(np.abs(fe[i:j + 1]), np.abs(gd[i:j + 1]))))
            best["n"] += 1
            if dur > best["dur"]:
                best.update(dur=dur, amp=amp, t0=t[i], t1=t[j])
            i = j + 1
        else:
            i += 1

    def first_cross(m):
        s0 = np.sign(m[0])
        idx = np.where(np.sign(m) == -s0)[0]
        return t[idx[0]] if len(idx) else np.nan

    switched = (fe[-1] * fe[0] < 0) and abs(fe[-1]) > 0.2 and \
               (gd[-1] * gd[0] < 0) and abs(gd[-1]) > 0.2
    return dict(switched=int(switched), n_ffi=best["n"], ffi_dur_ps=best["dur"],
                ffi_amp=best["amp"], ffi_t0=best["t0"],
                t_cross_fe=first_cross(fe), t_cross_gd=first_cross(gd))


def main():
    pattern = sys.argv[1] if len(sys.argv) > 1 else "p2_tau_*"
    logs = sorted(gfc.RUN_DIR.glob(f"gdfeco_{pattern}.log"))
    print(f"{len(logs)} logs matched gdfeco_{pattern}.log", flush=True)
    out = []
    best_zoom = None
    for lg in logs:
        d = parse_log(lg)
        if d is None:
            continue
        r = analyze(d)
        r["run"] = lg.stem
        out.append(r)
        if r["switched"] and r["ffi_dur_ps"] > (best_zoom[0]["ffi_dur_ps"]
                                                if best_zoom else -1):
            best_zoom = (r, d)
    cols = ["run", "switched", "n_ffi", "ffi_dur_ps", "ffi_amp", "ffi_t0",
            "t_cross_fe", "t_cross_gd"]
    with open(HERE / "phase2_mechanism.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows({c: r.get(c) for c in cols} for r in out)

    sw = [r for r in out if r["switched"]]
    if sw:
        durs = [r["ffi_dur_ps"] for r in sw]
        fe_first = [r for r in sw if r["t_cross_fe"] < r["t_cross_gd"]]
        print(f"switched runs: {len(sw)}/{len(out)}")
        print(f"  same-sign interval (>|{EPS}|): present in "
              f"{sum(1 for x in durs if x > 0)}/{len(sw)}, "
              f"median dur {np.median(durs):.3f} ps, max {max(durs):.3f} ps")
        print(f"  Fe crosses zero first in {len(fe_first)}/{len(sw)}")
    if best_zoom:
        r, d = best_zoom
        t = d[:, 0] * DT
        fig, ax = plt.subplots(figsize=(7.5, 5))
        ax.plot(t, d[:, 1], label="Fe", color="tab:orange", lw=2)
        ax.plot(t, d[:, 2], label="Gd", color="tab:purple", lw=2)
        ax.axvspan(r["ffi_t0"], r["ffi_t0"] + r["ffi_dur_ps"], color="gold",
                   alpha=0.3, label="same-sign interval")
        ax.axhline(0, color="0.7", lw=0.8)
        ax.set_xlabel("time (ps)")
        ax.set_ylabel(r"$m_z$")
        ax.set_title(f"{r['run']}: transient same-sign interval "
                     f"{r['ffi_dur_ps']*1000:.0f} fs, amp {r['ffi_amp']:.2f}")
        ax.legend()
        fig.tight_layout()
        fig.savefig(HERE / "phase2_mechanism_zoom.png", dpi=200)
        print("saved phase2_mechanism_zoom.png")


if __name__ == "__main__":
    main()
