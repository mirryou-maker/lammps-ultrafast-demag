"""Analyse the E2 campaign (frozen vs moving lattice, e2_campaign.py ledgers in results/).

main: per (T_e0, d) cell, P(switch) for each arm (frozen, live eta=0/3/6) with
      Wilson 95% CI; exact two-sided McNemar test of every live arm against the
      frozen arm on paired outcomes (same alloy + seeds per rep); pooled paired
      Delta P with a Wald CI; d_c(T_e0) per arm (smallest d with P >= 0.5 on the
      d grid {4,5,6}); mean final lattice temperature.
sens: P for the bulk-modulus / gamma_p variants at T_e0=1100 K, d=5, eta=3,
      against the main-grid eta=3 arm of the same cell and reps.
Writes results/e2_merged.csv, e2_cells.csv and e2_summary.txt.
"""
import csv
import glob
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
Z = 1.959964


def wilson(k, n, z=Z):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def paired_dp(pairs):
    """pairs: list of (x_ref, x_test) 0/1. Returns dP, lo, hi, b(ref-only), c(test-only)."""
    n = len(pairs)
    b = sum(1 for r, t in pairs if r and not t)
    c = sum(1 for r, t in pairs if t and not r)
    dp = (c - b) / n
    var = ((b + c) / n - dp * dp) / n
    h = Z * math.sqrt(max(var, 0.0))
    return dp, dp - h, dp + h, b, c


rows = []
for f in sorted(glob.glob(str(RES / "e2_ledger_w*.csv"))):
    with open(f, newline="") as fh:
        rows += list(csv.DictReader(fh))
rows.sort(key=lambda r: (r["arm"], r["eta"], r["bulk"], r["gp"], float(r["peak_Te"]),
                         float(r["dmult"]), int(r["rep"])))
