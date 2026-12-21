# Independent review of the JMMM revision (MAGMA-D-26-01968), 2026-12-21 (b)

Scope: paper/main.tex (and main.pdf), supplementary.tex, response_to_reviewers_JMMM.tex, cover_letter_JMMM.tex,
highlights.tex, the pre-stated plans (EQ, R8, SCANS), and the results, ledgers and scripts under paper/revision/.
I did not read the earlier review or paper/old/. Recomputation scripts: scratchpad `chk1.py`–`chk5.py` (outside the repo).

## Summary verdict

**Recommendation: major revision. The paper is close, but not ready to resubmit as it stands.**

The bookkeeping is unusually good. Almost every number I checked in the abstract, results, SI tables and response
letter matches the summary files and ledgers: the 8x8 EQ table, the d_c values and intervals, the McNemar/Fisher
p-values, Wilson intervals, the E1 Welch intervals, the E2/B2/E3c tables, and the J-test. The pre-stated rules were
followed and the unfavourable outcomes are reported (field dependence, non-adequacy of the rigid lattice at the
boundary cells, the shallow same-sign interval).

Four problems remain. Each would draw a referee objection.

1. The title-level "fluctuation–dissipation-correct" claim has no data in the manuscript or the SI.
2. The new 300 K-start protocol has no pulse-free baseline, and the ledgers suggest that thermally activated
   reversal of the small cell contributes to P.
3. The response letter claims more for S12 than S12 shows.
4. The field and same-sign-interval interpretations have physics problems.

Several definitional inconsistencies also need fixing: "pulse end" vs t_end, "20 ps after the pulse" vs "after the
pulse start", section numbering, and the meaning of "opposing".

## Critical issues (must fix before resubmission)

**C1. The FDT correction is asserted but not shown.**
- main.tex:107 says "We verified this is required … the heavier sublattice is driven anomalously cold … a direct,
  quantitative … violation". main.tex:65 adds "as we verify explicitly". Highlight 2 (highlights.tex:16) says the
  noise "restores equilibrium".
- No figure, table or number for this test appears in main or SI. The `\includegraphics` list contains no
  mu_fdt on/off equilibrium test. `fig5b_moment_correction_validation.png` exists in paper/figure but is not used.
- This is the central methodological claim of the paper and appears in its title. Add the sublattice temperature
  (or ⟨m⟩ vs the analytic or one-species reference) with and without mu_fdt, with numbers and uncertainties, to the
  SI. Otherwise soften the claim.

**C2. There is no pulse-free baseline for the 300 K start, and the ledgers suggest background thermal reversal.**
- From eq_ledger_w*.csv + r8_ledger_w*.csv (chk1/chk2/chk4):
  - At the pulse start, Fe has m_z < 0 in 8 of the 1280 PD runs: the order was already reversed or strongly tilted
    after the 7 ps preparation.
  - 17 of 1640 runs have m_Fe,start < 0.3. They include S/K rep 4 (m_Fe = −0.010, m_Gd = +0.0005) and S/alpha
    rep 10 (0.056/−0.027). For these the sign reference of both criteria is essentially arbitrary
    (`classify_switching` and `sw_sign` in lt_eq.py compare with the single pulse-start sample).
- Weak-pulse cells switch from the 300 K start but hardly at all from T = 0:
  - 800 K, d = 1–4: P = 0.10, 0.05, 0.15, 0.15 from the 300 K start.
  - Campaign A (T = 0) at 800 K, d = 2–4: 0.00, 0.00, 0.05.
  - 1100 K d1 and 1400 K d1 also give 0.05 and 0.10.
- Several of these runs have Fe still at m_z ≈ 0.5–0.7 at t_end and are reversed by 20 ps. Examples: 800 K d1
  rep 4 (0.68 → 0.54 → −0.50) and 1100 K d1 rep 6 (0.74 → 0.49 → −0.66).
- The J-test (jtest_summary.txt) supports this. It shows single-run equilibrium m_z at 300–500 K dominated by
  collective tilting, with a sign flip at 500 K. The manuscript says so itself at main.tex:111.
