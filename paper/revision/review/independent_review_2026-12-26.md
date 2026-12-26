# Independent review of the JMMM resubmission (short version), 2026-12-26

Scope: `paper/main_short.tex`, `paper/supplementary_short.tex`, `paper/response_to_reviewers_JMMM_short.tex`,
`paper/cover_letter_JMMM_short.tex`, `paper/list_of_changes_JMMM.tex`, `paper/highlights.tex` (and their PDFs),
checked against the result files under `paper/revision/` (e1, e2, e3, jtest, longtail), `paper/figure/eq_headline_stats.txt`,
`paper/figure/ovito_frames_eq/panels.txt`, `paper/s1_energy/`, `paper/revision/tests/`, the custom sources in `src/`,
the plan files and their git history, the PDFs in `paper/Refs/` (Radu 2011, Ostler 2012, Ma 2012, Hellsvik 2019),
`paper/revision/e3/twotm_params_sources.md` and `paper/revision/lit_check_2026-12-08.md`, and the first submission
(`paper/old/submitted_JMMM_2026-08-27_*.pdf`, via pdftotext). No file was edited. Recomputations (Fisher, power, J(r), shell
fractions, τ means, σ scale) were done with scipy in a scratch script.

Line numbers refer to the files as of commit 45e5210 plus the uncommitted working tree on 2026-12-26.

---

## Summary verdict

**Ready after minor fixes.** I traced 62 numbers. 56 match their source. None of the headline statistics is wrong.
Six are traced only to a figure or script, or have no source in the repository. Three problems should be fixed before
submission (M1–M3). All three are wording fixes and need no new runs:

- M1: the Fe-slab test is described as pre-registered in the main text and in the letters, but its plan file does not support that.
- M2: the Abstract states an absence claim more strongly than the test behind it supports.
- M3: one factual sentence in Sec. 3.2 contradicts the numbers given in the same paragraph.

The minor items are pointer errors, wording, and descriptions of code or literature that go slightly beyond the
sources in the repository.

---

## Major issues

### M1. The Fe-slab (E1) decision rule and its headline arm are called "pre-registered", but no plan committed before the runs contains them

**Where:**
- main_short.tex:153: "This verdict follows the decision rule written into the analysis script before the runs".
- main_short.tex:125: "here and below, the evidence is that a plan was committed before the corresponding results".
- supplementary_short.tex:189: heading "Pre-registered test".
- supplementary_short.tex:209 and :216: "pre-registered statistic", "pre-registered window".
- response_to_reviewers_JMMM_short.tex:28: "decision rule fixed before the runs"; :53: "pre-registered exact permutation test"; :58, :63.
- cover_letter_JMMM_short.tex:106: "decision rule fixed in advance".

**Evidence:**
- `e1_ens_decide.py`, which holds the permutation and Bonferroni rule, was first committed together with its results
  (`git show --stat 13d4fa9`, 2026-12-09: script, `e1_ens_decision*.txt` and the series CSVs in one commit). S10 says so itself
  ("not independently timestamped").
- The only plan committed before the runs is `REVISION_PLAN_2026-12.md` (ee43e58, 2026-12-08). Its E1 section (lines 33–58)
  specifies something different:
  - arms (a) slope, (b) flat and (c) frozen, with **no "uniform" arm**;
  - 10–20 seeds per arm (8 were run);
  - 2–3 thicknesses (1 was run);
  - an absorption depth of about 15 nm (10 nm was used);
  - a falsification rule on a "magnetoelastic echo" amplitude.
- The comparison that carries the Abstract's Fe-slab finding (frozen against uniform, p = 0.0002) therefore uses an arm
  that the pre-run plan did not contain. Its test is not documented before the runs.
- The finding itself is robust: p = 0.0002, and the front-region minima are 0.25 against 0.56
  (`e1_ens_decision_uniform.txt`, `e1_early_posthoc.txt`). The problem is the label, not the result.

**Fix:**
- In main Sec. 3.1, replace "follows the decision rule written into the analysis script before the runs" with
  "follows a decision rule written into the analysis script; the script was committed together with the results, so this
  is not independently documented (Supplementary S10)".
