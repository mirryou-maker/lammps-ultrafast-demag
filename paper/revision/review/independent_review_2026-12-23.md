# Independent review of the revised JMMM manuscript (2026-12-23)

Scope: `paper/main.tex`, `paper/supplementary.tex`, `paper/response_to_reviewers_JMMM.tex`,
`paper/cover_letter_JMMM.tex`, `paper/highlights.tex`, the plans and results under `paper/revision/`,
the custom fixes in `src/`, and the two primary references in `paper/Refs/` (Ostler 2012, Radu 2011).
I did not read `paper/revision/review/` (earlier reviews) or `paper/old/`.

Re-runs (in a scratch copy, so no repository file was rewritten):
`eq_analyze.py`, `ctrl_analyze.py`, `field2_analyze.py` reproduce `eq_summary.txt`, `eq_cells.csv`,
`eq_dc.csv`, `ctrl_summary.txt`, `ctrl_cells.csv`, `field2_summary.txt`, `field2_tests.csv`,
`field2_cells.csv` byte for byte. Power, Fisher, McNemar and Newcombe values quoted below were
recomputed with scipy or by hand.

Line numbers are those of the files as of commit 12e5356.

---

## MAJOR

### M1. The comparison with Ostler et al. (applied field) misstates the reference and is not supported
**Where:** main.tex:113 ("the Ostler (10 T, field-insensitivity check)"), :239 ("Neither reference AOS
*measurement* ... they applied 10 T against the reversal to show that switching is insensitive to it"),
:241 ("Neither 10 T direction reduces switching, consistent with Ostler et al.'s observation"),
:246 (caption), :252 ("in particular a 10 T field does not reduce it"), :260 (Conclusion);
supplementary.tex:614 (F5); response_to_reviewers_JMMM.tex:35 (item 8); cover_letter_JMMM.tex bullet 7.

**Evidence (paper/Refs/ncomms1666.pdf):**
- p. 2 (Introduction): "even an opposing 40 T field is not able to prevent the magnetization from reversing
  *on a short timescale*". p. 3, Fig. 2: opposing fields of 10, 40 and 50 T, plotted to 4 ps; "a field of
  40 T is still insufficient". These are **simulations**, not measurements, and start "in the anti-parallel
  ground state at 0 K".
- p. 5, Fig. 5 and Methods "Field required to prevent reversal": the field is applied along the initial Fe
  direction (the +z of this manuscript). The field needed to prevent reversal falls with the observation
  time: about 45 T at 1 ps, about 30 T at 2 ps, about 12 T at 5 ps and **about 8 T at 10 ps**. In
  Ostler's model, a 10 T field opposing the reversal therefore *does* prevent it when the outcome is judged
  at 10 ps or later.
- This manuscript judges at 20 ps and finds +10 T: 18/40 vs 0 T: 20/40, ΔP = −0.05 [−0.28, +0.18]
  (field2_summary.txt, F1). That is not "consistent with Ostler"; at a comparable read-out time it
  differs from Ostler's simulation, or is not comparable (different start state, pulse, read-out).

The statement "does not reduce" is also an absence claim: the interval allows a reduction of 0.28
(see M3). The FIELD2 plan rule F5 kept the Ostler sentence on the premise that Ostler showed
insensitivity to 10 T, and that premise is wrong.

**Fix:** Describe Ostler correctly: simulated opposing fields of 10, 40 and 50 T, from a 0 K start; reversal
not prevented by 40 T within a few ps; the field needed falls to about 8 T for a 10-ps read-out (their
Fig. 5). Drop "consistent with Ostler et al.'s observation". State instead: "at 20 ps, +10 T (along the
initial Fe direction, the direction used by Ostler et al.) changes P by −0.05 [−0.28, +0.18]; in Ostler
et al.'s model a field of about 8 T prevents the reversal judged at 10 ps (their Fig. 5). The two
set-ups differ in start state, pulse and read-out time; we do not resolve whether this model reproduces
that field scale." Remove "in particular 10 T does not reduce it" from the Discussion, Conclusion, S17 F5,
response item 8 and the cover letter, and remove "(10 T, field-insensitivity check)" in Sec. 2.4.
Rename "reference AOS measurement" in Sec. 3.6, since the 10 T case is a simulation.