- Consequences:
  - (a) Part of P from the 300 K start may be pulse-independent thermally activated reversal of the 4.7 nm cell.
  - (b) The near-boundary comparisons are confounded. The size test is affected because the spread of the start
    state shrinks strongly with size: sd(m_Fe,start) = 0.080, 0.029, 0.018 for N_side = 13, 16, 18, so the
    reversal barrier differs with size. The field test is affected because the Zeeman term is already on during
    the 7 ps preparation: at 10 T the start state is m_Fe = 0.57, m_Gd = −0.37, against 0.67/−0.50 at 0 T.
- Fixes:
  - Run a no-pulse control: 300 K throughout, 20 ps, n ≥ 40, at N_side 13/16/18 and at 0/0.5/10 T. This is cheap.
  - Report the background P.
  - State how runs with |m_z,start| small (or reversed) are treated.
  - State in Methods (main.tex:111 says "Fe along +z") that some runs start reversed or tilted, and that the field
    is present during the preparation.

**C3. The response letter overstates S12.**
- response_to_reviewers_JMMM.tex:75 says the moving-lattice tests "show … that the frozen-lattice approximation does
  not change the switching probability in the model".
- S12, main.tex:250 and the abstract say otherwise:
  - At t_end (the pre-stated read-out) ΔP = −0.05 with intervals excluding 0 (Table S3).
  - The pre-stated adequacy rule is not met at the boundary cells; effects up to about 0.2 are not excluded.
- Rewrite this sentence to match S12 and the cover letter (cover_letter_JMMM.tex:24,31, which are accurate).

**C4. What "opposing" means for the applied field.**
- Plots and text: main.tex:237 ("applied opposing the reversal direction"), fig_field_eq.png (only the 10 T bar is
  labelled "opposing", although 0.5 T is in the same +z direction), Table S4 (supplementary.tex:366, "10 T
  opposing"), and SCANS_PLAN ("B_z opposing").
- The field is along +z, the initial Fe direction. At x = 0.25 and T = 0 the net moment is Gd-dominated:
  0.25·7.63 > 0.75·1.92. So, if the Zeeman energy scales with μ_i (please confirm in fix precession/spin), a +z field
  energetically **favours** the reversed state's net moment. At 300 K the system is close to compensation
  (x_comp = 0.255).
- The comparison with Ostler's "opposing field" observation (main.tex:237, 248, 256) therefore depends on a direction
  convention that is not stated and may be the opposite of the experiment's.
- Define the direction relative to the net moment, or drop "opposing" and the "consistent with Ostler" inference.
  Fix the figure label.

## Major issues

**M1. The same-sign interval is close to a restatement of "Fe crosses zero before Gd".**
- With a 0.02 threshold, the measured noise is about 0.004–0.005 per sample (chk3). Any run in which Fe passes
  −0.02 while Gd is still below −0.02 has a same-sign interval. So "17/17" (main.tex:166) and "69 of 71"
  (main.tex:192) are not independent evidence of a ferromagnetic-like state.
- In E3c the interval also occurs in non-reversing runs:
  - e3c_summary.txt: JA22 7e8 has 8/8 runs with an interval but 6/8 reversed; VAMP 7e8 has 8/8 but 4/8 reversed.
  - Table S2's last column counts all runs, not only reversing ones; the caption should say so.
- The E3c keep-criterion (P ≤ 0.25 / ≥ 0.75, interval ≥ 75%) was set after the 3.4 Å results with the same seeds
  were known (0/8, 8/8, 69/74). Its "pre-recorded" status (main.tex:192, S11) carries little weight and should be
  described as such.
- The main text partly concedes the shallowness. It should also say that the interval's occurrence follows from the
  crossing order.

**M2. The "quantitative parity" claim is unsupported.**
- Fig. 1 caption (main.tex:72) says "to reach quantitative parity with the ASD branch on the canonical GdFeCo
  benchmark". The revised text has no quantitative comparison with VAMPIRE or Ostler outputs (thresholds, phase
  boundary, timescales).
