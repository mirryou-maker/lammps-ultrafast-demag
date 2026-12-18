# Independent review of the JMMM revision (MAGMA-D-26-01968), 2026-12-18

Scope: an independent read of paper/main.tex, supplementary.tex, response_to_reviewers_JMMM.tex, cover_letter_JMMM.tex and highlights.tex, checked against the revision code and ledgers (paper/revision/{e1,e2,e3,jtest,longtail}, phase2_ledger_h98.csv, raw_h98/, raw_iremb/, gdfeco_switching.py, phase2_campaign.py, gdfeco_supp_studies.py, v2_final_analysis.py, REVISION_PLAN_2026-12.md). Nothing was edited or run except short read-only Python recomputations.
Line numbers refer to the current files. Main-text Discussion/Limitations, Conclusion and Abstract are each a single long line (main.tex:46, :248, :254).

---

## CRITICAL (fix before resubmission)

### C1. E3 (Supplementary S11) uses the second-neighbour artefact that S12 diagnoses
- E3 runs a moving Morse lattice with the production exchange, cutoff 3.4 Å and the η=0 shape: `paper/revision/e3/results/runs/*/in.e3` lines 9-12 (`pair_style hybrid/overlay morse 6.0 spin/exchange 3.4`, J3=3.1677). The input comes from `e2.build_input(..., "live", p.eta, ...)` in `e3_gdfeco.py:97`, with no cutoff change.
- S12 (supplementary.tex:302) shows that this setup lets second-shell pairs (3.6 Å) cross 3.4 Å in a moving lattice. There J(3.4 Å)/J(r1)=0.78 for η=0 (I recomputed 0.777), and the effect was ΔP=-0.113 (p=3e-6) at t_end in E2 (`e2/results/e2_summary.txt`). The E3 lattice is hotter at the end (377-513 K, Table S2) than the E2 live arms at 20 ps (302 K), so more pairs would cross.
- S11 states the opposite (supplementary.tex:251): "The exchange is the production J(r) and does not depend on strain, so the lattice acts as a heat reservoir only." The code shows this is not true.
- Consequence: the threshold, the 69/74 same-sign result and the "switching above 2000 K" statement all come from a model the authors themselves call an artefact. These results are quoted in the Abstract-level response items 3 and (c), main.tex:190 and Limitation (ii). The bias probably lowers P, so "switching persists" may still hold, but the reported thresholds and P values cannot stand as they are.
- Fix: re-run E3 with cutoff 3.0 Å (96 runs, see R1), or at least state the artefact and re-run the cells that support the claims.

### C2. S2 (damping/anisotropy) reports n=20 per point; the data have n=14-16
- Ledgers: `paper/raw_h98/s2_ledger_w0..w5.csv` hold 120 rows, but `gdfeco_supp_studies.py` (stage_s2) planned 160 jobs (2 params × 4 scales × 20). The workers w6 and w7 are missing everywhere in the repository.
- Recount (dedup as in `v2_final_analysis.analyze_s2`): α ×0.5 0/16, ×0.75 8/14, ×1.0 16/16, ×1.5 14/14; K ×0.5 16/16, ×0.75 14/14, ×1.0 15/16, ×1.5 14/14.
- The P values in Table S2 match these counts (0.57=8/14, 0.94=15/16), so the probabilities are right but n is wrong. The wrong n appears in:
  - main.tex:212 ("n=20/point")
  - main.tex:229 (caption, "n=20/point")
  - supplementary.tex:82 ("n=20 per point")
  - supplementary.tex:87 (Fig. S2 caption)
  - S0 (supplementary.tex:47)
- The Wilson CIs in Fig. S2 are computed with the true n, so the figure itself is consistent. Only the stated n is wrong.
- Per the project rule, report this to the user. Either find the missing 40 runs or state n=14-16. R2 would replace these runs in any case.

### C3. The E2 "at most 0.01" headline depends on a post-hoc read-out at which most cells are saturated, and it contradicts the authors' own pre-stated rule at the planned read-out
- The pre-stated rule (REVISION_PLAN_2026-12.md:85): if every η difference lies inside its CI, conclude "rigid lattice adequate". The planned read-out was the production criterion at t_end.
- With the corrected 3.0 Å cutoff at t_end (Table S3 row 2):
  - η=3: ΔP=-0.050, CI [-0.097,-0.003]
  - η=6: ΔP=-0.053, CI [-0.101,-0.006], p=0.040
  - Both CIs exclude 0. By the pre-stated rule, the outcome at the planned read-out is not "no difference".