with open(RES / "e2_merged.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)


def arm_of(r):
    return "frozen" if r["arm"] == "frozen" else f"live_eta{r['eta']}"


main = [r for r in rows if r["arm"] == "frozen" or (r["bulk"] == "100" and r["gp"] == "20")]
sens = [r for r in rows if r["arm"] == "live" and (r["bulk"] != "100" or r["gp"] != "20")]

# outcome[(arm, te, d)][rep] = switched
out = defaultdict(dict)
tl = defaultdict(list)
seeds = defaultdict(dict)
for r in main:
    k = (arm_of(r), float(r["peak_Te"]), float(r["dmult"]))
    out[k][int(r["rep"])] = int(r["switched"])
    seeds[k][int(r["rep"])] = r["seed"]
    if r["tl_final"]:
        tl[k].append(float(r["tl_final"]))

ARMS = ["frozen", "live_eta0", "live_eta3", "live_eta6"]
TES = sorted({k[1] for k in out})
DS = sorted({k[2] for k in out})

lines = ["E2: frozen vs moving lattice (main grid: alpha=0.01, R set, nside=13, 20 paired reps/cell)", ""]
# seed pairing check
bad = 0
for te in TES:
    for d in DS:
        for rep in seeds[("frozen", te, d)]:
            s = {seeds[(a, te, d)].get(rep) for a in ARMS}
            bad += len(s) != 1
lines.append(f"seed pairing check: {bad} (cell, rep) with non-identical seeds across arms")
lines.append("")

cells = []
hdr = f"{'Te0':>6} {'d':>4} | " + " | ".join(f"{a:>22}" for a in ARMS) + " | McNemar p (vs frozen) eta0/eta3/eta6"
lines += ["P(switch) [Wilson 95% CI], n=20 per arm", hdr]
for te in TES:
    for d in DS:
        parts, ps = [], []
        for a in ARMS:
            o = out[(a, te, d)]
            n, k = len(o), sum(o.values())
            lo, hi = wilson(k, n)
            parts.append(f"{k/n:.2f} [{lo:.2f},{hi:.2f}] n={n:2d}")
            row = dict(arm=a, peak_Te=f"{te:g}", d=f"{d:g}", n=n, k=k, P=f"{k/n:.3f}",
                       lo=f"{lo:.3f}", hi=f"{hi:.3f}",
                       tl_final_mean=f"{sum(tl[(a, te, d)])/len(tl[(a, te, d)]):.1f}" if tl[(a, te, d)] else "")
            if a != "frozen":
                reps = sorted(set(out[("frozen", te, d)]) & set(o))
                dp, dlo, dhi, b, c = paired_dp([(out[("frozen", te, d)][i], o[i]) for i in reps])
                p = mcnemar_exact(b, c)
                ps.append(f"{p:.2f}")
                row.update(frozen_only=b, live_only=c, mcnemar_p=f"{p:.4f}")
            cells.append(row)
        lines.append(f"{te:6g} {d:4g} | " + " | ".join(parts) + " | " + "/".join(ps))
lines.append("")

with open(RES / "e2_cells.csv", "w", newline="") as fh:
    fn = ["arm", "peak_Te", "d", "n", "k", "P", "lo", "hi", "frozen_only", "live_only", "mcnemar_p",
          "tl_final_mean"]
    w = csv.DictWriter(fh, fieldnames=fn)
    w.writeheader()
    w.writerows(cells)

# pooled paired comparison per live arm (all 15 cells)
lines.append("Pooled paired comparison vs frozen (all cells, 300 pairs per arm)")
for a in ARMS[1:]:
    pairs = []
    for te in TES:
        for d in DS:
            f, o = out[("frozen", te, d)], out[(a, te, d)]
            pairs += [(f[i], o[i]) for i in sorted(set(f) & set(o))]
    dp, lo, hi, b, c = paired_dp(pairs)
    lines.append(f"  {a:10s}: n={len(pairs)} frozen-only={b:3d} live-only={c:3d} "
                 f"dP={dp:+.3f} [{lo:+.3f},{hi:+.3f}] McNemar p={mcnemar_exact(b, c):.3g}")
lines.append("")

# per-cell max |dP| and count of cells where Wilson CIs do not overlap
lines.append("Cells with McNemar p < 0.05 (uncorrected; 45 tests):")
sig = [c for c in cells if c.get("mcnemar_p") and float(c["mcnemar_p"]) < 0.05]
for c in sig:
    lines.append(f"  {c['arm']} Te0={c['peak_Te']} d={c['d']}: P={c['P']} "
                 f"(frozen-only {c['frozen_only']}, live-only {c['live_only']}, p={c['mcnemar_p']})")
if not sig:
    lines.append("  none")
lines.append(f"  Bonferroni threshold 0.05/45 = {0.05/45:.4f}")
lines.append("")

# d_c per arm
lines.append("d_c(Te0) = smallest d in {4,5,6} with P >= 0.5 (\">6\" if none)")
lines.append(f"{'Te0':>6} | " + " | ".join(f"{a:>10}" for a in ARMS))
for te in TES:
    dc = []
    for a in ARMS:
        v = next((d for d in DS if sum(out[(a, te, d)].values()) / len(out[(a, te, d)]) >= 0.5), None)
        dc.append(f"{v:g}" if v is not None else ">6")
    lines.append(f"{te:6g} | " + " | ".join(f"{x:>10}" for x in dc))
lines.append("")

# lattice temperature
lines.append("Mean final lattice temperature T_l (K), live arms")
lines.append(f"{'Te0':>6} {'d':>4} | " + " | ".join(f"{a:>10}" for a in ARMS[1:]))
for te in TES:
    for d in DS:
        lines.append(f"{te:6g} {d:4g} | " + " | ".join(
            f"{sum(tl[(a, te, d)])/len(tl[(a, te, d)]):10.1f}" if tl[(a, te, d)] else f"{'':>10}"
            for a in ARMS[1:]))
lines.append("")

# sensitivity
lines.append(f"Sensitivity (T_e0=1100 K, d=5, eta=3): {len(sens)} runs present")
ref = out[("live_eta3", 1100.0, 5.0)]
groups = defaultdict(dict)
for r in sens:
    groups[(r["bulk"], r["gp"])][int(r["rep"])] = int(r["switched"])
for (bulk, gp), o in sorted(groups.items()):
    n, k = len(o), sum(o.values())
    lo, hi = wilson(k, n)
    reps = sorted(set(ref) & set(o))
    dp, dlo, dhi, b, c = paired_dp([(ref[i], o[i]) for i in reps]) if reps else (0, 0, 0, 0, 0)
    lines.append(f"  B={bulk:>3} GPa gp={gp:>3}: P={k/n:.2f} [{lo:.2f},{hi:.2f}] n={n} | vs reference "
                 f"(B=100, gp=20) P={sum(ref[i] for i in reps)/max(len(reps),1):.2f}: "
                 f"McNemar p={mcnemar_exact(b, c):.2f}")
if not groups:
    lines.append("  (not yet run)")

txt = "\n".join(lines) + "\n"
(RES / "e2_summary.txt").write_text(txt, encoding="utf-8")
print(txt)