- Either add the comparison or say "qualitative agreement". The same applies to the response's description of a
  "validation" against the AOS benchmark.

**M3. Referee point 1 ("show the need for spin–lattice") is only partly answered.**
- The new evidence mostly shows the lattice does *not* matter: the E1 bounds, and E2/B2 with no 20-ps effect.
- The strong effect (depth-resolved vs uniform T_e) is obtained on a rigid lattice with replayed T_e. Any ASD code
  with a depth-resolved bath could reproduce it, and the outcome was largely predictable from nonlinear m(T); only
  the 10% slab-depth increase is non-trivial.
- In LAMMPS SPIN the only spin–lattice channel exercised is the distance dependence of J. No spin–lattice damping or
  angular-momentum transfer is present, so E1/E2 cannot detect the channels cited in the Introduction (Einstein–de
  Haas, phonon-driven switching).
- The response should say plainly that the value demonstrated is the local-T_e coupling inside a lattice code, and
  that the SLD-specific benefit is not demonstrated for AOS. The Limitations should state the J(r)-only scope.

**M4. "Reduction … for the longest dwell" understates the 300 K-start table.**
- main.tex:186 and S14 rule 2: in fig6_phase_eq the decline at high T_e0 begins at d ≈ 4–5. Examples:
  - 2300 K: 0.85, 0.75, 0.55, 0.65, 0.40 for d = 4–8.
  - 2900 K: 0.95, 0.55, 0.50 for d = 4–6.
  - 2000 K: 0.85 at d = 5.
- The rule was met (8/8), but the description should say the reduction grows progressively with dwell.
- S11 (iii) (supplementary.tex:284), "lose part of the switching only for the longest dwell (d = 7–8)", is true only
  for the T = 0 start. Qualify it.

**M5. The "pulse end" definition is inconsistent.**
- t_end = 0.8d ps is 0.4d ps *after* the return to 300 K (main.tex:125). Yet several places call it the pulse end:
  - abstract main.tex:46 ("judging at the pulse end"; "lowers P … at the pulse end");
  - highlights.tex:19 ("end-of-pulse");
  - main.tex:256 ("judged at the end of the pulse");
  - cover letter :24;
  - response :31, :69.
- "Judged 20 ps after the pulse" (abstract, main.tex:214, 216, 256) should be "20 ps after the pulse start".
  Pulses last up to 3.2 ps.

**M6. The bit-identity claim conflicts with S6.**
- S5 (supplementary.tex:124–128) says independent builds give "identical physics, not merely similar", based on one
  seed on two machines.
- S6 (:136–138) reports only 27/1120 bit-identical runs between machines.
- Restate S5 as statistical equivalence (supported by the S6 McNemar reproduction) rather than bit identity.

## Number mismatches and imprecisions

Everything not listed below matched.