### M2. The moving-lattice effect at t_end is understated ("up to 0.05") and called "resolved" against the paper's own test
**Where:** main.tex:48 (Abstract: "lowers P at t_end by up to 0.05 (resolved for the two stronger
exchange–distance couplings)"), :260 (Conclusion: "by up to 0.05"); response_to_reviewers_JMMM.tex:29
(item 2), :69 ((d)(2)), :75 ("lowering P at t_end by 0.04–0.05"); cover_letter_JMMM.tex bullet 2.

**Evidence:**
- Boundary cells, t_end, η = 6: −0.120 [−0.189, −0.051], McNemar p = 0.002 (supplementary.tex:327 Table S3;
  scans_summary.txt "tend eta=6"; main.tex:254 itself quotes it). The abstract and conclusion cap the
  effect at 0.05, so they contradict the paper's own largest and most significant t_end effect.
- Main grid, t_end, η = 3: −0.050 [−0.097, −0.003], but exact McNemar p = 0.0534 (lt_summary.txt,
  B1 prod_tend). The pre-specified test does not resolve η = 3. η = 6 has p = 0.040, and 0.12 after Holm
  over the three η. Only the bootstrap interval "resolves" η = 3. The main text (Limitation (i)) states
  this correctly; the abstract and response do not.

**Fix:** Abstract/Conclusion: "lowers P judged at t_end by 0.04–0.05 on the main grid and by up to 0.12 at
cells near the switching boundary (η = 6, p = 0.002), i.e. it delays the recovery of the order parameter;
20 ps after the pulse start no change is resolved". Replace "resolved for the two stronger couplings" with
"the 95% intervals exclude zero for η = 3 and 6 (McNemar p = 0.053 and 0.040, uncorrected)". Make the
same change in the response (items 2, (d)(2), reply to the second comment) and the cover letter.

### M3. Several "no effect" statements are stronger than the power of the test allows
**Where and evidence:**
1. Field, 10 T (see M1): "Neither 10 T direction reduces switching" (main.tex:241, :252, :260) while
   +10 vs 0 is −0.05 [−0.28, +0.18].
2. Size (main.tex:218): "differences of about 0.3 or less cannot be excluded". The Newcombe intervals are
   +0.15 [−0.14, +0.41] (N_side 16) and −0.15 [−0.41, +0.15] (N_side 18). Fisher power at n = 20 vs 20
   from P = 0.55 is 0.38–0.44 for a difference of 0.30 and 0.53–0.62 for 0.35 (my calculation). Write
   "about 0.4".
3. E1 (main.tex:155; supplementary.tex:233): "the test could have detected differences of ≈0.010 (slab)
   and ≈0.035 (front)". q95 is the critical value of the null distribution. A true effect of that size is
   detected only about half the time. Say "the 95th percentile of the permutation null (the observed
   difference needed for p < 0.05) was ≈0.010/0.035".
4. Cover letter, closing paragraph: "in a laser-heated Fe slab ... lattice motion does not [matter]". Write
   "changes it by at most ≈5%/9% of the demagnetization depth".
5. Field, 0.5 T. The pre-stated EQ rule 7 originally gave "dependence reported" for nominal 0.5 T
   (18/20 vs 11/20, Fisher p = 0.031; ctrl_summary.txt C1). That study was rightly withdrawn (field doubled,
   on during the preparation). The redone paired study points the same way: +0.20 [+0.02, +0.36],
   uncorrected McNemar p = 0.057, not resolved after Holm over six comparisons. A referee may read the switch
   from one test to a six-way Holm family as moving the goalposts. The main text gives the +0.20 interval,
   which is good. Add one sentence saying that the withdrawn study pointed the same way, and keep "not
   resolved" rather than "no field dependence" (response item 6(6) currently says "no field dependence is
   resolved", which is acceptable; the Conclusion's "change P by no resolved amount" is acceptable).

