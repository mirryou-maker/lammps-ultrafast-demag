# Item 3 - strain-pulse speed 49 A/ps (SI S8, Fig. S7; main Sec. 3.1)

Source run (found on ubuntu94, copied here): `~/repos/lammps-ultrafast-demag/paper/phase1_runs/`
on ubuntu94, written 2026-07-27 by `paper/phase1_phonon.py` -> `ubuntu94_phase1_runs/phonon.{in,log,profile}`.
The input is identical in physics and seeds to `paper/revision/tests/s8_phonon_energy_check.in`
(only thermo output differs).

`extract_speed.py` applies the detector and fit of phase1_phonon.py (|<v_z>| maximum for z>=40 A,
t>0.4 ps, linear fit) to the profile (output `extract_speed.out`):

- front speed = **48.65 +- 0.47 A/ps** (1-sigma fit error, 158 frames) -> "approx. 49 A/ps" matches;
  17.5% below 59 A/ps ("about 17%" matches).
- Fit-window sensitivity: t>0.6 ps gives 49.0, t>1.0 ps gives 52.4 A/ps.