| Location | Manuscript | Data | Source |
|---|---|---|---|
| main.tex:166 | Fe crosses −0.02 at "median 1.33 ps (1.07–1.71 ps) … while T_e is still at T_e^0/2" | The range is min–max and is unlabelled. The earliest run (1.07 ps) is still in the T_e^0 stage, which ends at 1.2 ps. | eq_headline_stats.txt |
| main.tex:166, Fig. 5 caption :171 | τ_Gd/τ_Fe = 2.26, no interval | Bootstrap 95% CI [2.10, 2.49] (n = 20) | recomputed from per-rep τ in eq_headline_stats.txt |
| main.tex:190 | T = 0 t_end d_c "absent above 2000 K" | Also absent *at* 2000 K: P = 0.35, 0.30, 0.15 at d = 6–8. Should read "from 2000 K up". SI S6 :134 says "above ≈2000 K", the same issue. | lt_summary.txt A1 (production column) |
| main.tex:190 | "lowers it from 1700 K up (−0.09 to −0.15 per row)" | 2900 K row −0.086 [−0.171, +0.000], p = 0.081, not resolved. Say "1700–2600 K". | eq_summary.txt PD-3 |
| main.tex:250 | "for η = 3 and 6 the 95% intervals exclude zero; exact p = 0.053 and 0.040" | η = 3: the Wald/bootstrap CI [−0.097, −0.003] excludes 0 but McNemar p = 0.053 > 0.05. Explain the CI/test discrepancy, or do not lead with "exclude zero". | lt_summary.txt B1 |
| main.tex:237 | T = 0 field results cited to "Supplementary S14" | The data are in S13 / Table S4 (S14 has them only in the Table S8 caption) | supplementary.tex:361–369 |
| supplementary.tex:372 | C-centre phrase "not used" because the centre is undefined | The pre-stated rule (SCANS_PLAN rule 2) and scans_summary.txt allowed it (compensation 0.257 within ±0.02 of 0.250). This is a conservative deviation from the plan; state it as one. | scans_summary.txt VERDICTS |
| Table S2 last column (supplementary.tex:266–277, caption :280) | "runs with same-sign interval" | Counts all 8 runs, not reversing runs; e.g. VAMP 7e8: 8/8 interval vs 4/8 reversed | e3c_summary.txt |
| main.tex:422 (Table 1) | "T_e^0 → ∼T_e^0/2" | The schedule is exactly T_e0/2 (lt_eq.py `sched`). Drop "∼". | lt_eq.py |
| main.tex:264, supplementary.tex:504 | "Ministry of Science, ICT, and Future Planning" | Outdated ministry name; the global template reads "Ministry of Science and ICT" (keep the NRF number RS-2026-25502724, which is correct for this paper) | user template / memory |

I verified, with no discrepancy:
- The PD 8x8 sign, prod20 and t_end tables.
- 16 cells with P = 1.00; the 959/807/2 transitions; the 154 t_end count.
- d_c and bootstrap intervals for all criteria; the 99.3% monotonic fraction.
- PD-3 per-row ΔP and p-values (Table S5); Table S6.
- Headline 17/20 and 11/20; τ values; same-sign 17/17 (0.02) and 3/17 (0.05); depth 0.04/0.10; T = 0 20/20 at
  1.10 ps; the OVITO panel m_z values.
- S, C, Z, F counts and Fisher p (Table S8); compensation 0.255/0.201/0.257.
- R8 pooled +0.14 [+0.03, +0.25], p = 0.029.
- E1 Table S1, the Welch intervals (recomputed from the per-arm means and sd), the 5%/9% bounds, raw minima
  0.255/0.563, and the 10% depth increase.
- E2/B2 Table S3; E3c Table S2 and 69/71; the J-test numbers; S6 670/5, 192 = 106 + 80 + 6, 51/54; the 1640-run
  total; 61 references.

## Overclaims and unsupported statements

- **FDT verification** (C1): main.tex:65, :107; highlights.tex:16.
- **"Quantitative parity"** (M2): main.tex:72.
- **Response :75**: "frozen-lattice approximation does not change the switching probability in the model" (C3).
- **Agreement with Ostler's field-insensitivity** (C4): main.tex:237, 248, 256.
- **Same-sign interval as a reproduced feature of Radu et al.** (M1): main.tex:166, 192, 248; S11 (ii). From the
  300 K start it is shallow and almost implied by the reversal order.
