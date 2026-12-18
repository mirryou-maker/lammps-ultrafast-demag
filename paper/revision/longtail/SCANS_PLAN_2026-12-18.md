# 20-ps re-runs of the remaining studies: plan and pre-stated outcomes (2026-12-18)

This file is committed to git **before** the runs are submitted, so the git commit time is
the verifiable timestamp of the decision rules below. The driver is `lt_scans.py`.

## Why

- Campaign A showed that the production read-out at t_end = 0.8 d ps misses reversals that
  complete later. The damping/anisotropy, composition, size and field studies were judged at t_end.
- An independent review (`paper/revision/review/independent_review_2026-12-18.md`) found that:
  - the sensitivity scan had n = 14–16 per point, not the stated 20;
  - size and field were tested only at a saturated cell (P = 1);
  - E3 ran a moving lattice with the 3.4 Å cutoff, which is the artefact diagnosed in S12;
  - E2 at 20 ps sat mostly on saturated cells.

## Runs (all 20 ps; frozen lattice, cutoff 3.4 Å, set R, step profile unless stated)

| campaign | condition | runs | comparison baseline |
|---|---|---|---|
| S | 1100 K, d=6; α × {0.5, 0.75, 1.5}, K × {0.5, 0.75, 1.5}; 20 reps | 120 | ×1.0 = campaign A, 1100 K d6 |
| C | 1100 K, d=6; x_Gd ∈ {0.18, …, 0.32} (8); 20 reps; original seeds | 160 | original t_end ledger |
| Z | 1100 K, d=3; N_side ∈ {16, 18}; 20 reps | 40 | N_side 13 = campaign A, 1100 K d3 |
| F | 1100 K, d=3; B_z opposing ∈ {0.5, 10} T; 20 reps | 40 | 0 T = campaign A, 1100 K d3 |
| B2 | E2, cutoff 3.0 Å, 4 arms (frozen; live η = 0, 3, 6); cells 1100 K d3, 2000 K d8, 2300 K d7, 2600 K d7, 2900 K d8; 20 reps, paired | 400 | frozen arm |
| E3c | E3 (2TM, moving lattice) with cutoff 3.0 Å, same seeds; 2 sets × 6 energies × 8 | 96 | E3 at 3.4 Å (paired) |

- **How the cells were chosen.** The B2, Z and F cells are those where P at 20 ps (campaign A, sign
  criterion) lies between 0.5 and 0.75, so that a change in either direction is visible.
  - 800 K d5/d6 is already covered by campaign B.
- **Seeds.**
  - S uses new seeds. The original seeds came from Python's per-process string hash and cannot be reproduced.
  - C, Z and B2 reuse the original or production seeds.
  - F uses new seeds.

## Primary read-out (stated in advance)

- **Primary read-out:** the sign criterion at 20 ps, i.e. both sublattice m_z reversed in the last-2-ps
  average, with no Fe sign change in that window. This is the criterion used for d_c in S6.
- **Also reported:** the production criterion (|m_z| > 0.2) at 20 ps and at t_end.
- **Intervals:**
  - single proportions: Wilson 95%;
  - two independent samples: Fisher exact test;
  - paired arms: exact McNemar test and Wald interval on ΔP.

## Pre-stated outcomes and what changes in the manuscript

1. **S (damping).**
   - If P(α×0.5) ≥ 0.5 at 20 ps: the "collapse at half damping" is withdrawn as a read-out-time
     effect, and the damping dependence is restated with the 20-ps values.
   - Otherwise the collapse is kept, with n = 20 and the 20-ps values.
   - **K:** "anisotropy-independent" is kept only if every K point has a Fisher p > 0.05 against ×1.0.
2. **C (composition).**
   - The switching window is the set of x with P ≥ 0.5 at 20 ps. If it differs from the t_end window
     by more than one grid step at either end, the composition statements are rewritten.
   - "Centred on the angular-momentum compensation" is kept only if:
     - the model's compensation composition is computed and reported (from the model's moments, T = 0
       and at 300 K if obtainable from the runs), and
     - it lies within ±0.02 of the centre of the 20-ps window.
   - Otherwise the phrase is removed.
3. **Z (size).**
   - "Converged in size" is kept if P(N_side = 16) and P(N_side = 18) each differ from P(13) with
     Fisher p > 0.05.
   - Otherwise the size dependence is reported.
4. **F (field).**
   - "Field-insensitive" is kept if 0.5 T and 10 T each differ from 0 T with Fisher p > 0.05.
   - Otherwise the field dependence is reported.
5. **B2 (lattice motion at informative cells).**
   - "Rigid lattice adequate in this model" is stated only if, for every η:
     - the pooled paired ΔP (5 cells × 20) has McNemar p > 0.05, and
     - its 95% interval lies within ±0.10.
   - Otherwise the lattice effect is reported as found, with its sign, size and the cells where it appears.
   - **E2 at t_end** (cutoff 3.0, d = 4–6, η = 3 and 6: ΔP ≈ −0.05, 95% intervals excluding 0) is
     reported as found regardless of this outcome. It is not reworded as "no difference".
6. **E3c.**
   - The E3 conclusions (threshold, transient same-sign state, switching at high peak T_e for short
     dwell) are kept only if, at 3.0 Å:
     - JA22 has P ≤ 0.25 at 3×10^8 and P ≥ 0.75 at 4×10^8 J m^-3, and
     - the same-sign interval occurs in at least 75% of reversing runs.
   - Otherwise the E3 claims are narrowed to what the 3.0 Å runs show.
   - The 3.4 Å results are reported in SI only as the first version.

## Schedule constraint

- iREMB is down from 2026-12-21 09:00 to 2026-12-22 24:00 KST.
- Jobs are sized to finish by 2026-12-20 and use a walltime that ends before the outage.
- Results are copied back before 12-21 09:00.
- Anything unfinished is resumed after the outage from the ledgers.
