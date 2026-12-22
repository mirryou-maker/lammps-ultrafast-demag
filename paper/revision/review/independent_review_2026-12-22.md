# Independent referee-style review, JMMM revision MAGMA-D-26-01968 (2026-12-22)

Reviewer: independent agent (Opus). I did not read earlier review files or `paper/old/`. I checked the
documents against the ledgers, analysis outputs, pre-stated plans (with git commit times), the new fix
sources in `src/`, and the LAMMPS SPIN sources at the pinned commit `91d4111a94` (ubuntu98:
`~/repos/lammps/src/SPIN`). I recomputed numbers with scratch scripts outside the repo. I changed no
manuscript or data file.

## Summary verdict: major revision (limited in scope)

The core of the revision holds up. The two new fixes do what the text says. `fix_moment_scale_spin.cpp`
scales the whole accumulated torque, including the Langevin noise, by mu_ref/mu_i inside
`FixNVESpin::ComputeInteractionsSpin`, and `mu_fdt` pre-scales the noise by sqrt(mu_i/mu_ref). The FDT
equilibrium test (S15) is well designed: the reference arm is canonical, the estimator uses the right
(unscaled) gradient, and the test can visibly fail (the NOFDT arm does). The 300 K-start phase diagram,
d_c, the composition, damping/anisotropy and size results, the Fe-slab test and the moving-lattice test
agree with the ledgers to the printed precision.

The field section (Sec. 3.6 and S16) is the problem. It was added in this round to answer a review
point, and it is also quoted in the Discussion, the Conclusion, the cover letter and the response.

- **The −10 T arm does not start from the stated state.** In most −10 T runs, with or without a pulse,
  the field reverses or demagnetizes the Fe sublattice during the preparation.
- **The +10 T preparation has not reached equilibrium.** The net-moment convention therefore measures a
  transient of the preparation, not opposition to the reversal.
- **The Zeeman term is twice what the text says.** As implemented in LAMMPS (g = 2 times a moment
  already given in μB), the field acts with twice the stated strength.

The text also claims that results do not depend on μ_ref. That is incorrect whenever T_e(t) is
prescribed in picoseconds. A few statistical statements overstate what the data show.

Two classes of problem can be fixed without new physics:
- Rewrite or remove the −10 T claims and the "opposes in either direction" statement, and state the
  Zeeman factor.
- Correct the wording on μ_ref invariance, background distinguishability and the same-sign noise floor.

New runs are needed only if the authors want to keep a field-direction result: a longer field-on
preparation, and replication of the 0.5 T anomaly on one machine.

---

## Critical issues

### C1. The −10 T field runs do not start from "Fe along +z". The reversed-field conclusions are unsupported.

Main text, Sec. 3.6 (main.tex:237) says: "Each field was applied along +z (the initial Fe direction) and
along −z, including during the preparation … A 10 T field polarizes the start state along itself
(M_start = +0.12 and −0.12 μB)." S16 (supplementary.tex:534) calls the −z pulse "antiparallel to the
initial Fe direction".

The ledgers (`results/ctrl_ledger_w*.csv`, recomputed) show otherwise.

| campaign (N_side 13) | n | m_Fe(start) < 0 | \|m_Fe(start)\| < 0.3 | mean m_Fe(start) |
|---|---|---|---|---|
| Fm, −10 T (pulse) | 20 | **12** | **14** | **−0.080** |
| N, −10 T (no pulse) | 20 | **13** | **12** | **−0.060** |
| F, +10 T (pulse, EQ) | 20 | 0 | 1 | +0.569 |
| N, +10 T (no pulse) | 20 | 0 | 0 | +0.599 |
| all other cells (±0.5 T, 0 T, all sizes) | — | 0 | 0 | +0.65 to +0.72 |