### M4. The numbers behind the abstract's E1 bounds have no traceable script output, and the E1 pre-registration cannot be checked
**Where:** main.tex:48 (Abstract "≈5% (slab) and ≈9% (front) ... (95% upper bounds)"), :155, :254;
supplementary.tex:233; highlights.tex ("<9% (95% CI)"); response:60; cover letter bullet 1.

**Evidence:** No file under `paper/` contains "Welch" (searched *.py, *.txt, *.csv). The intervals +0.007
[0.001, 0.013], +0.023 [−0.005, 0.051], −0.001 [−0.006, 0.004] and +0.011 [−0.011, 0.033] can be
reproduced by hand from the per-arm mean and sd of the run minima printed in
`e1/ens_results/e1_ens_decision*.txt` (e.g. slab slope−flat: 0.581±0.003 vs 0.574±0.007, n = 8 each →
Welch df ≈ 9.5, ±0.006). The numbers are therefore right, but the abstract's headline bound rests on a
calculation that is not in the repository. Separately, the decision rule's claimed timing (S10:213, "fixed
in the analysis script before the corresponding runs were started", 16:15/20:10/22:10 KST) cannot be
verified from git: `e1_ens_decide.py` was first committed together with its results (13d4fa9,
2026-12-09 09:45). The E1 design (four arms, permutation test) is also not the one in
REVISION_PLAN_2026-12.md §E1 (strain-echo comparison), whose falsification clause only asks for an upper
bound to be reported.

**Fix:** Add a script (e.g. `e1_effect_sizes.py`) that writes the four Welch intervals and the 5%/9%
ratios to `ens_results/`, and cite it in S10. Label the bounds "post hoc" in the abstract, as the
main text already does. In S10, either give verifiable evidence of when the decision script was written
(file timestamps, job logs) or say that the rule was written before the runs but not independently
timestamped. Also note that the executed E1 design differs from the 2026-12-08 plan.

---

## MINOR

m1. **Model parameters are not exactly Ostler's** (main.tex:113 "All magnetic parameters are literature values
   ... taken directly from Ostler"; :205 "The two species share one gyromagnetic ratio in this model").
   Ostler 2012 Methods (ncomms1666.pdf p. 5) set γ_Fe = 1.05γ and γ_Gd = γ, and simulate Fe76Gd24. The model
   uses one γ, and additionally runs at 0.96 of the physical rate. The J values (2.835, 1.26, −1.09 ×10⁻²¹ J)
   and λ = 0.01 do match. Fix: state the γ deviation in Sec. 2.4 and Table 1. In Sec. 3.4, say that magnetization and
   angular-momentum compensation coincide *because* of this simplification, whereas in Ostler's model they differ.

m2. **Weak-cell tests are uncorrected** (main.tex:188; supplementary.tex:551; response item 7). Seven cells are tested
   against the background. The "four-run cell distinguished from both backgrounds" (p = 0.010 / 0.032) does not
   survive a Holm correction over 7 cells (0.07 / 0.22). Add "uncorrected for the seven cells".

m3. **Abstract FDT sentence** (main.tex:48): "both sublattices reach the bath temperature only with the
   moment-dependent noise". The stock thermostat (REF, Table S9) also reaches the bath temperature. The
   statement holds only once the 1/μ torque scaling is applied. Write "... with the 1/μ_i torque scaling,
   both sublattices reach the bath temperature only if the noise is rescaled as well".