- The null result appears only after two post-hoc changes made together: cutoff 3.4→3.0 Å, and read-out t_end→20 ps (S12 calls the second post-hoc, supplementary.tex:306).
- At 20 ps, 8-9 of the 15 cells have identical outcomes in both arms (P=1.00 or 0.10/0.00 floor). My recount from `longtail/results/lt_merged.csv`:

  | criterion | η | informative cells | pairs | ΔP |
  |---|---|---|---|---|
  | sign | 0 | 6 | 120 | 0.000 |
  | sign | 3 | 7 | 140 | -0.021 |
  | sign | 6 | 7 | 140 | +0.007 |
  | t_end | 0 | 9 | 180 | -0.061 (p=0.22) |
  | t_end | 3 | 8 | 160 | -0.094 (p=0.053) |
  | t_end | 6 | 10 | 200 | -0.080 (p=0.040) |

  Pooling over 300 pairs therefore dilutes ΔP and narrows the CI.
- The grid also no longer covers the 20-ps boundary. At 20 ps the frozen boundary for T_e0≥1100 K is at d≈2-3, and the only remaining loss of switching is at d=7-8 (S6). E2 sampled d=4-6. The plan's d grid was {4,6,8} (REVISION_PLAN:73); d=8 was replaced by d=5, and this is not disclosed.
- The response says (response_to_reviewers_JMMM.tex:63): "The conclusion, which matches the outcome we had stated in advance for the case of no difference". This is misleading: the match holds only under the post-hoc read-out.
- Fig. R1e shows the 3.4 Å/t_end and the 3.0 Å/20 ps results, i.e. two changes at once. It omits the 3.0 Å/t_end row, the one that shows the residual effect.
- Fix: reword (see M1), add per-cell and informative-cell numbers, and preferably run E2 at the cells that are informative at 20 ps (R5).

---

## MAJOR

### M1. Inconsistent and overstated E2 numbers across documents
Table S3 (supplementary.tex:313-318) at 20 ps gives:
- max|ΔP| = 0.017 (η=3, |m_z|>0.2 criterion, CI lower limit -0.051)
- with the sign criterion: max 0.010, CI within ±0.040

Each document states:
- Abstract (main.tex:46): "at most 0.01 (95% intervals within ±0.04)". False for the |m_z| criterion; true only for the sign criterion, which is not named.
- Limitation (i) (main.tex:248): same wording.
- Conclusion (main.tex:254): "at most 0.01".
- Highlights (highlights.tex:19): "at most 0.01".
- Cover letter (cover_letter_JMMM.tex:24): "at most 0.01 (95% intervals within ±0.04)".
- Response, summary item 2 (response:31) and (d)(2) (response:67): "at most 0.01".
- Response (b) (response:63): "at most 0.017 for every slope and criterion (all p≥0.44)". Correct, but contradicts the summary item in the same letter.

The cover letter (line 30) also says "in a GdFeCo model lattice motion leaves the switching probability unchanged". That omits the t_end reduction (C3).

Suggested wording: "Judged at 20 ps, lattice motion changes P by at most 0.02 (all p≥0.44; most cells are saturated). At the production read-out, a reduction of 0.04-0.05 remains (p=0.04-0.22), consistent with slower recovery."

### M2. E1 "bound" language: q95 of the null is a detection threshold, not an upper bound on the effect
- The Abstract (main.tex:46), main.tex:153, the Limitations, highlights.tex:17 ("lattice motion alters demagnetization <7%"), cover letter:23 and response:47/67 say that lattice motion changes ⟨|m|⟩ by "less than ≈4% (slab) / 6-7% (front)".
- The source is q95 of the permutation null (Table S1: 0.0100, 0.0354, 0.0102, 0.0332, divided by the demagnetization depth A = 0.256, 0.537/0.551). These numbers are correct arithmetically (3.9%, 6.0-6.6%).
- But a true effect equal to q95 would be detected only about half the time. With 8 realizations, "not detected" does not bound the effect at q95.
- Fix: give a CI on the effect, e.g. bootstrap or permutation-inversion CI for ΔA (secondary statistic: slope-frozen ΔA = -0.0001 slab, -0.0136 front, p=0.98/0.23), or phrase it as "differences smaller than ≈4% would not have been detected".
- The slope-vs-flat arm also differs in the static exchange model (three-shell vs NN-only), as S10 admits for t<0.5 ps. The "flat" arm is not a pure "strain modulation off" control.