During the 7 ps preparation, the −10 T field reverses or nearly demagnetizes the Fe sublattice in most
runs. A sign criterion measured relative to the pulse-start sign is then close to a coin toss. In 4 of
the 8 "switched" −10 T runs, Fe went from negative back to positive. The following statements therefore
lose their basis:
- P = 0.40 at −10 T, and "reduces switching in neither direction";
- the "2/20 pulse-free reversals at −10 T";
- "opposes the reversal in both directions";
- Discussion, main.tex:248; Conclusion, main.tex:256 ("a 10 T field in either direction does not
  reduce switching");
- cover letter, line 29; response item 7(3), response:34.

The A5 robustness check covers only the 1640 EQ runs (main.tex:111; S16, supplementary.tex:561). It
excludes the 200 CTRL runs, where 26 runs have |m_Fe| < 0.3 at the pulse start. So the statement "a few
runs tilted or reversed" is not true for the field controls.

### C2. The net-moment "opposing" convention measures a preparation transient, not opposition to the reversal.

In the +10 T pulse-free runs that do not reverse (n = 18), the pulse-start state is m_Fe = 0.594,
m_Gd = −0.385, M = +0.121 μB. By the last 2 ps it has relaxed to m_Fe = 0.657, m_Gd = −0.485,
M = +0.021 μB, which is essentially the zero-field state (M = +0.024).

The 7-ps preparation in a 10 T field has therefore not equilibrated. M_start = +0.12 is a transient of
that preparation, not the polarized equilibrium described in the text. Rule C2
(B·(M_end − M_start) < 0) gives B·ΔM ≈ −1.0 μB·T for runs that never reverse, so it labels a 10 T field
"opposing" whatever the pulse does. Fixing the convention before the −z runs does not remove this. The
convention was also chosen after the +z results were known (CTRL_PLAN, 2026-12-21, after EQ results
commit 2bf6eb0).

Recommendation:
- Drop the −10 T and "opposing in either direction" statements.
- If a field result is wanted, lengthen the field-on preparation until M and |m| are stationary, and
  check the start-state distribution before the pulse.
- Alternatively, report only that +10 T (12/20, against 11/20 at zero field and a 2/20 background)
  shows no resolved change.

---

## Major issues

### M1. The applied fields act with twice the stated strength.

S16 (supplementary.tex:563) states that the Zeeman energy is −μ_i B·s_i. In the pinned LAMMPS source,
`fix_precession_spin.cpp` sets `gyro = 2.0*mub/hbar` (l.265), `H_field *= gyro`, adds
`fmi += sp[i][3]*hx` (l.413–415), and computes `energy = hbar*H_field*spi[3]*scalar` (l.424). The Zeeman
energy is therefore −2 μ_B μ_i B·s_i, with μ_i = sp[i][3] given in μB, as the paper sets it (1.92 and
7.63).

The g factor is thus applied on top of a moment already expressed in μB. Relative to the exchange and
anisotropy terms, the "0.5 T" and "10 T" runs act like 1 T and 20 T fields. The comparison with
Radu's 0.5 T and Ostler's 10 T (main.tex:237, 242; Fig. 10) is affected. This probably also explains
why the −10 T preparation (C1) and the 10 T background are so strong.

Requested:
- Verify with a single-spin Larmor test that includes `moment/scale/spin`.
- Either halve the input fields or state the convention and the effective fields.

### M2. "Results are invariant under the choice of μ_ref" is incorrect. The effective gyromagnetic ratio is 0.96γ.

main.tex:105 says "(a global rescaling is absorbed into the effective time unit; only the ratio between
species is physical)". The code's precession is
ω_i = (μ_ref/μ_i)(1/ħ) ∂H/∂s_i, against the physical (g/μ_i)(1/ħ) ∂H/∂s_i with g = 2. With μ_ref = 1.92,
spin dynamics run 4% slower than physical. With, for example, μ_ref = μ_Gd they would run 3.8× faster.

Because T_e(t), the step durations (0.2d ps), t_end and the 20 ps read-out are all fixed in absolute
picoseconds, the switching results do depend on μ_ref. Only μ_ref = g (= 2 μB) reproduces the physical
time scale. The numerical consequence here is small (4%), but the statement is wrong and would mislead
users. Combined with M1, the Zeeman precession is 1.92γ while exchange and anisotropy precession run at
0.96γ.