- State in S10 that the uniform arm and the permutation rule were not in the revision plan of 2026-12-08, and list the
  deviations from that plan (8 seeds instead of 10–20, one thickness, 10 nm absorption depth).
- Rename the S10 heading to "Decision rule" and drop "pre-registered" from S10 and from the Fig. S9 caption.
- In response:28, :53 and :58, and in the cover letter :106, replace "fixed before the runs" and "pre-registered" with
  "written into the analysis script (not independently timestamped)".
- Qualify the general sentence at main:125 so that it does not cover E1.

### M2. The Abstract's moving-lattice sentence states an absence more strongly than the test supports

**Where:** main_short.tex:48: "lattice motion changes only that early read-out and leaves the settled outcome unchanged
within resolution".

**Evidence:**
- S12 and Limitation (i) (main:250) state that the pre-stated adequacy rule ("rigid lattice adequate in this model" only if
  every pooled 95% interval lies within ±0.10) is **not met**. At the boundary cells the 20-ps intervals are
  −0.08 [−0.20, +0.04], 0.00 [−0.12, +0.12] and −0.04 [−0.16, +0.08] (`scans_summary.txt`, B2 pooled), so effects of up to
  about 0.2 are not excluded.
- "Unchanged within resolution" reads as the rigid-lattice conclusion that the paper's own rule withheld.
- The Conclusion (main:256) and the Highlights already use the correct form ("no change is resolved, although changes of up
  to about 0.2 are not excluded"; "no effect resolved at 20 ps").
- The phrase "changes only that early read-out" also leans on t_end differences that are borderline. On the 3.0 Å grid,
  η = 3 gives p = 0.053 and η = 6 gives p = 0.040, both uncorrected for three values of η (`lt_summary.txt`, B1 prod_tend).
  The solid t_end result is the boundary-cell value for η = 6, p = 0.002.

**Fix:** For example: "In a model moving-lattice test from the ordered T = 0 state, lattice motion delays the early read-out;
no change of the settled outcome is resolved, although changes of up to about 0.2 near the switching boundary are not
excluded."

### M3. Sec. 3.2 says Fe reverses "in the T_e^0/2 stage" in every switching run, but the paragraph's own range contradicts this

**Where:** main_short.tex:164: "In every switching run Fe reverses first, in the T_e^0/2 stage, and Gd follows after the
return to 300 K: m_z,Fe first falls below −0.02 at a median 1.33 ps (range 1.07–1.71 ps)".

**Evidence:**
- At d = 6 the T_e^0 stage lasts 0.2d = 1.2 ps (main:184, Fig. 5 caption), so a crossing at 1.07 ps falls inside the T_e^0
  stage.
- Recomputed from `runs_r8_local/runs_r8/r8_eq_T1100_d6_r*/magz_all.csv` with `make_eq_figs.traj`: five switching runs
  cross before 1.2 ps (reps 12, 11, 14, 8 and 6, at 1.07, 1.13, 1.13, 1.17 and 1.18 ps).
- The range [1.07, 1.71] is min and max (`make_eq_figs.py`:171–173), and matches `eq_headline_stats.txt`.
- The Gd part of the sentence is correct: 2.63–3.42 ps, after the 2.4 ps return to 300 K.

**Fix:** "In every switching run Fe reverses first, at or near the end of the T_e^0 stage or in the T_e^0/2 stage (median
1.33 ps, range 1.07–1.71 ps), and Gd follows after the return to 300 K". Check whether S14 (supplementary:344) or the
letters repeat the "T_e^0/2 stage" wording; I found it only in main:164.

---

## Minor issues

1. **S5 "27 of the 1120" counts the matching runs, not the differing ones (supplementary_short.tex:126).**
   - The text reads "runs are not bit-identical across machines in general (27 of the 1120 phase-diagram runs repeated on
     iREMB, S6)", which suggests that 27 runs differ.
   - The source is `longtail/results/lt_summary.txt`:64: "bit-identical final (m_Fe, m_Gd) at t_end (|diff| < 1.5e-4):
     27 / 1120". So 27 of the 1120 re-runs **agree** with the production run to the printed four decimals and **1093 differ**.
   - The test is a tolerance of 1.5e-4 on the logged values, not a bitwise comparison.
   - Fix: "(only 27 of the 1120 phase-diagram runs repeated on iREMB reproduce the production final m_z to the logged
     precision, |Δm_z| < 1.5×10⁻⁴; S6)".