### M3. E1 "flat" arm may carry the same cutoff-crossing artefact as E2
- `e1/e1_slab.py:35`: flat arm cutoff 2.70 Å; the bcc second shell is at 2.8665 Å.
- Recomputed: J_flat(2.70)/J_flat(r1) = 0.98, so a second-shell pair compressed by only 0.17 Å interacts at almost full strength.
- The front region is heated well above 300 K, which could make such crossings non-negligible. The slope arm (cutoff 3.4 Å, third shell at 4.05 Å) is not affected.
- This could mask or create a slope-vs-flat difference (note the post-hoc early p=0.045, flat demagnetizing more).
- Fix: report the time-averaged coordination within 2.70 Å for the flat arm (needs a short diagnostic run, R9). If it is above 8, move the cutoff or caveat the result.

### M4. Composition, damping, size and field claims judged at t_end=4.8 ps are still presented as physical results
- The authors' own S6 shows that t_end misjudges outcomes: 670 of 1120 runs change from unswitched to switched by 20 ps.
- The damping collapse "P=0.00 at ×0.5 α_t" is presented as "physically expected", "monotonic, physical damping dependence" (Abstract main.tex:46; main.tex:212; Conclusion main.tex:254). main.tex:212 also concedes that "part of the collapse ... may be a read-out-time effect". A claim the text itself suspects of being an artefact should not appear in the Abstract and Conclusion.
- The composition collapse at x≥0.28 (Gd-rich, i.e. more slow Gd) is the same type of risk.
- System-size "fully converged and not subject to residual finite-size bias" (main.tex:214, S3) and field insensitivity are tested only at the saturated headline cell (P=1.00). A test at a saturated cell cannot detect a bias. A 10 T opposing field judged after only 4.8 ps is also a weak insensitivity test.
- Fix: R2-R4 and R6, or remove these items from the Abstract, Conclusion and Highlights and state them only with the t_end caveat.

### M5. "Centered on angular-momentum compensation" is not computed anywhere
- Claimed in Abstract (main.tex:46) and Conclusion (main.tex:254); main.tex:201 says the window "brackets" compensation.
- No compensation composition is computed in main/SI or in the scripts (grep finds no calculation). `v2_final_analysis.py:135` simply shades x=0.20-0.24 as "near ang.-mom. compensation".
- With equal g, T=0 compensation of this model is x = μ_Fe/(μ_Fe+μ_Gd) = 1.92/9.55 = 0.201. That is at the edge of the P=1 window (0.20-0.26), not its centre.
- Fix: compute the compensation point of the model at 300 K (equilibrium sublattice M(T) as a function of x), or drop "centered".

### M6. Production runs start from a T=0 perfectly ordered spin state; only E3 equilibrates
- `gdfeco_switching.py:199` sets s_z=±1 and the schedule starts with the pulse at step 0. There is no 300 K pre-equilibration; the equilibrium at 300 K is about |m_Fe|≈0.69, |m_Gd|≈0.5 (lt_summary A4 last-2-ps values).
- E3 equilibrates first (5 ps at α=0.1, then 2 ps at α=0.01, `e3_gdfeco.py`), so the step-profile and 2TM comparisons differ in initial state as well.
- main.tex:111 says only "Starting from antiferromagnetically aligned sublattices".
- A demanding reviewer will ask about this because it changes the demagnetization amplitude and the timing.
- Fix: disclose it, and ideally run R8.

### M7. "Matching the Radu/Ostler VAMPIRE-based methodology exactly" (main.tex:111, main.tex:248)
- The production model differs from Ostler et al. in several ways:
  - prescribed three-stage step profile rather than a 2TM
  - no pre-equilibration
  - fcc random alloy with re-derived J(r)
  - read-out at 0.8d ps
- "Exactly" is an overclaim. "Following the frozen-lattice approximation of" would be accurate.