The Sec. 3.1 benchmark "analytic Kittel-mode frequency ω = (2K/ħ)cos θ" (main.tex:131) checks the
integrator against its own convention, not the physical Kittel frequency 2Kγ cos θ/μ. Please word it as
such.

### M3. The 0.5 T field result is weak and confounded by machine.

The 0.5 T result is quoted in the Conclusion, the cover letter and the response. The +0.5 T cell
(18/20, p = 0.031) is one of about 12 Fisher comparisons made at this cell family from the 300 K start:
6 sensitivity, 2 size, 4 field against zero, plus the direction contrasts. About one false positive is
expected at α = 0.05.

The +z vs −z contrast (p = 0.006) compares iREMB runs (+z, EQ) with ubuntu98 runs (−z, CTRL; S5,
supplementary.tex:128). Machine is therefore confounded with direction. S6 established statistical
equivalence only between production and iREMB at T = 0, judged at t_end. Within the same cell family,
sizes 16 vs 18 give 14/20 vs 8/20 (p = 0.11), so between-cell scatter of this size is common. The text
does say "uncorrected", which is good.

Before the Conclusion and the cover letter state that "a 0.5 T field raised P", replicate ±0.5 T and
0 T on one machine with new seeds (60–120 runs). Otherwise drop the statement from the Conclusion and
the cover letter. The response, item 6 (response:33), still says "uncorrected for two fields"; there
are now four.

### M4. The background "not distinguishable" claim misquotes the plan and misuses overlapping intervals.

main.tex:186 and S16 (supplementary.tex:555) say that, "following the rule recorded before the control
runs", seven weak-pulse cells are not distinguished from the background because their Wilson intervals
overlap.

CTRL_PLAN rule A1 applies the overlap description only if p0(N13) > 0. With p0 = 0/40, the rule
requires only that the text state that the background is below 0.09.

Overlapping 95% intervals are also not a test. Fisher exact against 0/40 gives:
- 1/20: p = 0.33;
- 2/20: p = 0.11;
- 3/20 (800 K, d = 3 and 4): p = 0.033;
- 4/20 (1100 K, d = 2): p = 0.010.

The wording is conservative, but it is a mis-citation of the plan and a statistically wrong statement.
Say instead that these cells are low (0.05–0.20), report the Fisher p against background, and drop
"following the rule".

### M5. The same-sign interval from the 300 K start is not compared with the noise floor. The Abstract states it as a finding.