2. **No source in the repository for the S5 seed check (supplementary:126, main:121).**
   - The values are seed 14154651, final m_z,Fe = −0.4427 and m_z,Gd = 0.1932, quoted in main:121 as "a single-seed run gave
     identical output on two of the machines".
   - The seed occurs only in `condense/supplementary_cuts.md`. I found no log or CSV with these values.
   - Fix: add the two logs, or cite where they are.

3. **Pointer errors.**
   - The Fig. S6 caption (supplementary:151) says the rates are set by γ_p and α_t "(main text, Sec. 3.1)". That is described
     in Sec. 2.2.
   - The Table S6 caption (supplementary:384) says "the grid values of the production runs … quoted in the main text differ",
     but the short main text no longer quotes those grid values. They are quoted in S6 (supplementary:132).
   - List of changes (list_of_changes_JMMM.tex, S15 entry) says S15 also holds "the fluctuation scale of the same-sign
     interval, the collapse-time ratio and the per-atom rendering values". In supplementary_short these are at the end of
     S14 (lines 443–447), and the main text correctly points to S14.

4. **Main Eq. (2) does not match the implemented noise strength (main:92).**
   - The paper writes D_i = 2π α_t k_B T_e/ħ.
   - The code uses `D_local = alpha_t*(1+alpha_t^2)*kb*T/(hbar*dts)` with `hbar = hplanck/MY_2PI`
     (src/fix_langevin_spin_ttm.cpp:255–259; the stock form is in src/fix_langevin_spin.cpp.patched:113–118).
   - The code therefore has 1/ħ, not 2π/ħ; it carries a (1+α²) factor; and it includes the 1/Δt of the discrete noise.
   - The 2π/ħ form appears to follow the LAMMPS documentation rather than the source. This breaks the project's own rule that
     another code's behaviour is described from its source.
   - Fix: write the implemented expression, or "D_i ∝ α_t k_B T_e(r_i,t)" with the exact discretized form in a footnote.

5. **The interval methods are not all as stated in Methods (main:125).**
   - Methods says paired comparisons use "exact McNemar tests with Newcombe intervals for the paired difference".
   - Table S3 intervals are Wald intervals. For example, η = 6 at the boundary cells, b = 13 and c = 1, gives exactly
     [−0.189, −0.051]; `SCANS_PLAN_2026-12-18.md` also specifies Wald.
   - Table S5 intervals are bootstrap intervals.
   - Consequence: in S12 (supplementary:267) and response:29, "the intervals exclude zero for η = 3" is a Wald interval, while
     the exact McNemar p for that comparison is 0.053.
   - Main:250 "(not resolved for η = 0, p = 0.22)" implies that η = 3 is resolved, although its exact p is above 0.05.
   - Fix: state the interval method per table, and say "η = 3: p = 0.053, η = 6: p = 0.040, uncorrected".

6. **The boundary-cell selection is described as exhaustive (supplementary:296, response:65).**
   - The text says "the five cells where P at 20 ps in the T=0-start diagram (S6) lies between 0.5 and 0.75".
   - In `lt_summary.txt` (A2, sign) nine cells meet that criterion. Besides the five used (1100/3, 2000/8, 2300/7, 2600/7,
     2900/8), they are 2300/8 (0.70), 2600/8 (0.60), 2900/5 (0.70) and 2900/6 (0.65).
   - Fix: "five of the cells…", and state how the five were picked.

7. **The S12 "quote" of the plan is a translation (supplementary:267).**
   - The quoted rule "GdFeCo AOS … is adequately described by a rigid lattice in this range" is a translation of the Korean
     plan text (REVISION_PLAN_2026-12.md:85).
   - Fix: mark it "(translated)", or paraphrase without quotation marks.

8. **Plan deviations in S11 are not stated.**
   - The pre-run plan (REVISION_PLAN:92–108) specified Ostler 2012 2TM values, 20 realizations and about 150 runs.
   - S11 used JA22 and VAMPIRE parameters (justified in the text) with 8 realizations and 96 runs; the drop in n is not
     mentioned.
   - Fix: add one sentence.

