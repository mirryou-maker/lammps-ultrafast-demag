"""E1 analysis: parse fix ave/chunk profiles -> space-time maps of local
|m|(x,t), v_x(x,t), strain eps_xx = d u_x/dx, lattice T(x,t); compare arms."""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

KB = 8.617333262e-5
COARSE = 4          # 4 lattice constants = 1.15 nm


def load(prof, dt_out=0.05):
    blocks, cur, t = [], None, []
    for line in open(prof):
        if line.startswith("#"):
            continue
        p = line.split()
        if len(p) == 3:
            if cur is not None:
                blocks.append(np.array(cur))
            cur = []
            t.append(int(p[0]))
        else:
            cur.append([float(v) for v in p])
    blocks.append(np.array(cur))
    B = np.stack(blocks)                 # (nt, nbin, 9)
    x = B[0, :, 1]
    n = B[:, :, 2]
    occ = n.mean(0) > 0.5
    # coarse-grain COARSE adjacent bins (count-weighted): single-lattice-constant
    # bins flicker as atoms vibrate across bin edges, which ruins d u/dx
    B, n, x, occ = B[:, occ], n[:, occ], x[occ], None
    nb = (B.shape[1] // COARSE) * COARSE
    w = n[:, :nb].reshape(len(t), -1, COARSE)
    def cg(col):
        v = B[:, :nb, col].reshape(len(t), -1, COARSE)
        return (v * w).sum(2) / np.maximum(w.sum(2), 1e-12)
    xc = x[:nb].reshape(-1, COARSE).mean(1)
    sx, sy, sz, vx, ux, ke = (cg(c) for c in (3, 4, 5, 6, 7, 8))
    m = np.sqrt(sx**2 + sy**2 + sz**2)
    T = 2 * ke / (3 * KB)
    eps = np.gradient(ux, xc, axis=1)
    sl = slice(1, -1)          # drop the two surface coarse bins
    return dict(t=np.array(t), x=xc[sl], m=m[:, sl], vx=vx[:, sl], eps=eps[:, sl], T=T[:, sl])


def main(arms, out):
    D = {a: load(p) for a, p in arms.items()}
    dt = 1e-4
    fig, ax = plt.subplots(2, 3, figsize=(13, 7), constrained_layout=True)
    for k, (a, d) in enumerate(list(D.items())[:2]):
        tt = d["t"] * dt
        im = ax[0, k].pcolormesh(d["x"] / 10, tt, d["m"], shading="auto", cmap="viridis", vmin=0, vmax=0.9)
        ax[0, k].set_title(f"{a}: local |m|(x,t)"); fig.colorbar(im, ax=ax[0, k])
        im = ax[1, k].pcolormesh(d["x"] / 10, tt, d["eps"] * 100, shading="auto", cmap="RdBu_r", vmin=-0.3, vmax=0.3)
        ax[1, k].set_title(f"{a}: strain eps_xx (%)"); fig.colorbar(im, ax=ax[1, k])
    names = list(D)
    if len(names) >= 2:
        a, b = D[names[0]], D[names[1]]
        nt = min(len(a["t"]), len(b["t"]))
        dm = a["m"][:nt] - b["m"][:nt]
        im = ax[0, 2].pcolormesh(a["x"] / 10, a["t"][:nt] * dt, dm, shading="auto", cmap="RdBu_r", vmin=-0.05, vmax=0.05)
        ax[0, 2].set_title(f"|m| {names[0]} - {names[1]}"); fig.colorbar(im, ax=ax[0, 2])
        for nm, d in D.items():
            ax[1, 2].plot(d["t"] * dt, d["m"].mean(1), label=f"{nm} slab-avg |m|")
        ax[1, 2].legend(fontsize=8); ax[1, 2].set_xlabel("t (ps)")
    for x_ in ax.flat[:5]:
        x_.set_xlabel("x (nm)"); x_.set_ylabel("t (ps)")
    fig.savefig(out, dpi=150)
    for nm, d in D.items():
        i = np.searchsorted(d["t"] * dt, [0.1, 0.5, 1, 2, 5, 10, 14.9])
        print(nm, "slab |m| at 0.1,0.5,1,2,5,10,15 ps:", np.round(d["m"].mean(1)[i], 3),
              " T_lat front/back at 15ps:", np.round(d["T"][-1, :3].mean()), np.round(d["T"][-1, -3:].mean()),
              " max|eps|(%):", np.round(np.abs(d["eps"]).max() * 100, 2))


if __name__ == "__main__":
    arms = dict(a.split("=") for a in sys.argv[2:])
    main(arms, sys.argv[1])