### M8. γ_p to G_ep conversion: S11 does what Sec. III A calls misleading, and what the plan said not to do
- main.tex:133: "Converting γ_p to SI ... is not a direct unit conversion ... we report γ_p in its native LAMMPS metal units here rather than give a possibly misleading SI number."
- S11 (supplementary.tex:251; `e3_gdfeco.py:19-21, 64`) maps G_ep = 3nk_Bγ_p⟨1/m⟩ by formula.
- REVISION_PLAN_2026-12.md (E3 parameters) planned to calibrate γ_p against the T_e/T_l relaxation time and "not by unit conversion".
- Fix: either show that the calibration holds (compare the E3 T_e(t)/T_l(t) relaxation with the analytic 2TM for the given G_ep; the data exist in te_t.csv/tl.txt) or reconcile the two statements.

### M9. E3 same-sign ("transient FM") result: specificity and wording
- `e3/results/e3_runs.csv` recount:
  - 69 of 74 sign-reversed runs have fm_ps>0. Correct.
  - 11 of the 22 non-reversing runs also have a same-sign interval. Not reported, and it weakens the reading of the same-sign interval as a switching signature.
- The response (line 59) says "a same-sign interval lasting 0.1-1.7 ps". Those are cell means; individual durations range from 0.016 to 2.10 ps.
- The same-sign threshold is |m_z|>0.02 (Table S2 caption), close to the noise level near a zero crossing.
- VAMP threshold is not bracketed: 6/8 already reverse at the lowest energy, 3×10^8.

### M10. Novelty statement needs primary-source verification
- main.tex:65: "to our knowledge, no published code combines a spatially resolved electron-temperature grid, a moment-consistent thermostat for several magnetic species, and a symplectic SLD integrator with general interatomic potentials".
- SPILADY (Ma 2012/2016: spin-lattice-electron with local T_e, SLD with EAM) and UppASD-SLD may meet two or all three conditions.
- The response promises (pending, response:83) a list of removed uniqueness statements, but that list is not filled.
- Per checklist item 9, record which primary text (section) was checked for each code before keeping this sentence.

### M11. Reviewer adequacy: the revision's new evidence mostly shows the lattice does not matter
- Reviewer 1's point is that the manuscript "does not show the need for spin-lattice". The new results say:
  - E1: lattice motion and strain-J have no detectable effect.
  - E2: no effect at 20 ps (a small effect at t_end).
  - E3: needs a moving lattice only as a heat sink, and with C1 it is not clean.