m4. **The T = 0 t_end boundary is described from two data sets without saying which** (main.tex:192
   "7 at 800 K, 5 at 1100 K, 6 at 1400–1700 K, absent from 2000 K up"; S6:136). These are grid values from the
   production runs. Table S6 (S14:420–425) and S6:142 give interpolated values from the re-runs: 6.00, 4.75,
   5.42, 5.78 and **7.00 at 2000 K** (lt_dc.csv). A reader comparing the main text with Table S6 sees "absent from
   2000 K" next to 7.00. Fix: label the main-text numbers "grid values, production runs" and add a footnote to
   Table S6.

m5. **Response item 5(e)(3) and the cover letter (bullet 5)** report the T = 0 field re-runs (S13) as "no resolved
   dependence" without saying that those fields acted at twice the stated strength (Table S4 caption says so).
   Add "(nominal fields; acting as about 1 and 20 T, S17)".

m6. **Finite-size tilt of the 300 K start state.** At the pulse start, m_z/|m| ≈ 0.664/0.745 = 0.89 (Fe) and
   0.490/0.551 = 0.89 (Gd), with |m| taken from Table S9. The ratio is the same for both sublattices, so this is
   a common tilt of the order parameter (≈27°), not incomplete equilibration. It shrinks with size
   (pulse-free mean m_Fe 0.677/0.688/0.717 for N_side 13/16/18, ctrl_summary A3), as a finite-size
   (Goldstone-like) tilt should. A referee may ask whether the T = 0 vs 300 K start differences reflect
   this artefact. My post-hoc check: within the 44 non-saturated phase-diagram cells (EQ ledgers),
   |m_Fe(start)| does not predict switching (stratified permutation, p = 0.94; centred means of switched and
   unswitched runs differ by < 0.001). Fix: report the start-state tilt and this check, or one like it, in S14/S16.

