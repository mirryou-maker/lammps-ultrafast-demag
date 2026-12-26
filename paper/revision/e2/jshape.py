"""E2: radial exchange shapes for the GdFeCo fcc model with a prescribed
logarithmic slope eta = -dlnJ/dlnr at r1 = a/sqrt(2), keeping J(r1) = J1_lit
exactly (so equilibrium exchange is unchanged from the production model).
pair spin/exchange: J(r) = 4 J1' x (1 - J2 x) e^{-x}, x = (r/J3)^2.
J2 is held at the production value 0.4050; J3 sets the slope; J1' rescales
the amplitude so that J(r1) = J1_lit. eta = 0 reproduces production
(J1' = J1_lit, J3 = 3.1677)."""
import numpy as np
from scipy.optimize import brentq

A = 3.6
R1 = A / np.sqrt(2)
J2 = 0.4050


def g(r, J3):
    x = (r / J3) ** 2
    return 4 * x * (1 - J2 * x) * np.exp(-x)


def eta_of(J3, h=1e-6):
    return -(np.log(g(R1 * (1 + h), J3)) - np.log(g(R1 * (1 - h), J3))) / (2 * h)


def shape(eta):
    J3 = brentq(lambda j: eta_of(j) - eta, R1 / np.sqrt(1 / J2) * 1.001, 3.1677 + 1e-9) if eta > 0 else 3.1677
    return J3, 1.0 / g(R1, J3)   # (J3, amplitude factor J1'/J1_lit)


if __name__ == "__main__":
    for eta in (0.0, 1.5, 3.0, 4.5, 6.0):
        J3, f = shape(eta)
        print(f"eta={eta:4.1f}  J3={J3:.5f}  J1'/J1_lit={f:.5f}  check eta={eta_of(J3):.3f}")