- The only positive result (E1 local T_e) concerns the depth resolution of T_e. A rigid-lattice ASD code with a depth-resolved 2TM could provide that too (the slope-vs-frozen comparison shows it does not need the lattice).
- So the reviewer's closing objection ("better as an internal push or preprint") is answered only by the "LAMMPS implementation" argument.
- The response should say this openly (it partly does). It should also make the positive LAMMPS-specific case more concrete: general and ML potentials; heat-sink and substrate geometries where a moving lattice is needed for energy flow (E3's own argument, response:59, "with a frozen lattice the electrons have nowhere to put their energy"). Otherwise a demanding reviewer will repeat the objection.

---

## MINOR

1. main.tex:186: "a broad region of T_e0≲1400 K and d≳5-6 sustains P≳0.85". The production ledger gives 1100/d5 0.80, 1400/d6 0.70, 1400/d8 0.80, 800/d6 0.45 (lt_summary A1 P_prod column). Reword.
2. d_c definitions are mixed: the production d_c in main.tex:186/S6 is grid-based ("7 at 800 K"), while the 20-ps d_c (5.5, 2.7) is interpolated. The re-run t_end interpolated value at 800 K is 6.0 (lt_summary A3). Compare like with like.
3. "Decreases monotonically" (Abstract, main.tex:188, Conclusion): only 800→1100→≤2 is resolved; from 1400 K up, d_c sits at the grid floor (d=1 not re-run). "Non-increasing" (S6 wording) is accurate. The Abstract also omits the remaining long-dwell reduction at T_e0≥2000 K, d=7-8 (P 0.50-0.80), which is effectively an upper boundary.
4. jtest (main.tex:111): "equilibrium sublattice magnetizations at 100-250 K differ by ≤3×10^-3". At 300 K, the production base temperature, they differ by 0.038/0.028, and by up to 0.16 at 500 K (`jtest/results/jtest_summary.txt`). The 300 K row is also non-monotonic (mFe 0.489 at 300 K < 0.541 at 400 K), which suggests incomplete equilibration. Report the full range or explain it.
5. Pre-registration evidence: `e1_ens_decide.py` and the E1 results were first committed together (git 13d4fa9, 2026-12-09 09:45). The S10 timestamps (2026-12-08 16:15/20:10/22:10 KST) are not verifiable from git. Give the evidence (file hash or log) or soften to "fixed before the runs (file timestamps)".
6. E1 design deviations from REVISION_PLAN are not disclosed: 10-20 seeds planned vs 8 run; 2-3 thicknesses and a "magnetoelastic echo" analysis planned, not done; a spin+lattice NVE check planned, only lattice-only S8 done. E3: 20 reps planned vs 8; Ostler 2012 parameters planned vs JA22/VAMP. These are not misreports, but do not present the decision rule as stronger than it was.
7. Fig. R1(d) caption: the minima are "at 0.50 and 0.30 ps"; `e1_early_posthoc.txt` gives the raw ensemble minima at 0.46 (frozen) and 0.33 ps (uniform). Check against the plotted frames.
8. Response, \pending items still open: reference count ("70 cited keys now"; main.tex actually cites 61 keys, all present as bibitems), LAMMPS PR status, and the locations of removed uniqueness statements (response:41, :75, :83).
9. Abstract is 344 words (JMMM normally asks for a much shorter abstract; check the guide). Missing space ".These" (main.tex:46). "Quantitatively validated platform" is strong given that the GdFeCo T_e is prescribed.
10. "20 ps after the pulse" (response:31, cover letter:24): the runs last 20 ps from pulse onset (lt_campaign.py:48). Say "at t=20 ps".
11. main.tex:117 justifies the 3.4 Å cutoff as "between the first and second neighbour shells to restrict coupling to nearest neighbours". Add that this holds only for a frozen lattice (S12).
12. The 3.0 Å cutoff for η=0 cuts J at 0.93 J1 (recomputed J(3.0)/J1=0.93). This is a force/energy discontinuity in the moving lattice, and the time-averaged coordination of 11.997 shows that some nearest-neighbour pairs drop out. It is small, but mention it, or use a smooth taper if the runs are repeated.
13. The headline "transient FM 20/20" and τ values (main.tex:166) were not re-audited here (tau_trajectories). They were not changed in the revision.
14. E1 front-region minima: the text says ≈0.25 vs ≈0.56 and the caption arrow says ≈0.31. Consistent with the raw minima (0.246/0.558) to rounding. OK.

## Numbers checked and found consistent

- S6/main III C: 1120 runs; pooled ΔP=+0.011 [-0.010,+0.032], p=0.359; 27/1120 bit-identical; cell-wise p≥0.15; 670 gained / 5 lost; d_c 5.50 [5.27,5.75], 2.67 [2.53/2.56,2.91]; non-increasing in 2000/2000 bootstrap resamples; t_end d_c 6.0, 4.75, 5.42, 5.78, 7.0, none ≥2300.
- High-T_e unswitched runs: 192 = 106 never + 80 returned (58 ≥0.5 ps, 22 brief) + 6 Fe-unstable; 102 at 800-1400 K; 4 at 2900 K. The 54 unswitched runs at T_e0≥2000 K, d=7-8 split into 51 returns + 3 Fe-unstable. Per-cell P 0.50-0.80 (0.95 at 2000/7); median hold 0.68-5.60 ps; late holds 10.6-16.5 ps.
- Production t_end d_c (grid): 7/5/6/6, none ≥2000 K; headline P=1.00 by both read-outs.
- Table S3 entries; B2 (frozen 3.4 vs 3.0 Å: ΔP=-0.040, p=0.18); coordination 12.37/11.997; T_l 302 K at 20 ps, 363-577 K at t_end; E2 sensitivity p=0.15-0.75; first-version ΔP -0.113/-0.040/-0.153.
- E1 Table S1 values, post-hoc p values, and the 3.9%/6.0-6.6%/10.3% ratios.
- E3 Table S2 vs e3_summary.txt; 74 reversed, 69 with same-sign interval.
- J test: 0.600/0.625, 0.325/0.475, 0.750/0.875; ΔP=+0.100 [-0.007,+0.207]; McNemar p=0.096.
- Composition 16/20, 20×4, 15/20, 4/20, 0/20; size 20/20 ×3; field 9/10, 10/10.

---

## Remaining computation (prioritized)

Cost basis is measured wall time per run on iREMB (Haswell, 1 core, from the ledgers):
- frozen 8788-atom run to 20 ps: median 5300 s ≈ 1.5 h
- E2 live run to 20 ps: median 10750 s ≈ 3.0 h
- E3 run: median 14300 s ≈ 4.0 h

40 iREMB cores ≈ 1000 core-h/day. Workstations add capacity.

| # | Run | Why | Size | Cost |
|---|---|---|---|---|
| R1 (must) | E3 repeated with exchange cutoff 3.0 Å, same seeds | C1: the current E3 contains the diagnosed artefact | 96 runs (or ≥ the 6 JA22 + 3 VAMP cells used in claims) | ≈ 380 core-h |
| R2 (must) | Damping/anisotropy scan to 20 ps, n=20 complete, sign + prod criteria | C2 (n=14-16) and M4; the damping claim is in Abstract/Conclusion | 160 runs | ≈ 240 core-h |
| R3 (must, if the composition claim stays in the Abstract) | Composition scan x=0.18-0.32 to 20 ps | M4; Gd-rich collapse may be a read-out effect | 160 runs | ≈ 240 core-h |
| R4 (should) | Field: 0, 0.5 T, 10 T opposing to 20 ps (ideally at a non-saturated cell too, e.g. 1100 K d=3) | M4; a 10 T opposing field acting for 4.8 ps is a weak test | 60 runs (+60 at boundary cell) | ≈ 90-180 core-h |
| R5 (should) | E2 at cells that are informative at 20 ps: e.g. 1100 K d=3; 800 K d=5,6; 2300/2600 K d=7,8; arms frozen, η=0, η=6; pre-register the rule before running | C3; tests the lattice where P is not saturated | 6 cells × 20 × 3 arms = 360 runs | ≈ 120×1.5 + 240×3 ≈ 900 core-h |
| R6 (should) | System size at a boundary cell (1100 K, d=3, 20 ps; 8788 exists in campaign A) at N=16384, 23328 | M4: the convergence test at a P=1 cell is uninformative | 40 runs | ≈ 1.5×(1.86+2.65)×20 ≈ 135 core-h |
| R7 (optional) | Extend a subset to 50 ps: d=2 at T_e0≥1400 K and d=7-8 at T_e0≥2300 K | late returns after 10-16 ps holds exist; the d=2 switching is a new claim | e.g. 6 cells × 20 = 120 runs | ≈ 450 core-h |
| R8 (optional) | Pre-equilibrated (300 K) initial state, step profile, 3-4 cells (e.g. 1100 K d=3, 6; 2300 K d=2, 8) | M6 | 80 runs | ≈ 150 core-h (+ equilibration) |
| R9 (cheap) | E1 flat arm: time-averaged coordination within 2.70 Å (one or two diagnostic runs, or from dumps if present) | M3 | 1-2 runs | < 10 core-h |

Must items R1-R3: ≈ 860 core-h ≈ 1 day on the 40 iREMB cores (plus queue). Adding R4-R6 brings the total to ≈ 2.2k core-h ≈ 2-3 days.

Analyses, no new runs:
- Informative-cell / per-cell tables for E2 (C3).
- Effect CIs for E1 (M2).
- A 2TM relaxation check for the E3 G_ep mapping (M8).
- Model compensation composition from equilibrium runs (M5; small: about 8 compositions × 1-2 equilibrium runs).

Considered and judged unnecessary:
- Re-running the full 8×8 at 20 ps including d=1: d=1 would only sharpen the "≤2" bound. Low value.
- More E1 realizations: the verdicts are clear-cut (p=0.0002 vs p≥0.26). Better effect CIs (M2) come from analysis, not more runs, unless a tighter equivalence bound is wanted (then 8 more per arm, ≈ 32 runs).
- J-test at 20 ps: the 0.4% J difference and its cells no longer bear on any claim.
- Repeating E2 at 3.4 Å or with more η values: the artefact is understood.
- Re-running the set-O phase diagram, τ or headline trajectories: unaffected by the read-out issue (headline P=1 by both read-outs).
