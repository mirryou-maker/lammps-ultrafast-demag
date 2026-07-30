"""Plot switching probability vs cooling-duration multiplier d for the
extd (+ extd_fine, if present) stages at literature alpha=0.01."""
import csv
import math
import collections
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
plt.rcParams.update({"font.size": 15, "axes.labelsize": 16, "axes.titlesize": 15})


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0, 0.0
    p = k / n
    dd = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return p, (c - h) / dd, (c + h) / dd


def load_rows():
    rows, seen = [], set()
    for i in range(4):
        f = HERE / f"phase2_ledger_w{i}.csv"
        if not f.exists():
            continue
        for r in csv.DictReader(open(f)):
            k = (r["stage"], r["set"], r["alpha"], r["peak_Te"], r["dmult"],
                r["nside"], r["rep"])
            if k not in seen:
                seen.add(k)
                rows.append(r)
    return rows


def main():
    rows = load_rows()
    rows = [r for r in rows if r["stage"] in ("extd", "extd_fine")
           and abs(float(r["alpha"]) - 0.01) < 1e-6]
    combos = sorted(set((r["set"], r["peak_Te"]) for r in rows),
                    key=lambda x: (x[0], float(x[1])))

    fig, ax = plt.subplots(figsize=(9, 6.5))
    colors = plt.cm.tab10.colors
    for i, (sname, te) in enumerate(combos):
        sub = [r for r in rows if r["set"] == sname and r["peak_Te"] == te]
        agg = collections.defaultdict(lambda: [0, 0])
        for r in sub:
            agg[float(r["dmult"])][0] += int(r["switched"])
            agg[float(r["dmult"])][1] += 1
        ds = sorted(agg)
        ps, lo, hi = [], [], []
        for d in ds:
            k, n = agg[d]
            p, l, h = wilson(k, n)
            ps.append(p); lo.append(max(0.0, p - l)); hi.append(max(0.0, h - p))
        ax.errorbar(ds, ps, yerr=[lo, hi], marker="o", ms=7, capsize=4,
                    lw=2, color=colors[i % 10],
                    label=f"set {sname}, $T_e^0$={te}K")

    ax.set_xlabel("cooling duration multiplier $d$")
    ax.set_ylabel("switching probability")
    ax.set_ylim(-0.03, 1.05)
    ax.set_title(r"Switching recovery at literature $\alpha_t$=0.01"
                 "\nvs. extended cooling duration")
    ax.legend(fontsize=11, loc="upper left")
    ax.axhline(0, color="0.85", lw=0.8, zorder=0)
    fig.tight_layout()
    fig.savefig(HERE / "fig_extd_alpha001_recovery.png", dpi=200)
    print("saved fig_extd_alpha001_recovery.png")


if __name__ == "__main__":
    main()
