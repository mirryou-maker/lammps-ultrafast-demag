"""E2: fit a single (type-independent) Morse pair potential for the model
GdFeCo fcc lattice: a0 = 3.6 A (same as the spin model), cohesive energy Ec,
bulk modulus B. Usage: python fit_morse.py [Ec_eV] [B_GPa] [rc_A]"""
import sys
import numpy as np
from scipy.optimize import fsolve

Ec = float(sys.argv[1]) if len(sys.argv) > 1 else 4.2
B = float(sys.argv[2]) if len(sys.argv) > 2 else 100.0
RC = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0
A0 = 3.6
EVA3_TO_GPA = 160.21766

# fcc neighbor shells (distance/a, count) up to the cutoff
pts = np.array([(i, j, k) for i in range(-4, 5) for j in range(-4, 5) for k in range(-4, 5)
                if (i + j + k) % 2 == 0 and (i, j, k) != (0, 0, 0)]) / 2.0
d = np.linalg.norm(pts, axis=1)


def energy(a, D, al, r0):
    r = d * a
    r = r[r < RC]
    e = D * (np.exp(-2 * al * (r - r0)) - 2 * np.exp(-al * (r - r0)))
    ec = D * (np.exp(-2 * al * (RC - r0)) - 2 * np.exp(-al * (RC - r0)))  # LAMMPS shift-free: report raw
    return 0.5 * e.sum()


def props(D, al, r0):
    h = 1e-4
    E = lambda a: energy(a, D, al, r0)
    dE = (E(A0 + h) - E(A0 - h)) / (2 * h)
    d2E = (E(A0 + h) - 2 * E(A0) + E(A0 - h)) / h**2
    Bv = 4.0 / (9.0 * A0) * d2E * EVA3_TO_GPA   # fcc: V = a^3/4 per atom, B = a^2/(9V) d2E/da2
    return E(A0), dE, Bv


def eqs(x):
    D, al, r0 = x
    e, de, bv = props(D, al, r0)
    return [e + Ec, de * 10, (bv - B) / 100]


sol = fsolve(eqs, [0.4, 1.4, 2.8])
D, al, r0 = sol
e, de, bv = props(*sol)
print(f"Morse D={D:.6f} eV alpha={al:.6f} 1/A r0={r0:.6f} A rc={RC}")
print(f"check: E(a0)={e:.4f} eV/atom dE/da={de:.2e} B={bv:.2f} GPa")