m7. **Comparison with Radu et al. is not quantified** (main.tex:168, :252 "pronounced, as in the experiment of
   Radu"). Radu (nature09901.pdf p. 2) starts at 83 K. The transient net moments there reach 25% of the
   equilibrium value, against a model depth of 0.10 (T = 0 start) and 0.04 (300 K start). Radu also measures
   τ_Fe = 100 fs and τ_Gd/τ_Fe ≈ 4, against a model τ_Fe of 0.51 ps and a ratio of 2.26. Fix: give these
   numbers once and use "qualitatively similar" rather than "as in the experiment".

m8. **Zeeman factor is stated as an energy, but the evidence is the torque** (main.tex:239; S17:563).
   The Larmor test (`field_larmor.txt`, 53.75 GHz/T = 1.92 × 27.99) measures the precession, i.e. the torque.
   `fix_precession_spin.cpp` is not in this repository (only the plan cites lines 264–269). Fix: say
   "the Zeeman torque (gyro = 2μ_B/ħ)", or cite the energy routine separately. The halving in `lt_field2.py`
   (`NOMINAL_PER_TARGET = 0.5`, asserted in its test) is correct.

m9. **Evidence for the pre-registration claims.** The plan commits precede the results commits (EQ 9e58cd4
   12-19 17:27 < 2bf6eb0 12-21; CTRL 584ee3d 12-21 14:19 < 1492776 12-22; FIELD2 d900f71 12-22 12:57 <
   84324f1 12-23; SCANS a62807a 12-18 < 0b1ecbc 12-19). However, the ledgers and logs carry no run-start
   times, so "recorded before the runs were submitted" rests on commit order alone. Fix: keep the job-submission
   logs (PBS/launch timestamps) in the repository, or soften to "committed before the results".

m10. **Machines** (main.tex:123). The text says the S15/S16 runs were made "on one of the workstations", while
   CTRL_PLAN says ubuntu94 and ubuntu98 (the commit message says ubuntu98), and the S17 runs used two
   workstations, which Sec. 2.6 does not mention. Make Sec. 2.6, S5 and S17 agree.

m11. **Ambiguous count** (main.tex:113): "m_z,Fe < 0 in 8 and |m_z,Fe| < 0.3 in 12 of the 1600 runs" reads as
   20 runs. Write "|m_z,Fe| < 0.3 in 12 of the 1600 runs, 8 of them with m_z,Fe < 0" (as S16:555).

m12. **FDT equivalence by interval overlap** (main.tex:109). S15 already says that 1–2% deviations are not
   resolved. Echo this in Sec. 2.3 ("within 1%; 4-seed intervals resolve about 1–2%"), so that "the noise
   rescaling is required, not optional" is read against the right resolution. The NOFDT contrast (0.29 vs 1.00)
   is far outside it, so the conclusion stands.

m13. **S15 deviates from its plan without saying so.** CTRL_PLAN part b specifies 10 snapshots (one per ps);
   S15:499 uses 11 (10–20 ps inclusive). This is harmless, but say "(plan: 10)".

m14. **Highlight 4** ("GdFeCo all-optical switching reproduced ...") is broader than the results. The model does
   not reproduce the limited composition window (main.tex:205), and the same-sign state is shallow. Consider
   "Zero-field thermal switching of GdFeCo reproduced on a frozen lattice".

---

## NITS

n1. supplementary.tex:142: "5.5 [5.3, 5.7]"; lt_dc.csv gives [5.273, 5.750], so [5.3, 5.8].
n2. main.tex:113: "differ by ≤3×10⁻³ at 100–250 K"; jtest_summary.txt has |dFe| = 0.0031 at 250 K.
n3. main.tex:113: the re-derived (J2, J3) are referenced as Sec.~\ref{sec:methods} (Sec. 2). Label Sec. 2.5 and cite it.
n4. supplementary.tex:237: "main text, Sec. 2.1" for the missing magnetostriction term. The statement is in Sec. 2.2 (main.tex:92).
n5. supplementary.tex:258: "ends at 475–520 K". Table S2 gives final T_l of 453–519 K for the cells concerned (466 K at VAMP 6e8).
n6. "95% upper bounds" (abstract, S10) are the upper ends of two-sided 95% intervals. Fine, but write "upper ends of 95% intervals".
n7. main.tex:168: "smaller by a factor of 1.75". 3.974/2.26 = 1.76; it is 1.754 only with the unrounded ratio 2.266. Use 1.76, or give the ratio as 2.27.
n8. main.tex:241: "Judged at t_end = 4 ps, P = 0.18–0.40". 7/40 = 0.175. Fine, but Table S11 also prints 0.18; keep both consistent.
n9. supplementary.tex:288: "exact McNemar p ≥ 0.37 in every cell". The rows printed in scans_summary.txt show p ≥ 0.50. Confirm the minimum.

---

## Claims verified as correct (source checked)

- Phase diagram (main.tex:188–192, Table S5/S6): 16 cells at P = 1.00; d_c 4.88 [4.53, 5.29], 2.38 [2.17, 2.47],
  1.50 [1.38, 1.62], 1.23 [1.00, 1.41], ≤1 from 2000 K; 99.3% non-increasing; t_end d_c 5.44 [5.00, 5.83] and
  5.67 [4.78, 7.50], none from 1400 K; long-dwell cells 0.40–0.70 (8/8); 959 / 807 / 2 counts; all per-row ΔP,
  intervals and McNemar p in Table S5; pooled −0.054 [−0.081, −0.029], p = 10⁻⁴; t_end −0.095 [−0.119, −0.071]
  (eq_summary.txt, eq_dc.csv, figure/eq_headline_stats.txt).
- Weak-cell Fisher p: 0.33/0.11/0.033/0.010 vs 0/40 and 1.0/0.26/0.097/0.032 vs 2/60; pooled 2/60 =
  0.03 [0.01, 0.11] (field2_summary.txt; recomputed).
- Headline: 17/20 and 11/20; τ_Fe 0.508±0.049, τ_Gd 1.151±0.324, ratio 2.26 [2.10, 2.49]; medians 1.33 and 3.10 ps;
  same-sign interval 17/17 (1.03 ps), 3/17 at 0.05, depth 0.04; T = 0: 20/20, 1.10 ps, depth 0.10; Fig. 5 shading
  0.76 ps (1.38–2.90 ps); finite-size σ 0.012/0.007 (eq_fm_compare.txt, eq_headline_stats.txt).
- Per-atom figure m_z at 0, 1.2, 2.2 and 20 ps (+0.71/−0.52, −0.01/−0.09, −0.03/−0.04, −0.63/+0.46), from
  runs_r8_ovito/.../magz_all.csv steps 35000, 41000, 46000, 135000; re-run identical (check.txt, max |dm_z| = 0).
- Composition, damping, anisotropy and size values in Sec. 3.4–3.5 and Table S8; power 0.797 for 0.85 → 0.40
  (recomputed); compensation 0.255 / 0.201.
- Field (Sec. 3.6, Tables S11/S12): all rates, Newcombe intervals, discordant pairs, McNemar and Holm p; detectability
  of 8 or 6 one-way pairs; zero-field arm vs EQ cell p = 0.79; 12/24 and 8/16 by machine; F0 integrity
  (60/60 identical starts).
- FDT test, Table S9 and the main-text percentages (within 0.4% / 0.7%; Gd 0.29–0.30; 88 K; 0.88 vs 0.55)
  (fdt_summary.txt).
- Thermostat implementation: noise σ ∝ sqrt(α(1+α²)k_BT/(ħΔt_s)) × sqrt(μ_i/μ_ref) and then the whole torque ×
  μ_ref/μ_i (src/fix_langevin_spin_ttm.cpp:258–264, src/fix_moment_scale_spin.cpp, fix_nve_spin.cpp.patched:549–566).
  Net noise variance ∝ 1/μ_i and damping ∝ 1/μ_i, as Sec. 2.3 states; the stock-base D formula is the same.
- Pulse-free controls (S16): 0/40, 0/20, 0/20; t_end 0/40 for every d; start-state spread 0.067/0.043/0.020;
  the 12 tilted starts, largest change 0.047 (ctrl_summary.txt A3, A5; field2_summary.txt Methods count).
- E1: Table S1 values, q95, p; depth ratio 1.10, Fieller [1.059, 1.145] (e1_depth_ratio_ci.txt); front minima
  0.25 vs 0.56; Welch intervals (recomputed by hand, see M4).
- E2/E3: Table S3 (lt_summary.txt, scans_summary.txt); coordination 12.37 / 11.997; final T_l 302 K; frozen-arm
  cross-campaign ΔP −0.04, p = 0.18; Table S2 and 71 reversing runs (e3c_summary.txt).
- J-test: 0.600/0.625, 0.325/0.475, 0.750/0.875; pooled +0.10 [−0.007, +0.207]; McNemar p = 0.096 (jtest_summary.txt).
- J conversions: 1.26×10⁻²¹ J = 0.007864 eV and −1.09×10⁻²¹ J = −0.006803 eV, matching Ostler 2012 Methods;
  λ = 0.01 matches; Radu's ±0.5 T read-out field is confirmed (nature09901.pdf p. 1).
- Figure and section numbers cited in the response (Fig. 10, Sec. 2.3, 2.7, 3.3, 3.6), 61 references, highlights ≤ 85
  characters, and no residual "unique/unavailable/parity" wording in main, SI or highlights.
- Plan-vs-report for EQ rules 0–7, CTRL A1–A5/B1–B2, FIELD2 F0–F5 and SCANS B2: followed as written. The deviations
  are disclosed (pooled background labelled as a check beyond A1; composition "centred" phrase dropped
  conservatively; E2 grid d = 4–6 instead of 4, 6, 8).