- **"No dependence on size … is resolved"**: the abstract and main.tex:216 are stated honestly. But size changes the
  start-state distribution (C2), and with n = 20 near P = 0.5 the test has low power (the text says differences of
  0.3 cannot be excluded; keep this in the abstract's spirit).
- **E3 "pre-recorded" criterion**: set after seeing the 3.4 Å results with the same seeds (M1).
- **"Single-species benchmarks validate the framework"** (abstract): the moment/FDT part is not among the shown
  benchmarks (C1).
- **S1 energy conservation**: "10^-4–10^-3 level, orders of magnitude smaller", with no number tied to a results file
  in the text. It was run from the T = 0-start configuration; state that.
- **Missing intervals on ratios**: τ_Gd/τ_Fe (above). The E1 "10% larger" depth ratio also has no interval.

## Referee-comment coverage

| Comment | Addressed? | Response accurate? |
|---|---|---|
| R1.1a: are new conclusions made, or is only the implementation validated? | Yes. Response :69 and the cover letter state that the GdFeCo phenomenology is validation, not new physics. Withdrawals are listed (non-monotonic d_c, damping collapse, Gd-rich cutoff, pronounced FM state, field insensitivity). | Yes |
| R1.1b: GdFeCo is a poor validation; the paper does not show the need for spin–lattice | Partly. New E1/E2/E3 work; the lattice effect is bounded and mostly null; the local-T_e effect is shown, but on a rigid lattice and with no SLD-specific benefit for AOS (M3). | Mostly. :75 overclaims S12 (C3). |
| R1.1c: no simulations focused on local temperature, local moment and spin–lattice effects | Local T_e: yes (S10). Local moment (FDT): **no data shown** (C1). Spin–lattice: yes (S10, S12, S11). | Response :75 cites "the equilibrium failure without the correction" as documented in the revised manuscript. It is not. |
| R1.1d: better as an internal push/preprint | Argued in :75 (LAMMPS user base, issue #5097, open code). This is a matter of editorial judgement. | Accurate apart from the C3 sentence |
| R1.2a: VAMPIRE/UppASD have SLD; remove uniqueness claims | Yes. main.tex:63, 65 are rewritten; "to our knowledge" is retained once; Fig. 1 lists SPILADY/UppASD. | The specific removals listed at :81 match main.tex. The Fig. 1 caption still has "quantitative parity" (a different overclaim). |
| R1.2b: better literature, including vdW/2D | Yes. The Introduction has SPILADY, UppASD 3TM, VAMPIRE module, in-house codes, ML potentials, CrI3/CrTe2 (refs 61). | Yes (31 → 61 not checked against the old version) |
| Response "summary of changes" items 1–6 | They correspond to S10, S12, S11, Intro, S2/S3/S6/S8/S13 and S14 respectively. | Correct, apart from the "end of the pulse" wording (M5) |

## Minor and clarity

- **Section references**: the compiled PDF numbers subsections 3.1–3.6, but the text writes "Sec. 3A/3B/3C/3F"
  (main.tex:84, 90, 175, 248, 250; response :30, :35). The SI uses "Sec. 3E" (:68), "Sec. III A" (:161), "Sec. II D"
  (:184) and "Sec. II" (:235). Use `\ref{}` to the subsection labels.
- **Field figure (fig_field_eq.png)**: the label reads "10 T\nopposing" while 0.5 T is unlabelled in the same
  direction (C4).
- **Fig. 5/OVITO**: state that rep 0's pulse-start state (m_Fe = +0.71) is above the ensemble mean (+0.66).
- **main.tex:111 (Methods)**: the field is applied throughout the 7 ps preparation. State it.
- **main.tex:203**: "within x = 0.18–0.32 the model does not reproduce such a limit". Good, but also note that the
  composition grid is at one condition only (1100 K, d = 6).
- **Abstract** (229 words) is dense. "Critical cooling duration decreases monotonically" relies on four T_e0 rows
  floored at d ≤ 1; say "down to the smallest d run".
- **Leftover draft scaffolding**: response_to_reviewers_JMMM.tex:11–12 (`\pending` macro, "DRAFT: red items …"
  comment). It does not print; remove it.
- **Build order**: the response and SI PDFs (11:26–11:28) are older than main.pdf (13:01). Rebuild all and check the
  cross-document numbers after the edits.
- **SI S0** says S13 reports T = 0-start studies; correct. S14 Table S8's "(4/20)" T = 0 reference for 800 K d5
  should name its source (campaign A).
- **S12**: the boundary cells were chosen from the T = 0 diagram. From the 300 K start 1100 K d3 is saturated
  (P = 1.00), so these are not boundary cells for the main-text model. Say so with the "not repeated" note
  (supplementary.tex:490).
