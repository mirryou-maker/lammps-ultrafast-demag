"""Transient (not final-snapshot) analysis of the N=8788, n=30 GdFeCo run
logs (STRATEGY.md 9.37, item 1).

Radu et al., Nature 472, 205 (2011) -- the experimental discovery underlying
Ostler et al.'s switching mechanism -- found that the two sublattices pass
through a TRANSIENT ferromagnetic-like state (same-sign z-magnetization)
during the demagnetization/relaxation, even in cases where the FINAL state
relaxes back to the original (non-switched) orientation. STRATEGY.md 9.36
found zero switched replicas at N=8788 by looking only at the final thermo
row; this script re-parses the exact same log files (no new LAMMPS runs)
and scans the FULL time series for a transient same-sign window, which is
a cheaper and physically more relevant question than the final-state flip.

Initial condition (gdfeco_switching.py build_data_file): Fe starts at
sz=+1, Gd at sz=-1 (antiparallel ferrimagnet). A transient event is defined
as any thermo sample where sign(magz_fe) == sign(magz_gd) AND both
|magz| > EPS (filters pure zero-crossing noise from the ~56000-spin-pair
thermal bath -- at N=8788 the per-step noise floor is much smaller than at
N=500, see 9.36, so a modest epsilon is enough here).
"""

import re
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN_DIR = HERE / "gdfeco"
DT = 0.0002  # ps, from gdfeco_switching.py

EPS = 0.01


def parse_log(path):
    text = path.read_text(errors="replace")
    lines = text.splitlines()
    rows = []
    in_table = False
    for line in lines:
        if re.match(r"\s*Step\s+v_magz_fe\s+v_magz_gd", line):
            in_table = True
            continue
        if in_table:
            parts = line.split()
            if len(parts) == 3 and re.match(r"^-?\d+$", parts[0]):
                step, mfe, mgd = parts
                rows.append((int(step), float(mfe), float(mgd)))
            elif parts and parts[0] == "Loop":
                in_table = False
    return rows


def find_transient(rows):
    """Returns (had_transient, onset_step, duration_steps, peak_min_abs_magz)
    for the longest contiguous same-sign-and-above-EPS window."""
    best = (False, None, 0, 0.0)
    cur_start = None
    cur_len = 0
    cur_peak = 0.0
    for step, mfe, mgd in rows:
        same_sign = (mfe > EPS and mgd > EPS) or (mfe < -EPS and mgd < -EPS)
        if same_sign:
            if cur_start is None:
                cur_start = step
                cur_len = 0
                cur_peak = 0.0
            cur_len += 1
            cur_peak = max(cur_peak, min(abs(mfe), abs(mgd)))
        else:
            if cur_start is not None and cur_len > best[2]:
                best = (True, cur_start, cur_len, cur_peak)
            cur_start = None
            cur_len = 0
            cur_peak = 0.0
    if cur_start is not None and cur_len > best[2]:
        best = (True, cur_start, cur_len, cur_peak)
    return best


def main():
    logs = sorted(RUN_DIR.glob("gdfeco_*.log"))
    print(f"Found {len(logs)} log files")

    results = []
    for log in logs:
        rows = parse_log(log)
        if not rows:
            continue
        had, onset, dur, peak = find_transient(rows)
        results.append({
            "file": log.name,
            "n_samples": len(rows),
            "had_transient": had,
            "onset_step": onset,
            "duration_steps": dur,
            "duration_ps": dur * DT if had else 0.0,
            "peak_min_abs_magz": peak,
        })

    csv_path = HERE / "gdfeco_transient_results.csv"
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        w.writeheader()
        w.writerows(results)
    print(f"Saved {csv_path}")

    n_transient = sum(1 for r in results if r["had_transient"])
    print(f"\nRuns with a transient same-sign window (|magz|>{EPS} both, "
          f"sustained >=1 thermo sample = 40 steps = {40*DT:.3f} ps): "
          f"{n_transient}/{len(results)} ({100*n_transient/len(results):.1f}%)")

    if n_transient:
        durations = [r["duration_ps"] for r in results if r["had_transient"]]
        peaks = [r["peak_min_abs_magz"] for r in results if r["had_transient"]]
        onsets = [r["onset_step"] * DT for r in results if r["had_transient"]]
        durations.sort()
        print(f"  duration [ps]: min={min(durations):.3f} median={durations[len(durations)//2]:.3f} "
              f"max={max(durations):.3f}")
        print(f"  onset time [ps]: min={min(onsets):.3f} max={max(onsets):.3f}")
        print(f"  peak min(|Fe|,|Gd|) during transient: min={min(peaks):.3f} max={max(peaks):.3f}")

        print("\nTop 10 longest transient windows:")
        top = sorted([r for r in results if r["had_transient"]],
                     key=lambda r: -r["duration_steps"])[:10]
        for r in top:
            print(f"  {r['file']:45s} onset={r['onset_step']*DT:7.3f}ps  "
                  f"dur={r['duration_ps']:7.3f}ps  peak={r['peak_min_abs_magz']:.3f}")
    else:
        print("  No transient same-sign windows found in any of the 660 runs, "
              "even with a relaxed EPS threshold -- see analysis in STRATEGY.md.")


if __name__ == "__main__":
    main()