9. **The Introduction is internally inconsistent about Ma 2012.**
   - main:65 says that SPILADY's spin–lattice–electron model was "applied to laser-induced demagnetization of Fe films with a
     spatially uniform electron temperature". This is correct: Refs/Ma2012, Sec. IV, says "temperature is spatially
     homogeneous".
   - main:67 says "Three-temperature SLD has been demonstrated outside LAMMPS, for Fe with a spatially resolved electron
     temperature [Ma2012, Ma2016]". The demonstration in Ma 2012 is homogeneous, and Ma 2016 is in the repository only as an
     abstract (lit_check A1).
   - Fix: "formulated (Ma 2012) and implemented (SPILADY) with a spatially resolved electron temperature".

10. **The Fig. 10 caption calls ±10 T "the smallest opposing field in Ostler et al.'s simulations" (main:242).**
    - That is true of their Fig. 2 (10, 40 and 50 T) but not of their Fig. 5, which scans 0–60 T (Refs/ncomms1666, Fig. 5).
    - Fix: "the smallest opposing field of their Fig. 2".

11. **"Decreases monotonically" (Abstract, main:184, Conclusion, Highlights) hides the censored values.**
    - The statistic tested is "non-increasing" (99.3% of resamples), and d_c is censored (≤1) from 2000 K up.
    - Fix: say "non-increasing" once in Sec. 3.3, or add "(≤1, the smallest d run, from 2000 K up)" where the claim first
      appears. It is already there in Sec. 3.3, but not in the Abstract.

12. **"±" is undefined for τ (main:164; S14:344).**
    - The values ±0.049 and ±0.324 are the population SD over 20 runs; I reproduced them with ddof = 0.
    - Fix: say "(SD over runs)".

13. **The size-dependent tilt values come from the pulse-free runs, which the text does not say (S16, supplementary:503).**
    - The quoted means "0.677, 0.688 and 0.717 for N_side = 13, 16 and 18" are from the pulse-free runs (`ctrl_summary.txt`,
      A3).
    - The phase-diagram mean at N_side = 13 is 0.664, which is the value used elsewhere.
    - Fix: say which runs the values come from.

14. **Rule A5 in S16 is garbled (supplementary:484).** "flag any P that changes by more than 0.05 without the runs starting with
    |m_z,Fe| < 0.3" should read "…when the runs starting with |m_z,Fe| < 0.3 are excluded".

15. **Figure order.** Fig. 4 (`fig:single_fe`) is cited at main:131, before Figs. 2 and 3 (main:133). Elsevier expects
    figures to be cited in numerical order. Fix: cite Fig. 2 first, or move the single_fe float.

16. **Formatting.**
    - main_short.log has a 73 pt overfull hbox at the verbatim command block (main:98).
    - The Abstract is 246 words; check the JMMM limit.
    - The title is in sentence case in main_short and in Title Case in the response, cover letter and highlights. This is
      harmless, but the list of changes says "the title … unchanged".

17. **Statements traced only to figures or scripts, with no CSV or log.**
    - Three-temperature benchmark: "90% … at t = 3.0 ps" and "≈830–850 K" (main:133, :138). These are printed only by
      `gdfeco_threetemp_tuned.py`, and no log with the value was found.
    - LA front speed "≈49 Å/ps" (main:151; S8): only in the figure title written by `phase1_phonon.py`.
    - Precession "<10⁻² relative error over ≈25 periods" (main:131): not traced.
    - Fix: archive the printed values next to the figures.