The Abstract ("Fe reverses before Gd, through a brief, nearly demagnetized interval of equal sublattice
sign") and the Conclusion present the interval as a result. The definition uses |m_z| > 0.02. The text
concedes that this "follows almost from the order of the reversals" and that its median depth is 0.04.

For a disordered sublattice, the finite-size fluctuation of m_z is about 1/sqrt(3N): 0.012 for Gd
(N = 2197) and 0.007 for Fe. The threshold is therefore about 1.6σ for Gd, and the maximum depth over a
roughly 1.5 ps window is about 3σ. Such excursions are expected from noise in a trace that is near zero
for about 1.5 ps.

Either quantify the noise floor (for example, the same statistic on surrogate traces with the measured
autocorrelation, or the rate of same-sign excursions during non-switching near-zero intervals), or
reword the Abstract and Conclusion to "Fe reverses before Gd, through a nearly demagnetized state" and
leave out the equal-sign clause.

### M6. The A5 robustness check could not fail.

A5 asks whether excluding runs with |m_Fe(start)| < 0.3 changes any P by more than 0.05. Removing one
run from a cell of 20 changes P by at most max(P, 1 − P)/19 ≤ 0.053. Every cell with a single exclusion
therefore passes almost by construction. The largest changes reported are 0.047. Only cells with two or
more exclusions could fail, and only PD/2000/2 had two.

The check is therefore not evidence of robustness (author checklist item 3: an experiment that cannot
fail). Report it as a description, not a passed test, and apply it to the CTRL runs as well (C1).

---

## Number mismatches

| location | manuscript | data | source |
|---|---|---|---|
| main.tex:237; supplementary.tex:534, 563 | −10 T: field "antiparallel to the initial Fe direction"; "polarizes the start state along itself (M_start = −0.12)" | m_Fe(start) < 0 in 12/20 and \|m_Fe\| < 0.3 in 14/20 (pulse); 13/20 and 12/20 (pulse-free); mean m_Fe(start) −0.080 / −0.060 | results/ctrl_ledger_w*.csv (Fm, N; bz = −10) |
| main.tex:111 ("a few runs … 8 and 13 of the 1640 runs of the 300 K-start studies"); supplementary.tex:561 | only EQ counted | the 200 CTRL 300 K-start runs add 25 runs with m_Fe < 0 and 26 with \|m_Fe\| < 0.3 | ctrl_ledger_w*.csv |
| supplementary.tex:563 | Zeeman energy −μ_i B·s_i | −2 μ_B μ_i B·s_i (gyro = 2 μ_B/ħ times sp[i][3]) | LAMMPS 91d4111 fix_precession_spin.cpp:265, 413–424 |
| supplementary.tex:499; CTRL_PLAN (b) | ħω_i = ΣJ s_j + K(s_i·ẑ)ẑ "is the unscaled precession vector of … fix precession/spin" | LAMMPS anisotropy torque is 2K(s·n)n/ħ (Kax = 2·Kah); fdt_test.py:162 uses K. Numerically negligible (K ≈ 5×10⁻⁵ eV against an exchange sum of about 0.1 eV), but the description is wrong | fix_precession_spin.cpp:600; fdt_test.py:162 |
| supplementary.tex:499 | "10 spin snapshots (one per ps)" | 11 snapshots per run (steps 50000–100000 inclusive) | results/fdt_runs.csv, nframes = 11 |
| main.tex:186; supplementary.tex:555 | "following the rule recorded before the control runs" (overlap ⇒ not distinguishable) | rule A1 applies the overlap clause only if p0 > 0; p0 = 0/40 | CTRL_PLAN_2026-12-21.md (a) A1 |
| response:33 item 6(6) | "uncorrected for two fields" | four field conditions (±0.5, ±10 T) | main.tex:237 |
| supplementary.tex:420 (Table S6) | T = 0, t_end, 1400 K: 5.42 [5.13, 5.63] | 5.42 [5.12, 5.63] | results/lt_summary.txt A3 prod_tend (trivial rounding) |
| results/fdt_summary.txt header (not in manuscript) | "T_lmp … uses the stored, moment-scaled fm" | T_lmp equals T_est for PROD Gd (300.5 vs 300.0); if fm were scaled it would be about 0.25×. compute spin reads the unscaled fm rewritten by pair->compute | fdt_summary.txt; compute_spin.cpp:210–218 |
| main.tex:256 (Conclusion), highlights:19 | moving lattice "lowers P at t_end by 0.04–0.05" (as a general effect) | η = 0: −0.037 [−0.089, +0.016], p = 0.22 (not resolved); only η = 3 and 6 exclude 0 | Table S3 |

All other numbers I checked match (see the last section).

---

## Overclaims and unsupported statements

1. **Field direction (C1, C2).** These claims are not supported by the data:
   - "A 10 T field opposes the reversal in both directions" (main.tex:237, 248; S16);
   - "a 10 T field in either direction does not reduce switching" (Conclusion; cover letter);
   - "runs with the field reversed show that a 10 T field opposing the reversal in either direction
     does not reduce switching" (cover letter:29; response:34).
2. **Same-sign interval in the Abstract and Conclusion** (M5): stated as a result without a noise-floor
   comparison.
3. **"Results are invariant under the arbitrary choice of μ_ref"** (M2): incorrect.
4. **Abstract: lattice motion changes demagnetization "by at most ≈5% (slab) and ≈9% (front)".** These
   are upper ends of 95% Welch intervals from 8 runs per arm. The body says so, but the Abstract and
   Highlight 3 ("≤9%") present them as hard bounds. Add "95% upper bound".
5. **Highlight 5 and Conclusion: "A moving model lattice delays GdFeCo switching".** This rests on
   t_end differences that are significant only for η = 6 (and η = 3 by the interval), comes from the
   T = 0 start (not the 300 K start of all other GdFeCo results), and leaves the interpretation
   ("delays recovery of |m_z| > 0.2") to the reader. Add "in a model, from a T = 0 start".
6. **Abstract, last sentence.** It does not say that the moving-lattice comparison starts from T = 0,
   while the preceding sentences describe 300 K-start results.
7. **Sec. 3.2, τ_Gd/τ_Fe = 2.26 "of the same order as μ_Gd/μ_Fe = 3.97".** A factor of 1.75 below the
   1/μ expectation. The hedge is present, but "consistent with the 1/μ scaling" should not be implied.
   τ_Gd = 1.15 ps comes from a 0.5 ps fit window, less than half its own time constant.
8. **Response to the second part of comment 1.** "The missing per-atom moment dependence … has been
   reported to the LAMMPS developers (issue #5097)". The source comment in
   `fix_langevin_spin_ttm.cpp` says that the FDT point was "raised by G. dos Santos in lammps/lammps
   issue #5097". The passive wording implies the authors reported it. Clarify who raised it and consider
   an acknowledgment.

---

## Physics and methods checks requested

1. **FDT reference arm (REF).** Verified as canonical in principle. The stock thermostat applies the same
   α, noise and Gilbert factor to both species, with ω equal to the unscaled energy gradient divided by
   ħ. This samples exp(−H/k_BT) for the Hamiltonian whose gradient is ħω.
   - PROD: the noise is added before `single_scale_spin` (fix_nve_spin.cpp.patched:547–566), so the
     effective damping is c_i·α and the noise variance carries c_i²·(μ_i/μ_ref) = c_i. This matches FDT.
   - NOFDT: the noise variance carries c_i², giving an effective temperature c_i·T = 0.25 T for Gd in
     isolation. The measured 0.29–0.30 reflects heat flow from Fe, a non-equilibrium steady state. The
     text's "somewhat above" is fine; a one-line explanation would help.
2. **Temperature estimator.** Correct choice. The configurational (Nurdin) estimator must use the
   unscaled energy gradient, and fdt_test.py does. Using the scaled vector would give c_i·T for Gd. The
   identity holds per spin, so the per-sublattice estimator is valid. Two caveats:
   - the anisotropy term should be 2K, not K (negligible);
   - LAMMPS compute spin agrees only because fm is overwritten unscaled by pair->compute before output.
     The SI should say this rather than present the agreement as an independent check.
   - B2 equivalence by overlap of n = 4 t-intervals is weak in general. The NOFDT arm shows the test
     detects gross errors, but violations of about 1–2% would not be resolved (PROD Gd at 300 K:
     ±4.5 K).
3. **Pulse-free baseline.** Sound for zero field and all three sizes: 0/40, 0/20 and 0/20, with no
   tilted starts. Invalid for −10 T (C1). The +10 T background (2/20) comes from a non-equilibrated start
   (C2).
4. **Field convention through the μ-weighted net moment.** The direction of the Zeeman term in the code
   is μ_i-weighted, so the convention's sign logic is right. Its magnitude is twice the stated one (M1).
   Its application fails because M_start is a preparation transient (C2) and, at −10 T, a mixture of
   reversed and unreversed starts (C1).
5. **Same-sign interval.** The definitions are consistent between main text, Table S7 and
   eq_fm_compare.py (t ≥ 0, 0.02 total and 0.05 longest run, depth = max of min(|m_Fe|, |m_Gd|) over
   same-sign samples). The numbers match. Interpretation: see M5.

---

## Coverage of the referee's comments

| referee point | answered? | where | remark |
|---|---|---|---|
| 1a. Are new conclusions drawn, or only validation? | yes | response (d); Abstract; S10–S12, S15 | GdFeCo is explicitly framed as validation, not new physics |
| 1b. GdFeCo rigid-lattice comparison is a poor validation | partly | S11, S12, S15 | adds a self-consistent 2TM, a moving lattice and an FDT test; the moving-lattice effect is small or null and starts from T = 0 |
| 1c. Need for spin–lattice not shown; no local-temperature / local-moment / spin–lattice simulations | yes | S10 (local T_e strong; lattice ≤5–9%), S12, S15 | honest null and small results; the response states that an SLD benefit for AOS is not demonstrated |
| 1d. Better as an internal push or preprint | argued | response, second block | reasonable argument; the issue #5097 attribution needs clarification (overclaims, item 8) |
| 2a. VAMPIRE/UppASD SLD exist; remove uniqueness claims | yes | Introduction ¶3–4, Fig. 1 caption, Abstract | the qualified "to our knowledge" combination claim remains (acceptable) |
| 2b. Better literature, including 2D/vdW | yes | Introduction (61 references) | "31 to 61": 61 verified; 31 not verifiable (manuscript sources are git-ignored) |

Does the response describe the manuscript accurately? Mostly yes. Exceptions:
- item 6(6), "two fields";
- item 7(2)–(3), the −10 T background and "opposes in either direction" (C1, C2);
- item 7(2), "Seven weak-pulse cells … described as not distinguishable" (M4).

---

## Minor issues

1. **Table 1 overflows the text width by about 117 pt** (main.log, lines 404–426). Long `\texttt` paths
   overflow by about 100–117 pt in SI lines 56, 237 and 565. Highlights line 10 overflows by 5 pt.
2. **SI numbering offset.** Section numbers and figure numbers are offset (S7 holds Fig. S6, S14 holds
   Figs. S11–S12). This is consistent but confusing. Consider "Fig. S6 (section S7)" in cross-references,
   or matching the numbering.
3. **"Kittel-mode" wording** (main.tex:131; M2).
4. **Same-sign intervals are counted against different populations** (S14 Table S7 vs S11 Table S2):
   switching runs only in one, all runs in the other. Both are stated, but a reader comparing "17/17"
   with "8/8 (4 reversed)" may be confused.
5. **Radu-J paired test** (main.tex:111): run from the T = 0 start and judged at t_end, a read-out the
   paper itself shows is misleading. Add a note, or re-judge.
6. **Statistical power.** "No resolved dependence" on damping and anisotropy (Sec. 3.5) needs the
   minimal detectable difference (about 0.3 at n = 20), as done for size.
7. **Detection rule for the size and composition windows.** "The grid reaches neither edge of the
   window" is good. Keep "at the one condition scanned" also in the Abstract ("P ≥ 0.8 for Gd fractions
   0.18–0.32").
8. **NOFDT, Gd at 0.29–0.30 instead of the predicted 0.25.** Add one sentence on heat flow from the Fe
   sublattice.
9. **fdt_summary.txt header comment.** Wrong (see the mismatches table); fix for consistency of the
   archive.
10. **Version control.** `paper/main.tex` and the other manuscript sources are git-ignored. The plans and
    results are tracked, which is what the pre-registration claims need, but "data behind every figure"
    availability (main.tex:260) cannot be checked from this repository.

---

## Verified with no discrepancy

- **Phase diagram (EQ PD), sign and t_end:** all 64 cells against eq_summary.txt.
  - "P = 1.00 in 16 cells".
  - Weak cells 0.05–0.20 (800 K d1–4, 1100 K d1–2, 1400 K d1).
  - "P ≥ 0.85 for d ≤ 3 from 2000 K"; "0.40–0.70 at d = 7–8 in all eight cells".
  - t_end maximum 0.95 at 800 K d8; "P < 0.5 from 1400 K up".
- **d_c, 300 K start:** 4.88 [4.53, 5.29], 2.38 [2.17, 2.47], 1.50 [1.38, 1.62], 1.23 [1.00, 1.41],
  ≤1, and 99.3% non-increasing. t_end: 5.44 [5.00, 5.83], 5.67 [4.78, 7.50]. Linear interpolation
  recomputed by hand.
- **959 / 807 / 2 transitions** (eq_headline_stats.txt; consistent with 154 at t_end).
- **ΔP between starts:** overall −0.054 [−0.081, −0.029], p = 10⁻⁴; row values in Table S5; t_end
  −0.095 [−0.119, −0.071]; 800 K +0.093, p = 0.029.
- **Headline:** 17/20 and 11/20; τ_Fe 0.508 ± 0.049 and τ_Gd 1.151 ± 0.324; ratio 2.26 [2.10, 2.49];
  medians 1.33 [1.07–1.71] and 3.10 [2.63–3.42] ps; same-sign interval 17/17 (1.03 ps), 3/17 at 0.05;
  depth 0.04; T = 0 start 20/20, 1.10 ps, 0.10; figure run 0.76 ps, 1.38–2.90 ps.
- **Pulse-start means:** +0.664 / −0.490 (1280 runs); 8 runs with m_Fe < 0 and 13 with |m_Fe| < 0.3
  out of 1640 (EQ including R8).
- **Damping/anisotropy (Table S8; main Sec. 3.5):** sign counts, t_end counts, Fisher minimum 0.23 and
  ×0.5 K p = 0.45; T = 0 columns.
- **Composition:** 300 K and T = 0 columns of Table S8; P = 0.80–0.95; t_end 0.05–0.85; compensation
  x = 0.255 (recomputed from pulse-start m_z: 0.2549) and 0.201.
- **Size:** 0.55 / 0.70 / 0.40, Fisher 0.51 / 0.53; pulse-free start SD 0.067 / 0.043 / 0.020.
- **CTRL Table S10:** all counts and Wilson intervals; A4 p = 0.107; C1 Fisher p values 0.031, 0.75,
  1.00, 0.53, 0.006, 0.34; C2 M values (+0.032 → −0.022, +0.010 → −0.036, +0.123 → −0.031,
  −0.115 → +0.008; B·ΔM −0.027, +0.023, −1.54, −1.24); M(start, 0 T) = +0.028; t_end 0.20 to 0.40 at
  the four fields.
- **FDT Table S9:** all entries against fdt_summary.txt; "within 1%", "0.4%", "0.7%", "0.29–0.30",
  "88 K", "0.88 vs 0.55", "0.7452/0.5492 vs 0.7455/0.5507"; compute spin within 2 K (largest 1.9 K).
- **Moving lattice (Table S3, Discussion (i)):** all ΔP, intervals and p values quoted in the main text,
  S12, the response and the cover letter.
- **E3c:** 69/71 reversing runs with a same-sign interval (recomputed from e3c_runs.csv), 82/96 overall;
  Table S2 counts; durations 0.1–1.5 ps.
- **S6 / long-tail:** pooled +0.011 [−0.010, +0.032], p = 0.36; 27 of 1120 bit-identical; 670 gained /
  5 lost; d_c 5.50 [5.27, 5.75] and 2.67 [2.56, 2.91]; t_end 6.0, 4.75, 5.42, 5.78, 7.0.
- **S2/S13 T = 0 scans:** Table S4 against scans_summary.txt; first-scan n and P values; Fisher
  0.70 / 0.70 / 0.70 / 0.50; compensation 0.257.
- **Radu-J test:** 0.600/0.625, 0.325/0.475, 0.750/0.875; pooled +0.10 [−0.007, +0.207], p = 0.096;
  J = 0.017695 eV (−0.42%).
- **R8:** +0.140 [+0.030, +0.250], p = 0.029.
- **Pre-registration timing:** SCANS a62807a (12-18) → R8 3919e2b → EQ 9e58cd4 (12-19 17:27) → EQ
  results 2bf6eb0 (12-21 08:48) → CTRL 584ee3d (12-21 14:19) → CTRL results 1492776 (12-22 06:30). Each
  plan precedes its results.
- **New fix sources:** noise is added before the moment scaling; `mu_fdt` gives the sqrt(μ_i/μ_ref)
  pre-factor; the whole fmi (pair + precession + Langevin) is scaled.
- **Cross-references in the compiled PDFs:** no undefined references in any log. Main figure numbering
  (1–10) matches the "Fig. 9a/9b, Fig. 10, Sec. 3.x, Sec. 2.x" references in the SI and the response.
  Table S1–S10 and Fig. S1–S12 references resolve to the intended content. The PDFs are newer than
  their .tex sources.
