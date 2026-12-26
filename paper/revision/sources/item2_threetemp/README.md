# Item 2 - three-temperature benchmark (main Sec. 3.1, Fig. threetemp)

Manuscript (paper/main_short.tex l.133 and caption l.138): "At gamma_p=20, N=2000 ... the lattice
reaches 90% of its equilibrium range at t=3.0 ps, and the three temperatures converge to
approx. 830-850 K by ~5 ps."

Source run (found, not rerun): `paper/gdfeco_threetemp_tuned.py 20 10 100000` (bcc Fe, 10^3 cells
= 2000 atoms, 20 ps), stdout log `paper/threetemp_g20_n10.log`, T_e snapshots
`paper/threetemp_tuned_runs_g20n10/Te_snap_g20_n10.*` (dated 2026-08-13). Figure:
`paper/figure/fig_threetemp_tuned_g20_n10.png`.

`extract_threetemp.py` recomputes the numbers from those files with the t90 rule of the driver
(output in `extract_threetemp.out`):

- t90 (T_lattice reaches T0 + 0.9 (T_end - T0); T0=300 K, T_end=839 K) = **3.04 ps** -> "3.0 ps" matches.
- Late-time temperatures: T_lattice 833-847 K (4.5-10 ps), 840 K (15-20 ps);
  T_e 878 K (4.5-5.5 ps), 861-865 K (5-20 ps); T_spin 882 K (4.5-5.5 ps), 858-872 K (5-20 ps, sd ~35-40 K).
- "830-850 K" holds for the lattice only. At ~5 ps T_e and T_spin are ~880 K, and the
  electron and spin temperatures settle at ~860 K, about 20 K above the lattice (840 K), up to 20 ps.