18. **Literature that is in the repository only as an abstract (author's rule 9).** The lit check marks the following as
    abstract or metadata only:
    - Pankratova 2022 and 2025;
    - Ma 2016;
    - the abstract-level in-house codes (Perera, Aßmann).

    The manuscript's statements about them are generic, but under the author's rule the full texts of Pankratova 2022 and
    Ma 2016 should be obtained. Evans 2014 Eq. 15, Skubic 2008 and Strungaru 2021 (noise prescription, main:107) are backed
    by source-code locations recorded in lit_check (VAMPIRE `initialise_variables.cpp` l.391, UppASD `depondt.f90`
    l.143–144), not by PDFs in `Refs/`.

19. **The stock `fix_precession_spin.cpp` is not in the repository.** S17 (supplementary:509) cites the stock file for
    "gyro = 2μB/ħ". This is backed empirically by `field_larmor.txt`: 53.75 GHz/T = 1.92 × 27.99, a factor 2 above the
    model rate. The file and line are not archived. Suggest adding the line reference.

---

## Number trace table

Legend: M = matches, X = mismatch, N = no source found. Paths are relative to `paper/`.

| # | Claim (file:line) | Value in text | Source | Verdict |
|---|---|---|---|---|
| 1 | Phase diagram, P = 1.00 cells (main:184) | 16 cells | revision/longtail/results/eq_summary.txt PD-1 sign (counted) | M |
| 2 | d_c 800 K (main:184, Table S6) | 4.88 [4.53, 5.29] | eq_dc.csv | M |
| 3 | d_c 1100 / 1400 / 1700 K | 2.38 [2.17, 2.47]; 1.50 [1.38, 1.62]; 1.23 [1.00, 1.41] | eq_dc.csv | M |
| 4 | Non-increasing in resamples (main:184) | 99.3% | eq_summary.txt PD-2 (0.993) | M |
| 5 | Long dwell, 2000 K and up, d = 7–8 (main:184) | 0.40–0.70, 8/8 | eq_summary.txt PD-4 | M |
| 6 | Weak cells, Holm-adjusted smallest p (main:184, S16) | 0.07 (vs 0/40); 0.22 (vs 2/60) | field2_summary.txt (0.0695, 0.2223) | M |
| 7 | Weak cells, Fisher vs 0/40 (S16) | 0.33, 0.11, 0.033, 0.010 | field2_summary.txt | M |
| 8 | Weak cells, Fisher vs 2/60 (S16) | 1.0, 0.26, 0.097, 0.032 | field2_summary.txt | M |
| 9 | t_end d_c 800 / 1100 K (main:186) | 5.44 [5.00, 5.83]; 5.67 [4.78, 7.50] | eq_dc.csv | M |
| 10 | Read-out counts (main:186) | 959 / 807 / 2 | figure/eq_headline_stats.txt | M |
| 11 | Start-state ΔP, all rows (main:188, Table S5) | −0.054 [−0.081, −0.029], p = 10⁻⁴ | eq_summary.txt PD-3 | M |
| 12 | Table S5 rows (8 × 2 entries) | as printed | eq_summary.txt PD-3 | M |
| 13 | Headline 300 K start (main:164) | 17/20 sign, 11/20 t_end | eq_headline_stats.txt | M |
| 14 | τ_Fe, τ_Gd, ratio (main:164) | 0.51 ± 0.05, 1.15 ± 0.32, 2.26 [2.10, 2.49] | eq_headline_stats.txt (± = SD, ddof 0) | M |
| 15 | Fe/Gd crossing medians and ranges (main:164) | 1.33 (1.07–1.71), 3.10 (2.63–3.42) | eq_headline_stats.txt | M (but see M3) |
| 16 | Same-sign interval (main:164, Table S7) | 17/17, 1.03 ps; 3/17 at 0.05; depth 0.04; T=0: 20/20, 0.10 | results/eq_fm_compare.txt | M |
| 17 | σ = 1/√(3N_s) (main:164, S14) | 0.012 (Gd), 0.007 (Fe); ≈3σ, ≈8σ, 1.6σ | recomputed: 0.0123, 0.0071, 3.2, 8.1, 1.6 | M |
| 18 | Fig. 5 shading (main:169) | 0.76 ps, 1.38–2.90 ps | eq_headline_stats.txt | M |
| 19 | Per-atom panel values (S14:447) | (−0.01, −0.09), (−0.03, −0.04), (−0.63, +0.46) | figure/ovito_frames_eq/panels.txt | M |
| 20 | Pulse-start m_z (main:111) | +0.66, −0.49, 1280 runs; 27° | eq_summary.txt (+0.664, −0.490); eq_tilt_check.txt (0.891 → 27.0°) | M |
| 21 | Tilted-run exclusion (main:111, S16) | 12 of 1600; 8 with m_Fe < 0; max ΔP ≤ 0.05 | field2_summary.txt "Methods count" (12, 8, 0.047) | M |
| 22 | Tilt prediction (S16) | p = 0.90, 48 cells | eq_tilt_check.txt (0.895) | M |
| 23 | Pulse-free background (main:125) | 0/40 [0, 0.09]; pooled 2/60 = 0.03 [0.01, 0.11] | ctrl_summary.txt A1; field2_summary.txt | M |
| 24 | FDT test at 300 K (main:107, Table S9) | 0.7452 / 0.5492 vs 0.7455 / 0.5507; T_Gd 88 K; m_Gd 0.88 | fdt_summary.txt | M |
| 25 | NOFDT T_Gd / T_bath (main:107, S15) | 0.29–0.30 | fdt_summary.txt (0.289, 0.293, 0.304) | M |
| 26 | REF within 0.4%, PROD within 0.7% (S15) | — | fdt_summary.txt (max 0.4%, 0.67%) | M |
| 27 | Composition, 300 K start, 20 ps (main:201, Table S8) | 0.80–0.95; counts 17, 16, 18, 19, 19, 17, 16, 17 | eq_summary.txt C | M |
| 28 | Composition t_end (main:201) | 0.05 (x = 0.18) to 0.85 (x = 0.28) | eq_summary.txt C | M |
| 29 | Compensation x (main:201, S13) | 0.20; 0.255; 0.257 | eq_summary.txt; scans_summary.txt | M |
| 30 | Damping / anisotropy ranges (main:212) | 0.85–1.00; 0.70–1.00; smallest p = 0.23 | eq_summary.txt S | M |
| 31 | Damping at t_end (main:212) | 0.05, 0.25, 0.55, 0.50 | eq_summary.txt S | M |
| 32 | 80% power claim (main:212) | 0.85 → 0.40 | recomputed exact Fisher power, n = 20 + 20: 0.797 | M |
| 33 | Size (main:214) | 0.55, 0.70, 0.40; p = 0.51, 0.53 | eq_summary.txt Z; recomputed Fisher | M |
| 34 | Field P values (main:237, Table S11) | 0.50, 0.70, 0.55, 0.45, 0.73 with CIs | field2_summary.txt | M |
| 35 | Field paired tests (main:237, Table S12) | Holm smallest 0.31; +0.20 [+0.02, +0.36], p = 0.057; −0.28 [−0.49, −0.03], p = 0.052 | field2_summary.txt F1 | M |
| 36 | Field detectability (main:237, S17) | 0.20 (Holm), 0.15 (raw) | field2_summary.txt | M |
| 37 | Field zero arm vs PD cell (main:237) | p = 0.79; 12/24 and 8/16 | field2_summary.txt | M |
| 38 | Field t_end (main:237, S17) | 0.18–0.40; Holm smallest 0.38 | field2_summary.txt F3 (0.3814) | M |
| 39 | Larmor test (S17) | 53.75 GHz/T = 1.92 × 27.99 | longtail/results/field_larmor.txt | M |
| 40 | S17 start state | m_Fe +0.697 (min +0.555), net +0.023 ± 0.019 | field2_summary.txt F4 | M |
| 41 | E1 p values (main:153, Table S1) | 0.26, 0.29, 0.27, 0.83, 0.0002 | e1/ens_results/e1_ens_decision*.txt | M |
| 42 | E1 effect sizes (main:153, S10) | ≤5.0% slab, ≤9.6% front; four Welch intervals | e1_effect_sizes.txt | M |
| 43 | E1 depth ratio (main:153, S10) | 1.10 [1.06, 1.14] | e1_depth_ratio_ci.txt (1.1008, Fieller [1.0592, 1.1448]) | M |
| 44 | E1 front minima (main:153) | 0.25 vs 0.56 | e1_early_posthoc.txt raw minima (0.246, 0.558) | M |
| 45 | E1 T_e profile (S10:187) | 1460 / 380 / 719 K | ens_results/te_table_*_s21.txt at t = 0.1 ps (1462, 381, 718.7) | M |
| 46 | E1 early post-hoc (S10:209) | p = 0.052, 0.045 | e1_early_posthoc.txt | M |
| 47 | E2, cutoff 3.4 Å (Table S3 row 1) | −0.113 / −0.040 / −0.153 with p | e2/results/e2_summary.txt | M |
| 48 | E2, 3.0 Å, t_end and 20 ps (Table S3) | as printed | lt_summary.txt B1 | M |
| 49 | E2 boundary cells (Table S3 lower block, main:250) | −0.08 [−0.20, +0.04] … ; −0.12 [−0.19, −0.05], p = 0.002 | scans_summary.txt B2 pooled | M |
| 50 | E2 frozen-arm P ≥ 0.9 (S12, response) | 12 of 15 cells | lt_summary.txt B1 sign (counted) | M |
| 51 | E2 sensitivity runs (S12) | 80 runs, p = 0.15–0.75 | e2_summary.txt | M |
| 52 | E3 table (Table S2, all 12 rows) | P, peak T_e, T_l, \|m_Fe\|, same-sign counts | e3/results/e3c_summary.txt, e3c_cells.csv | M |
| 53 | E3 same-sign (main:190, S11) | 69/71 | scans_summary.txt E3c | M |
| 54 | E3 cutoff pairing (S11) | McNemar p ≥ 0.37; up to 3 of 8 | e3/results/e3_cutoff_mcnemar.txt | M |
| 55 | E3 T_e below 1000 K (S11, main:190) | 0.65–0.75 ps | runs/e3_VAMP_E{6,7}e+08*/te_t.csv (0.60–0.70 ps after the first logged step, ≈0.05 ps after pulse start) | M (approximately) |
| 56 | J1 test (main:111, S2) | ΔP +0.10 [−0.01, +0.21], p = 0.10; per-cell 0.600/0.625 etc. | revision/jtest/results/jtest_summary.txt (p = 0.096) | M |
| 57 | J1 conversion (S2) | 0.01769 eV; 0.4% lower | Radu Methods 2.835e-21 J = 0.017695 eV; ratio 0.9958 | M |
| 58 | S6 re-run agreement and changes | p ≥ 0.15; +0.011 [−0.010, +0.032]; 670 gained, 5 lost | lt_summary.txt A1, A4 (summed) | M |
| 59 | S6 d_c, T=0 start | 5.5 [5.3, 5.8], 2.7 [2.6, 2.9]; t_end 6.00 / 4.75 / 5.42 / 5.78 / 7.00 | lt_summary.txt A3 | M |
| 60 | S6 high-T_e return | 51 of 54 unswitched runs | lt_highte_diag.txt (54 unswitched recounted) | M |
| 61 | S13 / Table S4 counts | all rows | scans_summary.txt | M |
| 62 | Table S8 T=0 reference "(4/20)" and R8 test | 4/20; +0.14 [+0.03, +0.25], p = 0.029 | r8_summary.txt | M |
| 63 | S1 drift | 5.7×10⁻⁵ | s1_energy/s1_summary.csv | M |
| 64 | S8 energy | 0.029 eV, 1.2×10⁻⁶ | revision/tests/s8_phonon_energy_check.log (≈0.028 eV) | M |
| 65 | S4 shell fractions | 96.8 / 2.6 / 0.6% | recomputed closed form | M |
| 66 | J(r) re-derivation (main:117) | u1 = 0.6458, J2 = 0.4050, J3 = 3.1677 Å; old example gives 66% | recomputed: J(r1) = 1.000; old (0.2171, 1.841) gives 0.661 | M |
| 67 | S9 Curie curve | 0.83 at 300 K; < 0.1 by 900 K | phase1_2_curie.csv | M |
| 68 | Single Fe end state (main:149) | \|m\| ≈ 0.896, m_z ≈ 0.067 | single_fe_dynamics.csv (last row) | M |
| 69 | Radu experiment (main:164) | 83 K, 25%, τ_Fe 100 fs, ratio ≈4; α = 0.05 | Refs/nature09901.pdf | M |
| 70 | Ostler model (main:111, :235) | γ_Fe = 1.05 γ_Gd; α = 0.01; 0 K start; ≈8 T at 10 ps (Fig. 5) | Refs/ncomms1666.pdf (8 T read from the figure, not the text) | M |
| 71 | References | 31 → 61 | old PDF (31); main_short (61, all cited) | M |
| 72 | S5 cross-machine wording | "27 of the 1120" | lt_summary.txt:64 (27 = runs that agree) | X (wording; Minor 1) |
| 73 | S5 seed run | 14154651, −0.4427, 0.1932 | — | N |
| 74 | 3T benchmark | 3.0 ps; 830–850 K | figure / script only | N |
| 75 | LA speed | 49 Å/ps | figure title only (phase1_phonon.py) | N |
| 76 | Precession error | < 10⁻² over ≈25 periods | not traced | N |

---

## Items checked and found fine

- **Pre-registration by commit order, for every plan except E1:**
  - SCANS_PLAN (a62807a, 12-18 11:20) precedes the scan results (0b1ecbc, 12-19).
  - R8 plan (3919e2b) precedes the R8 results (c52717c).
  - EQ_PLAN (9e58cd4, 12-19 17:27) precedes the EQ results (2bf6eb0, 12-21).
  - CTRL_PLAN (584ee3d, 12-21 14:19) precedes the CTRL results (1492776, 12-22).
  - FIELD2_PLAN (d900f71, 12-22 12:57) precedes the FIELD2 results (84324f1, 12-23).
  - REVISION_PLAN (ee43e58, 12-08 12:32) precedes the E2 and E3 results.
  - Main Sec. 2.7 states the right caveat: there are no start times, only commit order.
- **Production FDT setting:** `lt_eq.py` and `lt_r8.py` assert `MOMENT_CORRECTION and MOMENT_FDT` and write `mu_fdt` into the
  input. The custom thermostat applies the √(μ_i/μ_ref) pre-scale (src/fix_langevin_spin_ttm.cpp:264). The base-class
  methods are virtual in `fix_langevin_spin.h.patched`. The moment-scale hook is in `fix_nve_spin.cpp.patched`.
- **Literature checked against the PDFs in `Refs/`:**
  - Radu: 83 K, ±0.5 T, τ values, 25%, α = 0.05, J and μ values, anisotropy 0.807246e-23 J = 5.0384e-5 eV.
  - Ostler: γ ratio, α = 0.01, J_FeGd = −1.09e-21 J = −0.006803 eV, Fig. 5 field-versus-read-out-time description, 0 K start.
  - Ma 2012: uniform-T_e application, Suzuki–Trotter integration.
  - Hellsvik 2019: SLD method in UppASD.
  - The VAMPIRE 2TM defaults have file and line references in `twotm_params_sources.md`.
- **Response letter:**
  - Each reviewer point gets a direct answer, and the "benefit for AOS not demonstrated" caveat is stated.
  - All quoted manuscript phrases occur verbatim in main_short or supplementary_short: the Abstract opening, "treat the lattice
    as rigid", the Fig. 1 caption phrases, "As a qualitative demonstration of the lattice-strain capability", "to our
    knowledge", the Sec. 3.2 title and "rigid lattice adequate in this model".
  - The old-manuscript phrases it says were removed exist in the first submission and are absent now. There is no "unique"
    or "structurally" in the short files.
  - Section, figure and table pointers in the response and cover letter resolve correctly (Sec. 6 = Code availability;
    Fig. 10 = field; Tables S1–S12; Figs. S1–S12).
- **Caveat consistency:**
  - Conclusion, Highlights, response and cover letter all state that effects up to about 0.2 are not excluded for the moving
    lattice, and that no field effect is resolved, with a power statement.
  - Only the Abstract is stronger (M2).
- **Compilation:** all six PDFs are newer than their .tex files. There are no undefined references or citations and no
  missing figure files. No root-level PNG duplicates shadow `figure/` files.
- **Authors and funding:**
  - Authors, affiliations and acknowledgments are identical in main and SI, including NRF RS-2026-25502724 and
    RS-2025-25463492, DGIST 26-SR-01, and the J.-W.K. grants.
  - The code commit 91d4111 is consistent across main, SI and the response.
  - The generative-AI declaration is present in both main and SI.
- **Highlights:** all five are within 85 characters (71–84).
- **Run counts:**
  - 1280 + 120 + 160 + 80 = 1640, and 1640 − 40 field runs = 1600.
  - 120 + 160 + 40 + 40 + 400 = 760.
  - 12 cells × 8 = 96.
  - 36 FDT runs; 80 pulse-free runs; 300 FIELD2 runs.
