# Item 4 - precession benchmark "<10^-2 relative error" (main Sec. 3.1, Fig. single_fe c,d)

Two tests are named in the sentence.

## (a) 128-spin bcc-Fe block, uniaxial anisotropy, alpha=0.01, 1 ns
Stored trajectory (found): `paper/longprecession.csv` (10001 rows, 1 ns), written by
`paper/make_longprecession.py`; the LAMMPS log is `paper/threetemp_runs/longprec.log`.
Fig. single_fe (c,d) is re-plotted from that CSV by `paper/gdfeco_merge_fig2_precession.py`.

- `extract_precession.py` = the analysis of make_longprecession.py (output `extract_precession.out`):
  omega rel. err **3.1e-2**, damping rel. err **2.8e-2**. The same numbers are printed in the title of
  `paper/figure/fig_longprecession.png`. With this analysis the claim "<10^-2" does NOT hold.
  Cause: both references use the initial angle (cos theta0 from the first 20 rows; an exponential
  m_perp envelope at the fixed rate alpha*omega(theta0)), while theta relaxes from 20 to 4.5 deg in 1 ns.
- `reanalyse_precession.py` (same CSV, no rerun; output `reanalyse_precession.out`) uses references
  that follow the angle: accumulated precession phase vs int (2K/hbar) cos theta(t) dt/(1+alpha^2):
  rel. err **2.0e-4** over 23.9 periods; and the exact uniaxial-LLG result
  tan theta(t) = tan theta0 exp(-lambda omega0 t), lambda = alpha/(1+alpha^2): slope of ln tan theta
  vs. lambda omega0, rel. err **2.4e-4**. Under these references "<10^-2" holds.

## (b) single spin
Stored logs (found on ubuntu94, copied): `ubuntu94_phase1_runs/prec_{free,damp}.{in,log}`, run
2026-07-27 by `paper/phase1_validation.py` (test_precession). `extract_single_spin.py` (output
`extract_single_spin.out`): omega rel. err **1.27e-3** (undamped, 8 ps, ~5 periods),
damping tail rate rel. err **7.1e-3** (alpha=0.1). Both < 10^-2 (as in `paper/phase1_1_precession.png`).
Note: this test uses a **Zeeman field** (B=10 T), alpha=0.1, 8 ps, not uniaxial anisotropy, alpha=0.01, 1 ns.

## Correction applied 2026-12-26 (user-approved)
Output of the corrected analysis: `corrected_analysis.out` (all new manuscript numbers come from it).
- `paper/make_longprecession.py`: new `theta_following_analysis()` (phase vs int (2K/hbar) cos theta dt/(1+alpha^2);
  slope of ln tan theta vs lambda*w0; analytic envelope |m| sin theta(t) with tan theta(t)=tan theta0 exp(-lambda w0 t)).
  `python make_longprecession.py --from-csv` re-analyses `paper/longprecession.csv` without LAMMPS
  (the LAMMPS import moved inside `main()`); output now `paper/figure/fig_longprecession.png` (previously the script wrote
  `paper/fig_longprecession.png`, while the used copy lives in `figure/`). Title: phase err 2.0e-04, tan theta decay err 2.4e-04, 23.9 periods.
- `paper/gdfeco_merge_fig2_precession.py`: panel (c) envelope from `theta_following_analysis` (max |m_perp - envelope|
  3.1e-5, old fixed-theta0 envelope 2.7e-3). Regenerated `paper/figure/fig_single_fe_dynamics.png` (2200x1600, 200 dpi, unchanged layout).
- Backups: `paper/old/make_longprecession_backup_2026-12-26.py`, `paper/old/gdfeco_merge_fig2_precession_backup_2026-12-26.py`,
  `paper/old/fig_single_fe_dynamics_backup_2026-12-26.png`, `paper/old/fig_longprecession_backup_2026-12-26.png`.
- Text: `paper/main_short.tex` Sec. 3.1 benchmark sentence and Fig. single_fe caption (c,d); `paper/list_of_changes_JMMM.tex`
  (new item under 3.1). Backups `paper/old/main_short_backup_2026-12-26_preprecession.tex`,
  `paper/old/list_of_changes_JMMM_backup_2026-12-26_preprecession.tex`. supplementary_short, response letter and cover letter
  contain no statement of this benchmark (checked: "10^{-2}", "periods", "precession", "single-spin", "envelope").
- Not changed: `paper/gdfeco_single_element_dynamics.py` also writes a `fig_single_fe_dynamics.png` (to `paper/`, a 2x1 figure of panels a,b only;
  not present there now); main_short uses `figure/` via \graphicspath, so the merge script is the generator of the used figure.
