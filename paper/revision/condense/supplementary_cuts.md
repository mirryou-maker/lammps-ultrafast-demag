# Supplementary Information: record of cuts (supplementary.tex -> supplementary_short.tex)

Generated 2026-12-25. Original: `paper/supplementary.tex` (unchanged). Short version: `paper/supplementary_short.tex`.
For each section, every original paragraph that was rewritten or deleted is quoted verbatim, followed by the replacement text and a note on where the information now lives. Paragraphs are grouped by the replacement paragraph they were merged into. Figure and table environments (files, tabulars, labels, order) are unchanged; only captions marked below were shortened. Front matter, Reproducibility, Acknowledgments and the Declaration of generative AI are byte-identical to the original and are not listed.

In the per-section Reproducibility paragraphs that were deleted, the script names are kept in a parenthesis in the short text but the directory prefixes (for example `paper/revision/longtail/`) and the names of result, ledger and time-series files are not; restore from the quotes below if needed.

## S0. Common simulation parameters and conventions

**Summary of cuts.** Condensed. Dropped: the one-line descriptions of S15-S17 in the overview (the sections themselves carry them) and some connective wording. The 300 K preparation protocol and its seeds are kept.

### Paragraph 1 of the short version

Original:

```latex
Unless stated otherwise in a given section below, all runs use the production GdFeCo configuration of the main text (Table 1): set-R (Radu/Ostler literature) parameters, $N=8788$ atoms on an fcc lattice, $\alpha_t=0.01$, moment correction with FDT-consistent noise (\texttt{fix moment/scale/spin} + \texttt{mu\_fdt}) active, and the headline condition $T_e^0=1100$~K, $d=6$. The main-text GdFeCo studies start from a 300~K equilibrium state (5~ps at $\alpha=0.1$, then 2~ps at $\alpha_t$; S14). Sections S2, S3, S6 and S13 report the same studies from the ordered $T=0$ start of the submitted version, and the moving-lattice comparison of S12 also starts from $T=0$. S15 tests the moment-dependent thermostat at equilibrium, S16 reports pulse-free control runs for the 300~K start, and S17 the applied-field study. Switching probabilities are reported with Wilson 95\% confidence intervals over $n=20$ independent realizations unless stated otherwise. All scripts and raw data are in the \texttt{paper/\allowbreak } directory of the code repository (Sec.~Reproducibility, below).
```

Replacement:

```latex
Unless stated otherwise, all runs use the production GdFeCo configuration of the main text (Table 1): set-R (Radu/Ostler literature) parameters, $N=8788$ atoms on an fcc lattice, $\alpha_t=0.01$, moment correction with FDT-consistent noise (\texttt{fix moment/scale/spin} + \texttt{mu\_fdt}), and the headline condition $T_e^0=1100$~K, $d=6$. The main-text GdFeCo studies start from a 300~K equilibrium state (5~ps at $\alpha=0.1$, then 2~ps at $\alpha_t$; S14); S2, S3, S6, S12 and S13 start from the ordered $T=0$ state of the submitted version. Unless stated otherwise, $P$ carries Wilson 95\% intervals over $n=20$ realizations. Scripts and raw data are in \texttt{paper/\allowbreak } of the code repository.
```

## S1. Energy conservation of the corrected integrator in the production configuration

**Summary of cuts.** Two paragraphs merged. Dropped: explanatory restatement of the TTM schematic already shown in Fig. S1; caption shortened (panel content unchanged).

### Paragraph 1 of the short version

Original:

```latex
\textbf{Protocol.} At the headline condition, the full thermostatted pulse protocol is run first, then the spin thermostat and \texttt{fix ttm} are removed and the system is propagated for a further 3000 steps (0.6~ps) under purely conservative dynamics (exchange + anisotropy precession with the moment correction still applied); the total magnetic energy (\texttt{compute spin} field 5) must be a constant of motion in this adiabatic segment.
```

```latex
\textbf{Result.} Over the adiabatic segment the magnetic energy changes from $-360.292$ to $-360.313$~eV, a relative drift $|\Delta E/E|=5.7\times10^{-5}$ (\texttt{paper/\allowbreak s1\_energy/\allowbreak s1\_summary.csv}, written by \texttt{gdfeco\_supp\_studies.py}), orders of magnitude smaller than the magnetic-energy change driven by the pulse itself (from $-684$~eV at the pulse start). This run starts from the ordered $T=0$ state of the submitted version. The corrected integrator (moment scaling + FDT-consistent noise + local electron-temperature coupling) is stable in the exact production configuration used for every result in the main text.
```

Replacement:

```latex
After the full pulse protocol at the headline condition, the spin thermostat and \texttt{fix ttm} are removed for 3000 further steps (0.6~ps) of conservative dynamics (moment correction still applied), in which the magnetic energy (\texttt{compute spin} field 5) must be conserved. It changes from $-360.292$ to $-360.313$~eV, a relative drift $|\Delta E/E|=5.7\times10^{-5}$ (\texttt{s1\_summary.csv}, \texttt{gdfeco\_supp\_studies.py}), orders of magnitude smaller than the pulse-driven change (from $-684$~eV at the pulse start; $T=0$ start). The corrected integrator is stable in the production configuration.
```

### Caption of Fig. S1

Original:

```latex
\textbf{Fig. S1:} Top: sublattice $m_z(t)$ through the pulse protocol; the dashed line marks removal of the thermostat and \texttt{fix ttm}. Bottom: magnetic energy during the adiabatic tail, flat on the scale of the pulse-driven change.
```

Replacement:

```latex
\textbf{Fig. S1:} Top: sublattice $m_z(t)$ through the pulse protocol; the dashed line marks removal of the thermostat and \texttt{fix ttm}. Bottom: magnetic energy during the adiabatic tail.
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

## S2. Sensitivity to damping and anisotropy ($T=0$ start)

**Summary of cuts.** Dropped: the first-version per-point n and the K values of the earlier damping/anisotropy scan; the conclusions, the withdrawal of the x0.5 alpha_t collapse and the pointers to S13/S14 are kept. Fig. S2 caption override equals the original (unchanged).

### Paragraph 1 of the short version

Original:

```latex
From the ordered $T=0$ start of the submitted version; the 300~K-start scan is in main-text Fig.~9a and Sec.~3.5, and the two are compared in S14. Headline condition ($T_e^0=1100$~K, $d=6$), $n=20$ per point, run to 20~ps (S13). $P$ by the sign criterion at 20~ps, with the production criterion at $t_\mathrm{end}=4.8$~ps of the same runs in parentheses; the $\times1.0$ point is the headline cell of the 20-ps phase-diagram re-runs (S6).
```

Replacement:

```latex
$T=0$ start (300~K start: main-text Fig.~9a, S14); headline condition, $n=20$ per point, sign criterion at 20~ps (S13), with the production criterion at $t_\mathrm{end}=4.8$~ps of the same runs in parentheses.
```

### Paragraph 2 of the short version

Original:

```latex
Anisotropy: no significant dependence over the tested range ($\times0.75$: 17/20, Fisher $p=0.23$ against $\times1.0$; all other points 20/20). Damping: at 20~ps every run switches at every damping value. At $t_\mathrm{end}$, the weaker damping values have not yet completed the reversal ($\times0.5$: 0/20). Weaker damping therefore slows the reversal at this condition without preventing it. The first version of this scan was judged only at $t_\mathrm{end}$ and its ledgers held 120 of the 160 planned runs ($n=16$ at $\times0.5$ and $\times1.0$, $n=14$ at $\times0.75$ and $\times1.5$; earlier versions of the manuscript stated $n=20$). It gave $P=0.00$, 0.57, 1.00, 1.00 for $\alpha_t$ and 1.00, 1.00, 0.94, 1.00 for $K$, and was reported as a damping-induced collapse of switching; the 20-ps re-runs show that the collapse was a read-out-time effect. The re-runs use new seeds, because the seeds of the first version came from Python's per-process string hash and cannot be reproduced.
```

Replacement:

```latex
Anisotropy: no significant dependence ($\times0.75$: 17/20, Fisher $p=0.23$ against $\times1.0$). Damping: every run switches by 20~ps, but at $\times0.5$ none has completed the reversal at $t_\mathrm{end}$: weaker damping slows the reversal without preventing it. The first version of this scan (judged only at $t_\mathrm{end}$, 120 of the 160 planned runs; earlier versions of the manuscript stated $n=20$) reported this read-out-time effect as a damping-induced collapse of switching. The re-runs use new seeds, because the first-version seeds came from Python's per-process string hash and cannot be reproduced.
```

## S3. System-size convergence ($T=0$ start)

**Summary of cuts.** Wording condensed; caption shortened. All numbers retained verbatim.

### Paragraph 1 of the short version

Original:

```latex
From the ordered $T=0$ start of the submitted version; the 300~K-start size test (800~K, $d=5$) is in main-text Fig.~9b and S14. At the headline condition judged at $t_\mathrm{end}$, the first size scan gave $P=1.00$ [0.84,1.00] for $N_\mathrm{side}=13$, 16 and 18 ($N=8788$, 16384, 23328 atoms, $n=20$ each). Because $P$ is saturated there, a size effect could not have appeared. We therefore repeated the test at $T_e^0=1100$~K, $d=3$, where $P=0.75$ at the production size 20~ps after the pulse (S6), with the seed scheme of the first size scan. Judged at 20~ps by the sign criterion, $P=0.75$ [0.53,0.89], 0.85 [0.64,0.95] and 0.85 [0.64,0.95] for $N_\mathrm{side}=13$, 16 and 18 (Fisher $p=0.70$ for 16 and for 18 against 13); at $t_\mathrm{end}=2.4$~ps no run at any size has completed the reversal. No size dependence is resolved; with $n=20$ per point, differences of about 0.25 or less cannot be excluded. The field test at the same cell is in S13.
```

Replacement:

```latex
$T=0$ start (300~K start, 800~K, $d=5$: main-text Fig.~9b, S14). At the headline condition the first size scan gave $P=1.00$ [0.84,1.00] at $t_\mathrm{end}$ for $N_\mathrm{side}=13$, 16 and 18 ($N=8788$, 16384, 23328 atoms), a saturated value at which a size effect could not have appeared. Repeated at $T_e^0=1100$~K, $d=3$ (seed scheme of the first scan), the sign criterion at 20~ps gives $P=0.75$ [0.53,0.89], 0.85 [0.64,0.95] and 0.85 [0.64,0.95] (Fisher $p=0.70$ for 16 and for 18 against 13); at $t_\mathrm{end}=2.4$~ps no run at any size has completed the reversal. No size dependence is resolved; with $n=20$ per point, differences of about 0.25 or less cannot be excluded.
```

### Caption of Fig. S3

Original:

```latex
\textbf{Fig. S3:} $T=0$ start. Switching probability vs.\ system size, $N=8788$--23328, $n=20$ per point, Wilson 95\% intervals. Circles: $T_e^0=1100$~K, $d=3$, sign criterion at 20~ps; open squares: the same runs at $t_\mathrm{end}$; triangles: first scan at the headline condition ($d=6$), judged at $t_\mathrm{end}$.
```

Replacement:

```latex
\textbf{Fig. S3:} $T=0$ start. Switching probability vs.\ system size, $n=20$ per point, Wilson 95\% intervals. Circles: $T_e^0=1100$~K, $d=3$, sign criterion at 20~ps; open squares: the same runs at $t_\mathrm{end}$; triangles: first scan at the headline condition ($d=6$), judged at $t_\mathrm{end}$.
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

## S4. Statistical verification of the random alloy placement

**Summary of cuts.** Three paragraphs merged into one. Dropped: the 'What is random here' explanation (fixed fcc sites, chemical disorder only, the '11 decimal places' remark, discrete distribution over shell index); this is now stated in one sentence ('Only the occupation is random, so the test is the distribution over the coordination shell ...'). Shell distances and all percentages are kept. Caption shortened.

### Paragraph 1 of the short version

Original:

```latex
\textbf{Motivation.} The random substitutional placement of Gd on the fcc lattice (\texttt{gdfeco\_switching.py}, \texttt{build\_data\_file}) uses Python's \texttt{random.sample}, an unbiased sample-without-replacement over all lattice sites, independently reseeded per realization. We verify this quantitatively rather than by visual inspection alone.
```

```latex
\textbf{What is random here.} The lattice \textit{sites} themselves form a fixed, ordered crystalline fcc lattice; what is randomized is purely \textit{chemical} -- which sites are occupied by Gd vs.\ Fe (substitutional/compositional disorder), the standard ``random alloy on a crystalline lattice'' approximation to amorphous GdFeCo used throughout the ASD literature (main text, Discussion). Because the lattice itself is undistorted (no thermal displacement or relaxation is applied for this check), the Gd--Gd nearest-neighbor distance within a given coordination shell is a single, essentially exact geometric value (2.546~\AA\ for the 1st shell, 3.600~\AA\ for the 2nd, identical to 11 decimal places across all atoms in that shell) -- there is no continuous spread to resolve by finer binning; the only randomness is in \textit{which} shell turns out to hold each Gd atom's nearest Gd neighbor, i.e., a discrete distribution over shell index, not a continuous distribution over distance.
```

```latex
\textbf{Result.} Fig.~S4 shows this shell distribution directly: for a representative $N=8788$ configuration (2197 Gd), the nearest Gd neighbor is in the 1st coordination shell (2.546~\AA) for 96.3\% of Gd atoms, the 2nd shell (3.6~\AA) for 3.1\%, and the 3rd shell (4.41~\AA) for 0.6\%. We compare directly against the closed-form prediction for unbiased random occupancy at Gd fraction $x=0.25$: the probability that a given atom's nearest Gd is in shell $k$ is $P_k = \prod_{i<k}(1-x)^{z_i} - \prod_{i\leq k}(1-x)^{z_i}$, where $z_i$ is the fcc coordination number of shell $i$ ($z_1=12$, $z_2=6$, $z_3=24$) -- i.e., the probability that all closer shells are Gd-free minus the probability that shell $k$ is also Gd-free. This gives $P_1=96.8\%$, $P_2=2.6\%$, $P_3=0.6\%$, matching the observed fractions closely (Fig.~S4) and confirming the placement algorithm reproduces unbiased random site occupancy quantitatively, not merely qualitatively.
```

Replacement:

```latex
Gd is placed on the fcc lattice (\texttt{gdfeco\_switching.py}, \texttt{build\_data\_file}) by Python's \texttt{random.sample}, an unbiased sample-without-replacement over all lattice sites, reseeded per realization. Only the occupation is random, so the test is the distribution over the coordination shell that holds each Gd atom's nearest Gd neighbor. For a representative $N=8788$ configuration (2197 Gd), that shell is the 1st (2.546~\AA) for 96.3\% of Gd atoms, the 2nd (3.6~\AA) for 3.1\% and the 3rd (4.41~\AA) for 0.6\% (Fig.~S4). Unbiased random occupancy at Gd fraction $x=0.25$ predicts $P_k = \prod_{i<k}(1-x)^{z_i} - \prod_{i\leq k}(1-x)^{z_i}$ with fcc coordination numbers $z_1=12$, $z_2=6$, $z_3=24$, i.e.\ $P_1=96.8\%$, $P_2=2.6\%$, $P_3=0.6\%$, matching the observed fractions closely.
```

### Caption of Fig. S4

Original:

```latex
\textbf{Fig. S4:} Fraction of Gd atoms whose nearest Gd neighbor lies in the 1st/2nd/3rd fcc coordination shell ($N=8788$, 2197 Gd; log scale), observed vs.\ the closed-form unbiased-random-occupancy prediction at Gd fraction $x=0.25$ (see text). The two agree at all three shells, confirming unbiased random site occupancy.
```

Replacement:

```latex
\textbf{Fig. S4:} Fraction of Gd atoms whose nearest Gd neighbor lies in the 1st/2nd/3rd fcc coordination shell ($N=8788$, 2197 Gd; log scale), observed vs.\ the closed-form unbiased-random-occupancy prediction at Gd fraction $x=0.25$ (see text).
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

## S5. Cross-machine build verification

**Summary of cuts.** Three paragraphs merged. Dropped: method parameters (Tranchida J values, lattice parameters, 5e-6 eV/atom tolerance) and explanatory remarks; the result (agreement, 27 of 1120 bit-identical) is kept.

### Paragraph 1 of the short version

Original:

```latex
\textbf{Motivation.} Statistical campaigns in this work were distributed across three machines with different CPU microarchitectures (an 11th-generation and a 12th-generation Intel workstation, and the DGIST iREMB HPC cluster's Haswell-generation nodes) to obtain adequate statistics in practical wall-clock time. We check that independent builds of the identical patched LAMMPS source (pinned commit \texttt{91d4111}) give the same results before pooling their output.
```

```latex
\textbf{Protocol.} The same GdFeCo run (identical parameters, identical explicit random seed, \texttt{PYTHONHASHSEED=0} to eliminate Python's own hash-randomization as a confound) was executed independently on two of the three machines.
```

```latex
\textbf{Result.} Both machines returned bit-identical output: seed 14154651, final $m_z^{Fe}=-0.4427$, $m_z^{Gd}=0.1932$, switched $=0$, to the full precision printed. This single run does not show that runs are bit-identical across machines in general, and they are not: of the 1120 phase-diagram runs repeated on iREMB with the production seeds, 27 are bit-identical (S6). Pooling across machines rests instead on statistical equivalence: the repeated runs reproduce the production switching statistics cell by cell (S6, exact McNemar $p\geq0.15$ in every cell). The control runs of S15 and S16 were made on the 12th-generation workstation with the same pinned source (identical source files of all SPIN fixes and of \texttt{fix ttm}, checked by checksum), because the iREMB cluster was unavailable at the time.
```

Replacement:

```latex
The campaigns ran on three machines (an 11th- and a 12th-generation Intel workstation and the Haswell-generation nodes of the DGIST iREMB cluster) with the identical patched LAMMPS source (pinned commit \texttt{91d4111}). One GdFeCo run with identical parameters and explicit seed (\texttt{PYTHONHASHSEED=0}) gave bit-identical output on two machines (seed 14154651, final $m_z^{Fe}=-0.4427$, $m_z^{Gd}=0.1932$, switched $=0$), but runs are not bit-identical across machines in general (27 of the 1120 phase-diagram runs repeated on iREMB, S6). Pooling rests on statistical equivalence (cell-wise exact McNemar $p\geq0.15$, S6). The controls of S15 and S16 ran on the 12th-generation workstation (identical source files of all SPIN fixes and of \texttt{fix ttm}, checked by checksum), because the iREMB cluster was unavailable at the time.
```

## S6. Critical cooling-duration boundary and the read-out time ($T=0$ start)

**Summary of cuts.** Seven paragraphs condensed to three. Dropped: the count of 6 runs with Fe sign flips, details of the never/returned breakdown, the t_end d_c values in prose (they remain in Table S6), the repeated '27 of 1120 bit-identical' (kept in S5), the headline-agreement sentence and the result file names. The definition of the sign criterion, its post-hoc status and the read-out-time dependence are kept. Caption shortened.

### Paragraph 1 of the short version

Original:

```latex
\textbf{Motivation.} The production runs are judged at their last time step, $t_\mathrm{end}=0.8d$~ps (step profile: $T_e^0$ for $0.2d$~ps, $T_e^0/2$ for $0.2d$~ps, 300~K for $0.4d$~ps), by both sublattice $m_z$ reversed with $|m_z|>0.2$. These runs start from the ordered $T=0$ state. Read this way, the production phase diagram of the submitted version (Fig.~S12a) shows no switching for $d\lesssim3$, and the critical boundary $d_c(T_e^0)$, the smallest $d$ with $P\geq0.5$, is non-monotonic: $d_c=7$ at 800~K, 5 at 1100~K, 6 at 1400 and 1700~K, and none within $d\leq8$ from $\approx2000$~K up. During the revision we found that at small $d$ the run ends before the Gd sublattice has completed its reversal, so we tested whether these features survive a later read-out. This test was not planned before the production campaign and is reported as a post-hoc analysis.
```

Replacement:

```latex
\textbf{Motivation.} The production runs start from $T=0$ and are judged at their last time step, $t_\mathrm{end}=0.8d$~ps (step profile: $T_e^0$ for $0.2d$~ps, $T_e^0/2$ for $0.2d$~ps, 300~K for $0.4d$~ps), by both sublattice $m_z$ reversed with $|m_z|>0.2$. Read this way, the submitted phase diagram (Fig.~S12a) shows no switching for $d\lesssim3$ and a non-monotonic boundary $d_c(T_e^0)$ (smallest $d$ with $P\geq0.5$): 7 at 800~K, 5 at 1100~K, 6 at 1400 and 1700~K, none within $d\leq8$ from $\approx2000$~K up. Because at small $d$ the run ends before the Gd reversal is complete, we tested a later read-out, post hoc (it was not planned before the production campaign).
```

### Paragraph 2 of the short version

Original:

```latex
\textbf{Protocol.} All $d=2$--8 cells of the production phase diagram (8 values of $T_e^0$ $\times$ 7 values of $d$ $\times$ 20 realizations = 1120 runs) were re-run with the production seeds, alloy configurations and step profile, extending only the final 300~K stage so that every run lasts 20~ps ($d=1$ was not re-run). Each run is judged three ways: \emph{t\_end}, the production criterion at $t_\mathrm{end}$; \emph{final}, the same criterion at 20~ps; and \emph{sign}, both sublattice $m_z$ reversed in sign averaged over the last 2~ps, with no sign change of $m_{z,\mathrm{Fe}}$ within that window (the criterion of S11). $d_c$ is obtained by linear interpolation of the first upward crossing of $P=0.5$ along $d$, with 2000 bootstrap resamples over realizations. The re-runs were made on a different machine (iREMB, Xeon E5-2650 v3) from the production runs, so trajectories are not bit-identical in general.
```

```latex
\textbf{Reproduction.} Judged at $t_\mathrm{end}$, the re-runs agree with production in every cell (cell-wise exact McNemar $p\geq0.15$; pooled $\Delta P=+0.011$ [$-0.010$, $+0.032$], $p=0.36$; 27 of 1120 runs bit-identical).
```

Replacement:

```latex
\textbf{Protocol.} All $d=2$--8 cells (1120 runs) were re-run on iREMB with the production seeds, the final 300~K stage extended to 20~ps, and judged by \emph{t\_end} (the production criterion at $t_\mathrm{end}$), \emph{final} (the same criterion at 20~ps) and \emph{sign} (both sublattice $m_z$ reversed in sign averaged over the last 2~ps, with no sign change of $m_{z,\mathrm{Fe}}$ within that window). $d_c$ is the linear interpolation of the first upward crossing of $P=0.5$, with 2000 bootstrap resamples over realizations. At $t_\mathrm{end}$ the re-runs agree with production in every cell (exact McNemar $p\geq0.15$; pooled $\Delta P=+0.011$ [$-0.010$, $+0.032$]).
```

### Paragraph 3 of the short version

Original:

```latex
\textbf{Result.} Between $t_\mathrm{end}$ and 20~ps, 670 runs that were not counted as switched at $t_\mathrm{end}$ become switched, and 5 switched runs revert. The \emph{final} and \emph{sign} criteria give the same $d_c$ (Fig.~S5): 5.5 [5.3, 5.8] at 800~K, 2.7 [2.6, 2.9] at 1100~K, and $\leq2$ (already $P\geq0.90$ at $d=2$, the smallest $d$ re-run) from 1400 to 2900~K. $d_c$ is non-increasing in $T_e^0$ in all bootstrap resamples. The \emph{t\_end} criterion applied to the same runs gives 6.0, 4.75, 5.4, 5.8, 7.0 and none for $T_e^0\geq2300$~K, i.e.\ the non-monotonic boundary of the production data. The non-monotonicity and the absence of switching at high $T_e^0$ are therefore properties of the read-out time.
```

```latex
\textbf{Runs not switched at 20~ps.} We classified every run by its trajectory, smoothed over 0.2~ps (\texttt{lt\_highte\_diag.py}): \emph{never}, the reversed state (both sublattices reversed) is never reached; \emph{returned}, it is reached and then left again. Of the 192 runs not switched by the sign criterion, 106 never reach the reversed state (102 of them at $T_e^0=800$--1400~K and short $d$, below the boundary; 4 at 2900~K, $d=5$--6), 80 return (58 after holding the reversed state for $\geq0.5$~ps, 22 more briefly), and 6 are reversed on average over the last 2~ps but with $m_{z,\mathrm{Fe}}$ changing sign inside that window. No unswitched run ends with only one sublattice reversed. Returns dominate at high $T_e^0$ and long dwell: for $T_e^0\geq2000$~K and $d=7$--8, $P$ is 0.50--0.80 in seven of eight cells (0.95 at 2000~K, $d=7$), and 51 of the 54 unswitched runs there are returns (per-cell median hold of the reversed state 0.7--5.6~ps). A reduction of switching at high $T_e^0$ therefore remains, but only for the longest dwell, and it proceeds by reversal and return rather than by a failure to reverse. A few returns occur late (reversed state held for 10--16~ps, at $T_e^0=1100$--2900~K), so 20~ps is not a strict final state, and $P$ at much later times could be somewhat lower than in Fig.~S12b.
```

```latex
\textbf{Consequence for the other results.} At the headline condition ($T_e^0=1100$~K, $d=6$) the two read-outs agree ($P=1.00$ at $t_\mathrm{end}$ and 1.00 at 20~ps, sign criterion). The composition, damping/anisotropy, size and field studies were first judged at $t_\mathrm{end}$; away from the headline point (reduced damping, high Gd fraction) the Gd response is slower and the read-out time matters. They were therefore re-run to 20~ps (S13; S2, S3). All of these studies were then repeated from a 300~K equilibrium state, which the main text now reports (S14).
```

```latex
\textbf{Reproducibility.} Driver \texttt{paper/\allowbreak revision/\allowbreak longtail/\allowbreak lt\_campaign.py} (with \texttt{lt\_campaign.pbs}, \texttt{submit\_lt.sh}); analysis \texttt{lt\_analyze.py} (writes \texttt{results/\allowbreak lt\_summary.txt}, \texttt{lt\_cells.csv}, \texttt{lt\_dc.csv}) and \texttt{lt\_highte\_diag.py} (\texttt{results/\allowbreak lt\_highte\_diag.txt/\allowbreak .csv}); figures \texttt{paper/\allowbreak figure/\allowbreak make\_fig6\_longtail.py}.
```

Replacement:

```latex
\textbf{Result.} Between $t_\mathrm{end}$ and 20~ps, 670 runs become switched and 5 revert. The \emph{final} and \emph{sign} criteria give the same $d_c$ (Fig.~S5): 5.5 [5.3, 5.8] at 800~K, 2.7 [2.6, 2.9] at 1100~K and $\leq2$ from 1400 to 2900~K, non-increasing in all bootstrap resamples, while \emph{t\_end} on the same runs reproduces the non-monotonic boundary: the non-monotonicity and the absence of switching at high $T_e^0$ are properties of the read-out time. For $T_e^0\geq2000$~K and $d=7$--8, $P$ is 0.50--0.80 in seven of eight cells and 51 of the 54 unswitched runs there reach the reversed state and return (\texttt{lt\_highte\_diag.py}): switching remains reduced there for the longest dwell, by reversal and return rather than by a failure to reverse. A few returns occur late (reversed state held for 10--16~ps), so 20~ps is not a strict final state, and $P$ at much later times could be somewhat lower than in Fig.~S12b. The other studies were re-run to 20~ps (S2, S3, S13) and repeated from 300~K (S14) (\texttt{lt\_campaign.py}, \texttt{lt\_analyze.py}, \texttt{make\_fig6\_longtail.py}).
```

### Caption of Fig. S5

Original:

```latex
\textbf{Fig. S5:} $T=0$ start. Critical cooling-duration multiplier $d_c(T_e^0)$ (linear interpolation of the first crossing of $P=0.5$; error bars: 95\% bootstrap interval over realizations) from the 1120 re-runs, judged at the production run end $t_\mathrm{end}=0.8d$~ps (red) and at 20~ps by the sign criterion (blue). Triangles: $P<0.5$ for all $d\leq8$. Points at $d_c=2$ are upper bounds ($P\geq0.5$ already at the smallest $d$ re-run).
```

Replacement:

```latex
\textbf{Fig. S5:} $T=0$ start. $d_c(T_e^0)$ from the 1120 re-runs (error bars: 95\% bootstrap interval), judged at $t_\mathrm{end}=0.8d$~ps (red) and at 20~ps by the sign criterion (blue). Triangles: $P<0.5$ for all $d\leq8$. Points at $d_c=2$ are upper bounds.
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

## S7. Three-temperature coupling architecture (schematic)

**Summary of cuts.** Caption shortened only.

### Caption of Fig. S6

Original:

```latex
\textbf{Fig. S6:} Schematic of the three-temperature coupling architecture. \texttt{fix ttm}'s electron-temperature grid $T_e(\mathbf{r},t)$ is heated by the laser source term and cools by two independent, parallel pathways reading the same instantaneous grid: the pre-existing electron--phonon term (heats $T_\mathrm{lattice}$) and the new \texttt{fix langevin/spin/ttm} electron--spin term (drives $T_\mathrm{spin}$). Reading the diagram left to right: the laser deposits energy into $T_e$ (top), which splits into two independent, simultaneously-read pathways -- electron--phonon (left) and electron--spin (right) -- rather than a sequential relay through one bath before the other. Both channels' relative equilibration rates toward $T_e$ are set by their respective coupling constants (electron--phonon: \texttt{fix ttm}'s $\gamma_p$ friction coefficient; electron--spin: $\alpha_t$), not by an artificial ordering; verified quantitatively in the main text, Sec.~3.1.
```

Replacement:

```latex
\textbf{Fig. S6:} Three-temperature coupling architecture. The laser heats the electron-temperature grid $T_e(\mathbf{r},t)$ of \texttt{fix ttm}, which cools by two independent pathways reading the same grid in parallel, not by a sequential relay: the pre-existing electron--phonon term (heats $T_\mathrm{lattice}$) and the new \texttt{fix langevin/spin/ttm} electron--spin term (drives $T_\mathrm{spin}$), with rates set by $\gamma_p$ and $\alpha_t$ (main text, Sec.~3.1).
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

## S8. Longitudinal-acoustic strain pulse in a live lattice (qualitative)

**Summary of cuts.** Dropped: some method parameters and explanatory wording; caption shortened.

### Paragraph 1 of the short version

Original:

```latex
This section is a qualitative demonstration that the LAMMPS lattice degrees of freedom carry a propagating strain pulse; it does not involve the spin subsystem or the electron-temperature coupling. A bcc-Fe slab ($6\times6\times80$ conventional cells, $a=2.8665$~\AA, 5796 atoms after \texttt{create\_atoms}; periodic in $x,y$, free surfaces in $z$, slab thickness $\approx229$~\AA) is described by the Mishin EAM potential (Chamati \textit{et al.}, Surf.\ Sci.\ \textbf{600}, 1793 (2006)) alone, with no \texttt{spin/exchange} overlay. All atoms are initialized at 10~K, and the bottom six cells are impulsively heated by re-drawing their velocities at 2500~K (a stand-in for ultrafast surface heating; \texttt{fix ttm} is not used). The slab is then integrated microcanonically (\texttt{fix nve}, $\Delta t=1$~fs) for 4~ps. The thermal pressure of the hot layer launches a compressive strain pulse that propagates through the potential's interatomic forces. Fig.~S7 is a space--time map of the bin-averaged $z$-velocity $\langle v_z\rangle(z,t)$ (red: $+z$, blue: $-z$); black points mark the position of the maximum of $|\langle v_z\rangle|$ outside the heated layer, and the green dashed line is the polycrystalline Fe longitudinal sound velocity (5.9~km/s~$=59$~\AA/ps) for reference. A linear fit to the tracked maximum gives $\approx49$~\AA/ps, i.e.\ of the order of, but about 17\% below, this reference value; we do not attempt a quantitative comparison (the reference is not the [001] velocity of this potential, and the tracked feature is the velocity maximum, not the leading edge). The pulse reaches the opposite free surface only at the end of the 4~ps window, so reflection is not analyzed. Total energy is conserved to a maximum deviation of 0.029~eV from its initial value ($1.2\times10^{-6}$ relative, $5\times10^{-6}$~eV/atom) over the run (input and thermo log: \texttt{paper/revision/tests/s8\_phonon\_energy\_check.\{in,log\}}; script \texttt{paper/\allowbreak phase1\_phonon.py}).
```

Replacement:

```latex
A qualitative demonstration, without spins or electron-temperature coupling, that the LAMMPS lattice carries a propagating strain pulse. A bcc-Fe slab (5796 atoms, free surfaces in $z$, thickness $\approx229$~\AA) with the Mishin EAM potential (Chamati \textit{et al.}, Surf.\ Sci.\ \textbf{600}, 1793 (2006)) starts at 10~K; the bottom six cells are impulsively heated by re-drawing their velocities at 2500~K, and the slab is integrated with \texttt{fix nve} for 4~ps (Fig.~S7). The tracked maximum of $|\langle v_z\rangle|$ moves at $\approx49$~\AA/ps, about 17\% below the polycrystalline Fe longitudinal sound velocity (59~\AA/ps); no quantitative comparison is attempted (the reference is not the [001] velocity of this potential, and the tracked feature is the velocity maximum, not the leading edge). Total energy is conserved to 0.029~eV ($1.2\times10^{-6}$ relative) (\texttt{phase1\_phonon.py}, \texttt{s8\_phonon\_energy\_check.\{in,log\}}).
```

### Caption of Fig. S7

Original:

```latex
\textbf{Fig. S7:} Longitudinal-acoustic strain pulse in a live bcc-Fe lattice (EAM only, no spins) after impulsive heating of the bottom surface layer. Space--time map of $\langle v_z\rangle(z,t)$; red/blue = $+z$/$-z$ motion; black points = tracked $|\langle v_z\rangle|$ maximum (fit $\approx49$~\AA/ps); green dashed = polycrystalline Fe longitudinal sound velocity, 59~\AA/ps, for reference.
```

Replacement:

```latex
\textbf{Fig. S7:} Longitudinal-acoustic strain pulse in a live bcc-Fe lattice (EAM only, no spins). Space--time map of $\langle v_z\rangle(z,t)$; red/blue = $+z$/$-z$ motion; black points: tracked $|\langle v_z\rangle|$ maximum (fit $\approx49$~\AA/ps); green dashed: polycrystalline Fe longitudinal sound velocity, 59~\AA/ps.
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

## S9. Single-species Curie-temperature benchmark (bcc Fe)

**Summary of cuts.** Two paragraphs merged; lattice-parameter details dropped. The finite-size/finite-time caveat and the 'well known in the ASD literature' wording were kept faithful to the original. Caption shortened.

### Paragraph 1 of the short version

Original:

```latex
\textbf{Protocol.} A 2000-atom bcc-Fe block (EAM + \texttt{spin/exchange} hybrid/overlay, lattice frozen, no applied field) is equilibrated at ten bath temperatures $T=300$--1600~K via \texttt{fix langevin/spin} (no TTM coupling; a direct, single-bath spin-thermostat test distinct from the 3TM production runs), and the time-averaged order parameter $\langle|m|\rangle$ over the last half of each 4.8~ps run is recorded. This uses the validated LAMMPS SPIN example parameterization of Tranchida \textit{et al.} (J. Comput. Phys. \textbf{372}, 406 (2018)) for the \texttt{spin/exchange} radial function ($J_1=0.02726$~eV, $J_2=0.2171$, $J_3=1.841$~\AA), \textit{not} the Radu/Ostler literature GdFeCo exchange constants used elsewhere in this paper -- this benchmark validates the integrator's ability to reproduce a Curie-shaped ferromagnetic-to-paramagnetic transition per se, independent of the specific $J(r)$ parameterization used in the GdFeCo production runs.
```

```latex
\textbf{Result.} Fig.~S8 shows $\langle|m|\rangle(T)$: a clear ferromagnetic-to-paramagnetic transition, with $\langle|m|\rangle$ falling from 0.83 at 300~K to $<0.1$ by 900~K and saturating near a small residual finite-size/finite-time value ($\sim$0.03--0.05) at higher $T$. A steepest-descent-midpoint estimate gives $T_C^\mathrm{sim}\approx600$~K, well below the experimental $T_C(\mathrm{Fe})=1043$~K. This gap is expected and not an integrator artifact: classical (as opposed to quantum) Heisenberg-type spin models with this style of short-range $J(r)$ parameterization are well known in the ASD literature to underestimate $T_C$ relative to experiment by a similar factor, independent of the integrator used. The benchmark's purpose is to confirm the code reproduces a physically shaped Curie transition -- monotonic decay, a well-defined crossover region, and correct high-$T$ paramagnetic saturation -- not to hit the literature $T_C$ value exactly; the GdFeCo production runs of this paper use the independently, literature-calibrated Radu/Ostler exchange constants rather than this parameterization (main text, Sec.~2.4).
```

Replacement:

```latex
A 2000-atom bcc-Fe block (EAM + \texttt{spin/exchange}, lattice frozen) is equilibrated at ten bath temperatures $T=300$--1600~K with \texttt{fix langevin/spin} alone, and $\langle|m|\rangle$ is averaged over the last half of each 4.8~ps run. The exchange is the LAMMPS SPIN example parameterization of Tranchida \textit{et al.} (J. Comput. Phys. \textbf{372}, 406 (2018)), \textit{not} the Radu/Ostler GdFeCo constants (main text, Sec.~2.4). $\langle|m|\rangle$ falls from 0.83 at 300~K to $<0.1$ by 900~K, with a small finite-size/finite-time residual at higher $T$ (Fig.~S8). The steepest-descent midpoint, $T_C^\mathrm{sim}\approx600$~K, is well below the experimental 1043~K; classical Heisenberg-type models with this style of short-range $J(r)$ are known in the ASD literature to underestimate $T_C$ by a similar factor, and the benchmark tests the shape of the transition, not the value of $T_C$.
```

### Caption of Fig. S8

Original:

```latex
\textbf{Fig. S8:} bcc-Fe order parameter $\langle|m|\rangle$ vs.\ bath temperature (Tranchida-2018 SPIN-example parameterization), showing a Curie-shaped ferromagnetic-to-paramagnetic transition. Dashed grey: experimental $T_C(\mathrm{Fe})=1043$~K. Dotted red: steepest-descent-midpoint simulated estimate, $T_C^\mathrm{sim}\approx600$~K -- the expected classical-Heisenberg underestimate for this parameterization, not an integrator error (see text).
```

Replacement:

```latex
\textbf{Fig. S8:} bcc-Fe $\langle|m|\rangle$ vs.\ bath temperature (Tranchida-2018 parameterization). Dashed grey: experimental $T_C(\mathrm{Fe})=1043$~K; dotted red: $T_C^\mathrm{sim}\approx600$~K (see text).
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

## S10. Controlled test of the lattice and local-$T_e$ channels in a laser-heated Fe slab

**Summary of cuts.** Condensed from eight paragraphs to five (System, Arms, Pre-registered test, Results, Scope). Dropped: the paired sign-flip p values and r approx 0.07; the slope-frozen intervals and the front slope-flat interval (only the maximum percentages 5.0% and 9.6% and the slab slope-flat interval are kept); the post-hoc 0.35 ps 'flat arm demagnetizes slightly more' detail; the separate Reproducibility paragraph (script names now in the Scope parenthesis, directory paths dropped). Kept: rule written before runs, 'not independently timestamped', commit 13d4fa9, Bonferroni threshold, all verdicts, post-hoc labels, the depth-ratio interval. Table S1 caption unchanged; Fig. S9 caption shortened.

### Paragraph 1 of the short version

Original:

```latex
\textbf{Question.} The GdFeCo production runs use a frozen lattice and a spatially uniform electron temperature. This section asks, in a setting where all channels can be switched on and off one at a time, how much each of three ingredients changes the laser-induced demagnetization: (i) magnetoelastic modulation of the exchange by lattice strain, (ii) lattice motion as such, and (iii) depth resolution of the electron temperature.
```

```latex
\textbf{System.} A bcc-Fe slab of $100\times6\times6$ conventional cells ($a=2.8665$~\AA, 7200 atoms, thickness 28.7~nm along $x$, periodic laterally, 4~nm vacuum on each side of the slab) is described by the Mishin EAM potential overlaid with \texttt{spin/exchange} in the Tranchida-2018 parameterization (Sec.~S9; $\mu=2.2\,\mu_B$, uniaxial anisotropy $5\times10^{-5}$~eV along $z$). After 10~ps of equilibration at 300~K (global Langevin baths; spins only in the rigid-lattice arms), a 0.1~ps rectangular pulse is absorbed through the source term of \texttt{fix ttm/mod} with an exponential profile of 1/$e$ depth $\approx$10~nm from the left ($x=0$) surface, nominal absorbed fluence $I_0\tau=1$~mJ/cm$^2$. The electron subsystem uses a 64-cell grid along $x$ (5.73~\AA\ cells), constant $C_e$ ($5\times10^{-5}$~eV/K per electron, 2 electrons per atom), $D_e=1.2\times10^4$~\AA$^2$/ps and $\gamma_p=20$ (metal units); the spin bath is \texttt{fix langevin/spin/ttm} with $\alpha_t=0.05$. Each run lasts 15~ps after the pulse onset; $\langle|m|\rangle$ is recorded every 0.05~ps in 4-lattice-constant (1.15~nm) bins along $x$. Two regions are analyzed: \emph{slab} (all bins except the two surface bins) and \emph{front} (the five bins at depth $\approx$0.9--6.6~nm below the irradiated surface).
```

Replacement:

```latex
\textbf{System.} The GdFeCo runs use a frozen lattice and a uniform $T_e$; here, in a laser-heated Fe slab, these channels are switched on and off one at a time. The slab (7200 atoms, 28.7~nm thick; Mishin EAM + \texttt{spin/exchange}, Tranchida-2018, S9) absorbs, after 10~ps at 300~K, a 0.1~ps pulse through \texttt{fix ttm/mod} (1/$e$ depth $\approx$10~nm, $I_0\tau=1$~mJ/cm$^2$), with the spin bath \texttt{fix langevin/spin/ttm} ($\alpha_t=0.05$). $\langle|m|\rangle$ is recorded for 15~ps in the \emph{slab} (all bins except the two surface bins) and \emph{front} (depth $\approx$0.9--6.6~nm) regions.
```

### Paragraph 2 of the short version

Original:

```latex
\textbf{Arms.} Four arms differ in one ingredient each:
\begin{itemize}
\item \emph{slope}: live lattice with the Tranchida $J(r)$ ($d\ln J/d\ln r=-2.94$ at the nearest-neighbor distance), so strain modulates the exchange;
\item \emph{flat}: live lattice with $J(r)$ re-derived to be flat at the nearest-neighbor distance (cutoff 2.70~\AA, nearest neighbors only) and the same mean-field $zJ$ as \emph{slope}, so strain does not modulate the exchange to first order;
\item \emph{frozen}: rigid perfect lattice; the spin bath replays the $T_e(x,t)$ recorded (every 0.02~ps) in the \emph{slope} run with the same seed number;
\item \emph{uniform}: as \emph{frozen}, but at each time $T_e$ is replaced throughout the slab by its depth average (weights = overlap of each grid cell with the slab; with constant $C_e$ this conserves the electron energy).
\end{itemize}
The first three arms thus all see a depth-resolved $T_e(x,t)$ (computed in \emph{slope} and \emph{flat}, replayed in \emph{frozen}), and only \emph{uniform} differs in its spatial distribution. The three comparisons each change one ingredient: \emph{slope} vs \emph{flat} the strain modulation of $J$, \emph{slope} vs \emph{frozen} lattice motion, \emph{frozen} vs \emph{uniform} the spatial resolution of $T_e$.
Each arm has eight independent realizations (seeds 21--28; \emph{uniform} runs use LAMMPS seeds 31--38). Fig.~S9(a) shows the two electron-temperature inputs: at 0.1~ps the local $T_e$ falls from $\approx$1460~K at the surface to $\approx$380~K at the back, while the depth average is 719~K; the profile becomes nearly flat after $\sim$3~ps.
```

Replacement:

```latex
\textbf{Arms} (eight realizations each). \emph{slope}: live lattice, Tranchida $J(r)$ ($d\ln J/d\ln r=-2.94$ at the nearest-neighbor distance); \emph{flat}: live lattice, $J(r)$ flat there (nearest neighbors only, same mean-field $zJ$), testing the strain modulation of $J$; \emph{frozen}: rigid lattice replaying the $T_e(x,t)$ of the slope run with the same seed number, testing lattice motion as such; \emph{uniform}: as frozen, with $T_e$ replaced by its energy-conserving depth average, testing the depth resolution of $T_e$. At 0.1~ps the local $T_e$ falls from $\approx$1460~K at the surface to $\approx$380~K at the back (depth average 719~K); the profile is nearly flat after $\sim$3~ps (Fig.~S9a).
```

### Paragraph 3 of the short version

Original:

```latex
\textbf{Pre-registered test.} The decision rule was written into the analysis script before the corresponding runs were started (\texttt{e1\_ens\_decide.py}: slope vs flat, 2026-12-08 16:15~KST; slope vs frozen, 20:10~KST; frozen vs uniform, 22:10~KST). These times are not independently timestamped: the script was first committed together with the results (git commit 13d4fa9). The executed design (four arms, permutation test on $\langle|m|\rangle$) replaced the strain-echo comparison of the first revision plan. For each run $i$, $y_i(t)$ is the regional $\langle|m|\rangle$ after a 0.5~ps running mean; $\bar D(t)$ is the difference of the two arm means and $S=\max_t|\bar D(t)|$. The null distribution is the exact permutation over all $\binom{16}{8}=12870$ splits of the 16 runs into two groups of eight; an effect is declared if $p<0.025$ in either region (Bonferroni over two regions). The time window is 0--5~ps for slope vs flat and 0--15~ps for the other two comparisons; in practice the running-mean edges are excluded, so the windows are 0.5--5 and 0.5--14.5~ps. A secondary statistic is the demagnetization depth $A_i=y_i^\mathrm{raw}(0)-\min_t y_i(t)$, tested with the same permutation. When no effect is detected, the 95th percentile $q_{95}$ of the permutation null is reported: it is the observed difference that would have been needed for $p<0.05$, and a true difference of that size would be detected only about half the time.
```

Replacement:

```latex
\textbf{Pre-registered test.} The decision rule was written into \texttt{e1\_ens\_decide.py} before the corresponding runs were started (2026-12-08); this is not independently timestamped, because the script was first committed together with the results (git commit 13d4fa9). The statistic $S=\max_t|\bar D(t)|$ is the largest difference of the arm means of the regional $\langle|m|\rangle$ (0.5~ps running mean; 0.5--5~ps for slope vs flat, 0.5--14.5~ps otherwise), tested against the exact permutation null over all $\binom{16}{8}=12870$ splits; an effect is declared if $p<0.025$ in either region (Bonferroni). The demagnetization depth $A$ is a secondary statistic. $q_{95}$ is the difference needed for $p<0.05$; a true difference of that size would be detected only about half the time.
```

### Paragraph 4 of the short version

Original:

```latex
\textbf{Results.} Table~S1 and Fig.~S9 summarize the three comparisons ($p=0.0002=2/12870$ is the smallest value the test can return). Neither the exchange modulation by strain (slope vs flat) nor lattice motion as such (slope vs frozen, which also differs in the 300~K thermal disorder of the live lattice) changes $\langle|m|\rangle$ detectably: the observed differences are below the 95th percentile of the permutation null, $q_{95}\approx0.010$ (slab) and $\approx0.035$ (front). As post-hoc effect sizes (Welch 95\% intervals on the difference of the arm-mean minima of $\langle|m|\rangle$, eight runs per arm), slope $-$ flat is $+0.007$ [0.001, 0.013] (slab) and $+0.023$ [$-0.005$, 0.051] (front), and slope $-$ frozen is $-0.001$ [$-0.006$, 0.004] and $+0.010$ [$-0.012$, 0.033] (\texttt{e1\_effect\_sizes.py}); relative to the demagnetization depth of the slope arm (0.256 slab, 0.54 front) the largest interval ends are 5.0\% (slab) and 9.6\% (front), i.e.\ $\approx$5\% and $\approx$10\%. The slab slope $-$ flat interval just excludes zero; at the minimum ($\approx$0.4~ps) lattice strain has barely developed, so we attribute this small difference to the different static exchange models of the two arms (nearest-neighbour-only vs three-shell), as in post-hoc check (1) below. In contrast, replacing the depth-resolved $T_e$ by its depth average changes the response strongly: the front region demagnetizes to $\langle|m|\rangle\approx0.25$ under the local $T_e$ but only to $\approx0.56$ under the uniform one (raw ensemble minima), and the slab-averaged demagnetization depth is 10\% larger under the local $T_e$ (ratio 1.10, Fieller 95\% interval [1.06, 1.14] over the 8+8 runs; post hoc, \texttt{e1\_depth\_ratio\_ci.py}) although the deposited electron energy is the same. We attribute the last point to the non-linear dependence of the transient spin disorder on $T_e$: the extra demagnetization of the hot surface layer outweighs the reduced demagnetization of the cooler back of the slab. By $\sim$3~ps, when the electron profile has flattened, all four arms recover to the same $\langle|m|\rangle$ (0.78 at 15~ps).
```

```latex
\textbf{Post-hoc checks (not part of the pre-registered decision).} (1) The pre-registered statistic does not see $t<0.5$~ps, where the raw $\langle|m|\rangle$ reaches its minimum ($\approx$0.3--0.5~ps). Repeating the permutation test on the unsmoothed frames at 0--0.5~ps gives, for slope vs flat, $\max|\bar D|=0.009$ (slab, $p=0.052$) and 0.038 (front, $p=0.045$), both at 0.35~ps with the \emph{flat} arm demagnetizing slightly more; these do not pass the 0.025 threshold, and since lattice strain has barely developed at 0.35~ps, a real difference at this time would more plausibly reflect the different static exchange models of the two arms (nearest-neighbor-only vs three-shell) than magnetoelastic coupling. Slope vs frozen gives $p=0.11$ (slab) and 0.23 (front); frozen vs uniform again gives $p=0.0002$ in both regions. (2) Matched seed numbers share inputs (frozen and uniform replay the $T_e$ of the slope run with the same number), and the residual $\langle|m|\rangle$ of matched runs is correlated (slab, 0--15~ps: $r\approx0.4$ for slope--frozen and frozen--uniform; $\approx0.07$ for slope--flat). The unpaired permutation is therefore conservative. A paired sign-flip test ($2^8=256$ sign patterns, same statistic and windows) gives the same verdicts: $p=0.27$/0.34 (slope vs flat, slab/front), 0.20/0.79 (slope vs frozen), and 0.0078 (the smallest attainable value) in both regions for frozen vs uniform.
```

Replacement:

```latex
\textbf{Results.} ($p=0.0002$ is the smallest value the test can return.) Neither the strain modulation of $J$ nor lattice motion (which also adds thermal disorder) changes $\langle|m|\rangle$ detectably (Table~S1); post-hoc Welch 95\% intervals on the difference of the arm-mean minima reach at most 5.0\% (slab) and 9.6\% (front) of the demagnetization depth of the slope arm (\texttt{e1\_effect\_sizes.py}). The slab slope $-$ flat interval, $+0.007$ [0.001, 0.013], just excludes zero; because lattice strain has barely developed at the minimum ($\approx$0.4~ps), we attribute it to the different static exchange models of the two arms (nearest-neighbour-only vs three-shell). Replacing the local $T_e$ by its depth average changes the response strongly: the front region demagnetizes to $\langle|m|\rangle\approx0.25$ under the local $T_e$ but only to $\approx0.56$ under the uniform one, and the slab demagnetization depth is 10\% larger at equal deposited energy (ratio 1.10, Fieller 95\% interval [1.06, 1.14]; post hoc, \texttt{e1\_depth\_ratio\_ci.py}), which we attribute to the non-linear dependence of the transient spin disorder on $T_e$. Post-hoc checks on the unsmoothed frames at 0--0.5~ps, which the pre-registered statistic does not see (slope vs flat: $p=0.052$ and 0.045, not passing 0.025), and a paired sign-flip test give the same verdicts (\texttt{e1\_early\_posthoc.py}, \texttt{e1\_paired\_posthoc.py}, \texttt{e1\_paircorr\_posthoc.py}).
```

### Paragraph 5 of the short version

Original:

```latex
\textbf{Scope.} These results hold for one material (Fe with the Tranchida exchange, not GdFeCo), one thickness (28.7~nm against a 10~nm absorption depth), one fluence (1~mJ/cm$^2$; peak surface $T_e\approx1.5\times10^3$~K, so the front few nm transiently exceed $T_C^\mathrm{sim}\approx600$~K of Sec.~S9) and the first 15~ps; no magnetostrictive (strain-dependent anisotropy) term is included, only the distance dependence of $J$ (main text, Sec.~2.2). Within this scope they support two statements about the main text. First, for Fe at this fluence, freezing the lattice does not change the sub-15~ps demagnetization beyond the bounds above; this supports, but for GdFeCo does not prove, the frozen-lattice approximation of the main-text runs. Second, the electron temperature must be resolved on the length scale over which it varies: the uniform-$T_e$ GdFeCo runs describe a volume element small compared with the absorption depth (the 8788-atom cell is $\approx$4.7~nm on a side), and extending them to films thicker than the absorption depth requires the depth-resolved coupling that \texttt{fix langevin/spin/ttm} provides.
```

Replacement:

```latex
\textbf{Scope.} One material (Fe with the Tranchida exchange, not GdFeCo), one thickness, one fluence (the front few nm transiently exceed $T_C^\mathrm{sim}\approx600$~K of S9), the first 15~ps, and no magnetostrictive term (main text, Sec.~2.2). Within this scope, freezing the lattice does not change the sub-15~ps demagnetization of Fe beyond the bounds above; this supports, but for GdFeCo does not prove, the frozen-lattice approximation. The uniform-$T_e$ GdFeCo runs describe a volume element ($\approx$4.7~nm on a side) small compared with the absorption depth; thicker films require the depth-resolved coupling of \texttt{fix langevin/spin/ttm} (\texttt{e1\_slab.py}, \texttt{run\_ens.sh}, \texttt{run\_frozen.sh}, \texttt{make\_figS\_e1.py}).
```

### Deleted paragraph

Original:

```latex
\textbf{Reproducibility.} Driver \texttt{paper/\allowbreak revision/\allowbreak e1/\allowbreak e1\_slab.py} (input generation; \texttt{tetable}, with \texttt{-{}-uniform}, builds the replay tables), launch scripts \texttt{run\_ens.sh} and \texttt{run\_frozen.sh}, pre-registered decision \texttt{e1\_ens\_decide.py}, post-hoc checks \texttt{e1\_early\_posthoc.py}, \texttt{e1\_paired\_posthoc.py} and \texttt{e1\_paircorr\_posthoc.py}; outputs in \texttt{paper/\allowbreak revision/\allowbreak e1/\allowbreak ens\_results/}; figure script \texttt{paper/\allowbreak figure/\allowbreak make\_figS\_e1.py}.
```

Replacement: deleted.
Where it lives now: script names gathered into the closing parenthesis of the section; paths and result/ledger file names dropped.

### Caption of Fig. S9

Original:

```latex
\textbf{Fig. S9:} Lattice and local-$T_e$ controls in a laser-heated bcc-Fe slab (28.7~nm, 1~mJ/cm$^2$, 8 realizations per arm). (a) Electron temperature of one recording run (slope, seed 21) vs depth at four times (solid) and its depth average replayed in the \emph{uniform} arm (dashed); grey band: front region. (b,c) Ensemble-mean $\langle|m|\rangle(t)$, unsmoothed, in the slab and front regions for the four arms; the time axis is linear below 1~ps and logarithmic above. (d) Arm differences $\bar D(t)$ in the front region (0.5~ps running mean, the pre-registered statistic); dotted lines: $\pm q_{95}$ of each comparison's permutation null over its pre-registered window; grey band: $t<0.5$~ps, not covered by the running-mean statistic.
```

Replacement:

```latex
\textbf{Fig. S9:} Lattice and local-$T_e$ controls in a laser-heated bcc-Fe slab. (a) $T_e$ of one slope run vs depth at four times (solid) and its depth average replayed in \emph{uniform} (dashed); grey: front region. (b,c) Ensemble-mean $\langle|m|\rangle(t)$, unsmoothed, slab and front regions. (d) $\bar D(t)$ in the front region (0.5~ps running mean); dotted: $\pm q_{95}$ over each pre-registered window; grey band: $t<0.5$~ps, not covered by the statistic.
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

## S11. GdFeCo switching driven by a self-consistent two-temperature source term

**Summary of cuts.** Condensed from eight paragraphs to four. Dropped: the 3.4 A first-version cell values in prose (the McNemar comparison p>=0.37 and 'up to 3 of 8 runs' are kept; the points remain in Fig. S10a), the peak T_e 980 K figure, the mean interval duration 0.1-1.5 ps, the 'other two runs cross zero late' detail, the heat-capacity values and the 433/428 K energy balance, the parenthesis about the earlier t_end-only analysis of the step-profile diagram, and the separate Reproducibility paragraph (script names now in the Scope parenthesis; results/ledger paths dropped). Kept: the criterion recorded before the repeat, the post-hoc definition of the sign criterion, the weak pre-recorded status of the same-sign interval, the scope limits. Captions of Table S2 and Fig. S10 shortened.

### Paragraph 1 of the short version

Original:

```latex
\textbf{Question.} The production GdFeCo runs prescribe the electron temperature as a three-stage step profile (peak $T_e^0$ for $0.2d$~ps, $T_e^0/2$ for $0.2d$~ps, then 300~K). This section asks whether the conclusions drawn from those runs survive when $T_e(t)$ is instead produced self-consistently by a laser source term and electron--phonon relaxation, as in the two-temperature model (2TM) used by the GdFeCo atomistic literature. Before the runs we recorded the criterion: if the switching threshold or the transient ferromagnetic-like state of the step-profile runs is not reproduced, the interpretation of the step-profile results is to be narrowed.
```

Replacement:

```latex
\textbf{Question.} Do the step-profile conclusions survive when $T_e(t)$ comes self-consistently from a laser source term and electron--phonon relaxation (two-temperature model, 2TM)? Before the runs we recorded the criterion: if the switching threshold or the transient ferromagnetic-like state of the step-profile runs is not reproduced, the interpretation of the step-profile results is to be narrowed.
```

### Paragraph 2 of the short version

Original:

```latex
\textbf{System.} Production GdFeCo model (set R, $N=8788$, $\alpha_t=0.01$ for both species, moment correction with FDT-consistent noise), with \texttt{fix ttm} replaced by \texttt{fix ttm/mod} on a $2\times2\times2$ grid with the laser source switched on and uniform heating (absorption depth set much larger than the 4.7~nm cell). The electron heat capacity is $C_e=\gamma_eT_e$ and the electron--phonon coupling $G_{ep}$ is mapped onto the friction $\gamma_p$ of \texttt{fix ttm/mod} through $G_{ep}=3nk_B\gamma_p\langle1/m\rangle$. No published GdFeCo 2TM parameter set traces back to a measurement (Jakobs and Atxitia state that ``the exact values of the parameters entering the TTM in GdFeCo are still unknown''), so two literature sets are run: \textbf{JA22}, $\gamma_e=600$~J\,m$^{-3}$\,K$^{-2}$, $G_{ep}=7\times10^{17}$~W\,m$^{-3}$\,K$^{-1}$, 55~fs pulse (F.~Jakobs and U.~Atxitia, arXiv:2206.13593, Sec.~II.C); and \textbf{VAMP}, $\gamma_e=222$~J\,m$^{-3}$\,K$^{-2}$, $G_{ep}=6.6\times10^{17}$~W\,m$^{-3}$\,K$^{-1}$, 50~fs pulse (VAMPIRE defaults, \texttt{src/simulate/sim.cpp}, commit 525bc27). Both were read from the primary text or source. \texttt{fix ttm/mod} has no Gaussian option, so the pulse is rectangular with the stated width. Because the electrons can only cool by giving energy to the lattice, the lattice must move: atoms carry their real masses and interact through the model Morse potential of the E2 test (fit to $a=3.6$~\AA, cohesive energy 4.2~eV, bulk modulus 100~GPa). The exchange is the production $J(r)$ ($\eta=0$) with the cutoff at 3.0~\AA, between the first (2.55~\AA) and second (3.6~\AA) neighbour shells. A first version used the production cutoff of 3.4~\AA; with a moving lattice that cutoff lets second-neighbour pairs enter the exchange intermittently, where $J$ is still 0.78 of its nearest-neighbour value, which in the E2 test (S12) lowered $P$ by up to 0.15. We therefore repeated all 96 runs at 3.0~\AA\ with the same seeds; the criterion for keeping the conclusions below was recorded before the repeat ($P\leq0.25$ at $3\times10^8$ and $P\geq0.75$ at $4\times10^8$~J\,m$^{-3}$ for JA22, and a same-sign interval in at least 75\% of reversing runs). The results below are those of the 3.0~\AA\ runs; the first version is compared at the end of this section. The lattice heat capacity is therefore the classical Dulong--Petit value, $3nk_B=3.55\times10^6$~J\,m$^{-3}$\,K$^{-1}$ (JA22 quote $3.8\times10^6$, VAMPIRE $2.3\times10^6$). The cell has no heat sink: the absorbed energy stays in it, and the final temperature is fixed by the energy balance (for JA22 at $E_\mathrm{abs}=5\times10^8$~J\,m$^{-3}$ the balance gives 433~K; the runs end at 428~K).
```

```latex
\textbf{Protocol.} 5~ps at 300~K with $\alpha=0.1$ (fast equilibration of the slow Gd sublattice), 2~ps at 300~K with $\alpha=0.01$, then the pulse and 20~ps of free evolution, $\Delta t=0.2$~fs. Absorbed energy density $E_\mathrm{abs}=3$--$8\times10^8$~J\,m$^{-3}$ in steps of $10^8$ (for comparison, Jakobs \textit{et al.}, Phys.\ Rev.\ B \textbf{103}, 104422 (2021), estimate $\approx5\times10^8$~J\,m$^{-3}$ absorbed in the experiment they model), 8 realizations per cell, each with its own alloy configuration and seeds; 96 runs.
```

```latex
\textbf{Switching criteria.} The production criterion (both sublattice $m_z$ reversed with $|m_z|>0.2$ at the end of the run) is reported unchanged. Because this cell has no heat sink, at high $E_\mathrm{abs}$ it ends at 450--520~K with a reduced order parameter, and the production criterion then fails even when both sublattices have reversed. We therefore also report a sign criterion: both sublattice $m_z$ reversed in sign, averaged over the last 2~ps, with no sign change of $m_{z,\mathrm{Fe}}$ inside that window. The sign criterion was defined after the final states had been inspected.
```

Replacement:

```latex
\textbf{System and protocol.} The production model with \texttt{fix ttm/mod} (uniform heating, rectangular pulses, $C_e=\gamma_eT_e$). No published GdFeCo 2TM parameter set traces back to a measurement, so two literature sets are run: \textbf{JA22}, $\gamma_e=600$~J\,m$^{-3}$\,K$^{-2}$, $G_{ep}=7\times10^{17}$~W\,m$^{-3}$\,K$^{-1}$, 55~fs pulse (F.~Jakobs and U.~Atxitia, arXiv:2206.13593), and \textbf{VAMP}, $\gamma_e=222$, $G_{ep}=6.6\times10^{17}$ (same units), 50~fs pulse (VAMPIRE defaults, \texttt{src/simulate/sim.cpp}, commit 525bc27). The atoms move (the electrons cool only into the lattice) under the Morse potential of S12, with the production $J(r)$ cut off at 3.0~\AA; the cell has no heat sink. After the 300~K preparation of S0 the pulse is followed by 20~ps; $E_\mathrm{abs}=3$--$8\times10^8$~J\,m$^{-3}$ (Jakobs \textit{et al.}, Phys.\ Rev.\ B \textbf{103}, 104422 (2021), estimate $\approx5\times10^8$~J\,m$^{-3}$ absorbed in the experiment they model), 8 realizations per cell, 96 runs. A first version at the production cutoff of 3.4~\AA\ (see S12) was repeated at 3.0~\AA\ with the same seeds, with the criterion for keeping the conclusions recorded before the repeat ($P\leq0.25$ at $3\times10^8$ and $P\geq0.75$ at $4\times10^8$~J\,m$^{-3}$ for JA22, and a same-sign interval in at least 75\% of reversing runs). Because the closed cell ends hot and weakly ordered at high $E_\mathrm{abs}$, where the production criterion fails even after both sublattices reverse, the sign criterion of S6 is also reported; it was defined after the final states had been inspected.
```

### Paragraph 3 of the short version

Original:

```latex
\textbf{Results.} (i) \emph{Threshold.} With JA22, 1 of 8 runs reverses at $3\times10^8$~J\,m$^{-3}$ ($T_e$ peaks at 980~K) and 7 of 8 at $4\times10^8$. With VAMP, whose smaller $\gamma_e$ gives a higher $T_e$ for the same energy, 7/8 reverse already at $3\times10^8$. A switching threshold therefore exists, at an absorbed energy of the same order as the experimental estimate above. (ii) \emph{Transient ferromagnetic-like state.} 69 of the 71 sign-reversed runs pass through an interval in which both sublattices have the same sign, as in the step-profile runs (Fig.~S10c). Its mean duration grows with $E_\mathrm{abs}$, from 0.1 to 1.5~ps. With a 0.02 threshold the interval follows almost from the order of the reversals (Fe crosses zero while $|m_{z,\mathrm{Gd}}|>0.02$), and it also occurs in runs that end unreversed (Table~S2); the criterion for this feature was recorded before the 3.0~\AA\ repeat but after the 3.4~\AA\ results with the same seeds were known, so its pre-recorded status carries little weight. In the other two, $m_{z,\mathrm{Fe}}$ crosses zero late (2.7 and 4.4~ps), and no interval with both $|m_z|>0.02$ is detected. (iii) \emph{No cutoff in peak $T_e$.} With VAMP, 8 of 8 runs reverse at peak $T_e\approx2260$~K and 4 of 8 at 2450~K. In the 2TM the electrons fall below 1000~K within 0.65--0.75~ps of the pulse in these cells (Fig.~S10b), a short dwell at high temperature. This agrees with the step-profile runs judged at 20~ps (S6), which switch at $T_e^0\geq2000$~K for short dwell and, from the $T=0$ start, lose part of the switching only for the longest dwell ($d=7$--8); from the 300~K start the reduction grows progressively with the dwell from $d\approx4$--5 (S14). (When these E3 runs were first analysed, the step-profile phase diagram had been judged only at $t_\mathrm{end}$ and appeared to show no switching above $\approx2000$~K; S6 shows that this was a read-out-time effect.) (iv) \emph{Upper end.} At 7--$8\times10^8$~J\,m$^{-3}$ the closed cell ends at 480--520~K with $|\mathbf m_\mathrm{Fe}|\approx0.1$--0.3, close to losing order, and the sign of $m_z$ is no longer a reliable read-out (4--6 of 8 reversed). This upper limit reflects the missing heat sink: a real film loses heat to its substrate. All three features meet the criterion recorded before the repeat.
```

```latex
\textbf{First version (cutoff 3.4~\AA).} With the same seeds, the first version gave, by the sign criterion, 0/8 and 8/8 for JA22 at 3 and $4\times10^8$~J\,m$^{-3}$, a same-sign interval in 69 of 74 reversing runs, and 7/8 for VAMP at peak $T_e\approx2260$ and 2450~K (Fig.~S10a, open grey markers). Paired by seed, no cell differs significantly between the two cutoffs (exact McNemar $p\geq0.37$ in every cell). The conclusions do not depend on the cutoff, although single cells differ by up to 3 of 8 runs.
```

Replacement:

```latex
\textbf{Results.} (i) \emph{Threshold.} JA22: 1/8 reverse at $3\times10^8$~J\,m$^{-3}$, 7/8 at $4\times10^8$; VAMP (smaller $\gamma_e$, higher $T_e$): 7/8 already at $3\times10^8$. A threshold exists, at an absorbed energy of the same order as the experimental estimate. (ii) \emph{Transient ferromagnetic-like state.} 69 of the 71 sign-reversed runs pass through a same-sign interval (Fig.~S10c). With a 0.02 threshold the interval follows almost from the order of the reversals and also occurs in runs that end unreversed (Table~S2), and its criterion was recorded after the 3.4~\AA\ results with the same seeds were known, so its pre-recorded status carries little weight. (iii) \emph{No cutoff in peak $T_e$.} With VAMP, 8 of 8 runs reverse at peak $T_e\approx2260$~K and 4 of 8 at 2450~K, where the electrons fall below 1000~K within 0.65--0.75~ps (Fig.~S10b), as in the step-profile runs judged at 20~ps (S6, S14). (iv) At 7--$8\times10^8$~J\,m$^{-3}$ the closed cell nearly loses order and the sign of $m_z$ is no longer a reliable read-out (missing heat sink). All three features meet the criterion recorded before the repeat. Paired by seed, no cell of the 3.4~\AA\ version (Fig.~S10a, open grey) differs significantly (exact McNemar $p\geq0.37$), although single cells differ by up to 3 of 8 runs.
```

### Paragraph 4 of the short version

Original:

```latex
\textbf{Scope.} One spatially uniform cell (no depth dependence), a model lattice potential, rectangular pulses, and 8 realizations per cell, so the 95\% intervals are wide (a 0/8 or 8/8 cell bounds $P$ only to within 0.32 of 0 or 1). The two parameter sets differ threefold in $\gamma_e$, and the threshold moves with them. The test supports the existence of a threshold and of the transient same-sign state under self-consistent heating; it does not provide a quantitative threshold for real GdFeCo.
```

```latex
\textbf{Reproducibility.} Driver \texttt{paper/\allowbreak revision/\allowbreak e3/\allowbreak e3\_campaign.py} and \texttt{e3\_gdfeco.py} (parameter sources: \texttt{twotm\_params\_sources.md}); the 3.0~\AA\ repeat is campaign E3c of \texttt{paper/\allowbreak revision/\allowbreak longtail/\allowbreak lt\_scans.py}. Analysis \texttt{e3\_analyze.py} (3.4~\AA: \texttt{results/\allowbreak e3\_runs.csv}, \texttt{e3\_cells.csv}, \texttt{e3\_summary.txt}) and \texttt{e3\_analyze.py c30} (3.0~\AA: \texttt{results/\allowbreak e3c\_*}); figure \texttt{paper/\allowbreak figure/\allowbreak make\_figS\_e3.py}. Ledgers and per-run time series are in \texttt{paper/\allowbreak revision/\allowbreak e3/\allowbreak results/\allowbreak } and \texttt{paper/\allowbreak revision/\allowbreak longtail/\allowbreak }.
```

Replacement:

```latex
\textbf{Scope.} One spatially uniform cell, a model lattice potential, rectangular pulses, and 8 realizations per cell (a 0/8 or 8/8 cell bounds $P$ only to within 0.32 of 0 or 1); the threshold moves with the threefold difference in $\gamma_e$ between the two sets. The test supports the existence of a threshold and of the transient same-sign state under self-consistent heating; it does not provide a quantitative threshold for real GdFeCo (\texttt{e3\_campaign.py}, \texttt{e3\_gdfeco.py}, \texttt{twotm\_params\_sources.md}, campaign E3c of \texttt{lt\_scans.py}, \texttt{e3\_analyze.py}, \texttt{make\_figS\_e3.py}).
```

### Caption of Table S2

Original:

```latex
\textbf{Table S2:} E3 results per cell, exchange cutoff 3.0~\AA\ (means over 8 runs; peak $T_e$ from the grid output every 0.05~ps). $|\mathbf m_\mathrm{Fe}|$ is the norm of the Fe sublattice magnetization averaged over the last 2~ps. The last column counts all 8 runs of a cell, reversing or not, that have an interval in which $m_{z,\mathrm{Fe}}$ and $m_{z,\mathrm{Gd}}$ share a sign with both $|m_z|>0.02$ (e.g.\ VAMP, $7\times10^8$~J\,m$^{-3}$: 8/8 with an interval, 4/8 reversed).
```

Replacement:

```latex
\textbf{Table S2:} E3 results per cell, cutoff 3.0~\AA\ (means over 8 runs). $|\mathbf m_\mathrm{Fe}|$: Fe sublattice magnetization norm over the last 2~ps. Last column: runs of the cell, reversing or not, with an interval in which $m_{z,\mathrm{Fe}}$ and $m_{z,\mathrm{Gd}}$ share a sign with both $|m_z|>0.02$.
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

### Caption of Fig. S10

Original:

```latex
\textbf{Fig. S10:} Self-consistent 2TM pulse in GdFeCo, exchange cutoff 3.0~\AA. (a) Switching probability against absorbed energy density for the two 2TM parameter sets, by the sign criterion (solid) and the production criterion $|m_z|>0.2$ (dotted, offset slightly to the right); Wilson 95\% intervals, $n=8$. Open grey markers: sign criterion in the first version (cutoff 3.4~\AA, same seeds). (b) Electron (blue) and lattice (grey) temperature for JA22 at three energies, mean of 8 runs. (c) Sublattice $m_z$ for one JA22 run at $5\times10^8$~J\,m$^{-3}$; grey: interval in which both sublattices share a sign.
```

Replacement:

```latex
\textbf{Fig. S10:} Self-consistent 2TM pulse in GdFeCo, cutoff 3.0~\AA. (a) $P$ against absorbed energy density, sign criterion (solid) and $|m_z|>0.2$ (dotted); Wilson 95\% intervals, $n=8$; open grey: sign criterion at cutoff 3.4~\AA\ (same seeds). (b) Electron (blue) and lattice (grey) temperature, JA22, three energies, mean of 8 runs. (c) Sublattice $m_z$ of one JA22 run at $5\times10^8$~J\,m$^{-3}$; grey: shared-sign interval.
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

## S12. GdFeCo with a moving model lattice

**Summary of cuts.** Condensed from eight paragraphs to five. Dropped: the list of the five boundary cells (now defined only by the P range 0.5-0.75 in the T=0-start diagram, plus the 1100 K, d=3 exception), the frozen-arm range P=0.50-0.85 and the per-eta pooled Delta P prose for the boundary cells (they remain in Table S3), and the separate Reproducibility paragraph (script names in the Scope parenthesis). Kept: the pre-recorded outcome and rule, the verdict that the rule is not met, the weak-sensitivity caveat, the uncorrected-for-three-eta note, the t_end delay. Table S3 caption unchanged.

### Paragraph 1 of the short version

Original:

```latex
\textbf{Question.} The GdFeCo production runs freeze the lattice. This section asks whether letting the lattice move, with an exchange that depends on the interatomic distance, changes the switching probability. No validated Fe--Gd interatomic potential is available, so the lattice is a model. The planned outcome if all differences fell inside their confidence intervals was recorded before the runs (revision plan, 2026-12-08): ``GdFeCo AOS is adequately described by a rigid lattice in this range''. By that rule the outcome at the planned read-out ($t_\mathrm{end}$) is not a null result: with the corrected cutoff, the intervals for $\eta=3$ and 6 exclude zero (Table~S3, second row).
```

Replacement:

```latex
\textbf{Question.} Does a moving model lattice (no validated Fe--Gd potential exists) with a distance-dependent exchange change $P$? The planned outcome if all differences fell inside their intervals was recorded before the runs (revision plan, 2026-12-08): ``GdFeCo AOS is adequately described by a rigid lattice in this range''. By that rule the outcome at the planned read-out ($t_\mathrm{end}$) is not a null result: with the corrected cutoff, the intervals for $\eta=3$ and 6 exclude zero (Table~S3, second row).
```

### Paragraph 2 of the short version

Original:

```latex
\textbf{System.} Production GdFeCo model (set R, $N=8788$, $\alpha_t=0.01$, step-profile $T_e(t)$, moment correction with FDT-consistent noise). In the \emph{live} arms the atoms move with their real masses (Fe 55.85, Gd 157.25~u) under a single Morse pair potential fitted to the fcc lattice constant $a=3.6$~\AA, a cohesive energy of 4.2~eV/atom and a bulk modulus of 100~GPa (\texttt{fit\_morse.py}; cutoff 6~\AA), and the lattice is heated by the same $T_e(t)$ through the electron--phonon friction of \texttt{fix ttm} ($\gamma_p=20$). The exchange keeps the production form of \texttt{pair\_style spin/exchange} and the literature value $J(r_1)$ at the nearest-neighbour distance $r_1=a/\sqrt2$, while its logarithmic slope $\eta=-d\ln J/d\ln r|_{r_1}$ is set to 0 (the production shape), 3 or 6 by changing the range parameter $J_3$ (\texttt{jshape.py}). $\eta$ sets how strongly the exchange responds to a change of the pair distance; it does not set how far the atoms move, which is fixed by the Morse potential and the lattice temperature (the exchange forces feed back on the motion, so the trajectories are not identical across $\eta$). The \emph{frozen} arm is the production model: every nearest-neighbour pair stays at $r_1$, so only $J(r_1)$ enters, and it is the same for the three values of $\eta$. One frozen arm is therefore the reference for all three live arms. All arms of a realization share the alloy configuration and the random seeds, so arm differences are paired.
```

```latex
\textbf{Protocol.} $T_e^0=800$, 1100, 1400, 1700, 2000~K $\times$ $d=4$, 5, 6 $\times$ 20 realizations $\times$ 4 arms = 1200 runs, judged by the production criterion at $t_\mathrm{end}=0.8d$~ps; 80 further runs at 1100~K, $d=5$, $\eta=3$ varied the bulk modulus (70, 140~GPa) and $\gamma_p$ (5, 80). Paired arms are compared with the exact McNemar test.
```

Replacement:

```latex
\textbf{System and protocol.} In the \emph{live} arms the atoms move with their real masses under a Morse pair potential fitted to $a=3.6$~\AA, a cohesive energy of 4.2~eV/atom and a bulk modulus of 100~GPa (\texttt{fit\_morse.py}), heated by $T_e(t)$ through \texttt{fix ttm}. The exchange keeps $J(r_1)$ at the nearest-neighbour distance $r_1$, with logarithmic slope $\eta=-d\ln J/d\ln r|_{r_1}=0$ (production shape), 3 or 6 (\texttt{jshape.py}); the \emph{frozen} production arm sees only $J(r_1)$ and is the paired reference (same alloy configuration and seeds). $T_e^0=800$, 1100, 1400, 1700, 2000~K $\times$ $d=4$, 5, 6 $\times$ 20 realizations $\times$ 4 arms = 1200 runs, judged at $t_\mathrm{end}$ (exact McNemar test); 80 runs varying the bulk modulus and $\gamma_p$ showed no significant dependence ($p=0.15$--0.75).
```

### Paragraph 3 of the short version

Original:

```latex
\textbf{First result and its cause.} With the production exchange cutoff of 3.4~\AA, lattice motion lowered $P$ for $\eta=0$ and 6 (pooled $\Delta P=-0.11$ and $-0.15$, $p<10^{-5}$; Table~S3) but not for $\eta=3$, a pattern that the static change of the mean exchange (0.2--0.5\%) does not explain. The cutoff lies between the first (2.55~\AA) and second (3.6~\AA) neighbour shells. In the moving lattice, thermal displacements bring second-shell pairs inside 3.4~\AA\ (time-averaged count within 3.4~\AA: 12.37 per atom, against 12 in the frozen lattice), and there $J(r)$ is not small: $J(3.4\,\text{\AA})/J(r_1)=0.78$, 0.05 and $-0.37$ for $\eta=0$, 3 and 6. The frozen lattice never sees these pairs, so the comparison mixed lattice motion with an intermittent second-neighbour coupling. The $\eta$ pattern matches: the effect is absent where $J(3.4\,\text{\AA})\approx0$. The sensitivity runs ($\eta=3$) showed no significant dependence on the bulk modulus or $\gamma_p$ ($p=0.15$--0.75).
```

```latex
\textbf{Corrected test.} We repeated all 1200 runs with the exchange cutoff at 3.0~\AA\ (time-averaged count within 3.0~\AA: 11.997), with the same seeds, extended to 20~ps as in S6 (post-hoc, like S6). For the frozen arm the two cutoffs include the same neighbours; its $t_\mathrm{end}$ outcomes agree between the two campaigns ($\Delta P=-0.04$, $p=0.18$; different machines). Judged at 20~ps, lattice motion changes $P$ by at most 0.017 for any $\eta$ and criterion, with all $p\geq0.44$ (Table~S3). The grid differs from the plan, which had $d=4$, 6 and 8; $d=4$, 5 and 6 were run, and at 20~ps 12 of the 15 cells have $P\geq0.9$ in the frozen arm, so the 20-ps comparison is only weakly sensitive. Judged at $t_\mathrm{end}$, the read-out fixed before the runs, a reduction of 0.04--0.05 remains ($p=0.04$--0.22, uncorrected for the three values of $\eta$), which suggests that a moving lattice slightly delays the recovery of $|m_z|$; whether it changes the final outcome near the 20-ps switching boundary is not resolved by this grid, which motivated the boundary test below. The live arms end at a lattice temperature of 302~K at 20~ps (363--577~K at $t_\mathrm{end}$).
```

Replacement:

```latex
\textbf{Cutoff and corrected test.} With the production exchange cutoff of 3.4~\AA, lattice motion lowered $P$ for $\eta=0$ and 6 (pooled $\Delta P=-0.11$ and $-0.15$, $p<10^{-5}$) but not for $\eta=3$ (Table~S3): thermal displacements bring second-shell pairs inside 3.4~\AA, where $J(3.4\,\text{\AA})/J(r_1)=0.78$, 0.05 and $-0.37$ for $\eta=0$, 3 and 6, mixing lattice motion with an intermittent second-neighbour coupling. All 1200 runs were repeated with the cutoff at 3.0~\AA\ and the same seeds, extended to 20~ps (post hoc, like S6). At 20~ps, lattice motion changes $P$ by at most 0.017 (all $p\geq0.44$), but weakly sensitively: the grid differs from the planned $d=4$, 6 and 8, and 12 of its 15 cells have frozen-arm $P\geq0.9$. At $t_\mathrm{end}$, the read-out fixed before the runs, a reduction of 0.04--0.05 remains ($p=0.04$--0.22, uncorrected for the three values of $\eta$), which suggests that a moving lattice slightly delays the recovery of $|m_z|$.
```

### Paragraph 4 of the short version

Original:

```latex
\textbf{Boundary cells.} To test the 20-ps outcome where it can change, we re-ran the four arms at the five cells where $P$ at 20~ps in the phase-diagram re-runs (S6) lies between 0.5 and 0.75: $T_e^0=1100$~K, $d=3$; 2000~K, $d=8$; 2300 and 2600~K, $d=7$; 2900~K, $d=8$ (cutoff 3.0~\AA, production seeds, 20 realizations, 400 runs). These cells were chosen from the $T=0$-start diagram; from the 300~K start, 1100~K, $d=3$ is saturated ($P=1.00$), so it is not a boundary cell of the main-text model. The cells, the read-out (sign criterion at 20~ps) and the decision rule were recorded before the runs (\texttt{paper/\allowbreak revision/\allowbreak longtail/\allowbreak SCANS\_PLAN\_2026-12-18.md}, git commit a62807a): ``rigid lattice adequate in this model'' only if, for every $\eta$, the pooled paired $\Delta P$ has McNemar $p>0.05$ and its 95\% interval lies within $\pm0.10$. The frozen arm gives $P=0.50$--0.85. Pooled over the five cells (100 pairs per $\eta$), $\Delta P=-0.080$ [$-0.203$, $+0.043$] ($p=0.27$), $0.000$ [$-0.121$, $+0.121$] ($p=1.0$) and $-0.040$ [$-0.164$, $+0.084$] ($p=0.64$) for $\eta=0$, 3 and 6 (Table~S3). Single cells range from $-0.30$ to $+0.30$ with no consistent sign (largest: 2600~K, $d=7$, $\eta=3$, $+0.30$, $p=0.07$). The rule is not met, because every interval extends beyond $\pm0.10$: no effect of lattice motion on the 20-ps outcome is detected, but effects of up to about 0.2 at the boundary are not excluded by 100 pairs. Judged at $t_\mathrm{end}$, the same runs show the delay again ($\eta=6$: $-0.120$ [$-0.189$, $-0.051$], $p=0.002$; $\eta=3$: $-0.070$, $p=0.14$; $\eta=0$: $-0.030$, $p=0.65$).
```

Replacement:

```latex
\textbf{Boundary cells.} The four arms were re-run (400 runs) at the five cells where $P$ at 20~ps in the $T=0$-start diagram (S6) lies between 0.5 and 0.75; from the 300~K start one of them, 1100~K, $d=3$, is saturated ($P=1.00$) and is not a boundary cell of the main-text model. The cells, the read-out (sign criterion at 20~ps) and the decision rule were recorded before the runs (\texttt{SCANS\_PLAN\_2026-12-18.md}, git commit a62807a): ``rigid lattice adequate in this model'' only if, for every $\eta$, the pooled paired $\Delta P$ has McNemar $p>0.05$ and its 95\% interval lies within $\pm0.10$. The rule is not met, because every interval extends beyond $\pm0.10$ (Table~S3, lower block): no effect of lattice motion on the 20-ps outcome is detected, but effects of up to about 0.2 at the boundary are not excluded by 100 pairs. At $t_\mathrm{end}$ the same runs show the delay again.
```

### Paragraph 5 of the short version

Original:

```latex
\textbf{Scope.} One model potential, not fitted to Fe--Gd data; three values of $\eta$ up to 6; a step-profile $T_e$; conditions near the switching boundary ($d=4$--6). The test bounds the effect of lattice motion on the switching probability of this model; it does not establish the magnetoelastic behaviour of real GdFeCo.
```

```latex
\textbf{Reproducibility.} E2: \texttt{paper/\allowbreak revision/\allowbreak e2/\allowbreak } (\texttt{e2\_gdfeco.py}, \texttt{e2\_campaign.py}, \texttt{fit\_morse.py}, \texttt{jshape.py}, analysis \texttt{e2\_analyze.py}, results in \texttt{results/\allowbreak }); corrected test: \texttt{paper/\allowbreak revision/\allowbreak longtail/\allowbreak } (campaign B of \texttt{lt\_campaign.py}, analysis \texttt{lt\_analyze.py}); boundary cells: campaign B2 of \texttt{lt\_scans.py}, analysis \texttt{scans\_analyze.py}.
```

Replacement:

```latex
\textbf{Scope.} One model potential not fitted to Fe--Gd data, three values of $\eta$ up to 6, a step-profile $T_e$: the test bounds the effect of lattice motion on $P$ in this model; it does not establish the magnetoelastic behaviour of real GdFeCo (\texttt{e2\_gdfeco.py}, \texttt{e2\_campaign.py}, \texttt{e2\_analyze.py}; campaign B of \texttt{lt\_campaign.py} and B2 of \texttt{lt\_scans.py}; \texttt{lt\_analyze.py}, \texttt{scans\_analyze.py}).
```

## S13. 20-ps re-runs of the composition, sensitivity, size and field studies ($T=0$ start)

**Summary of cuts.** Deleted: the 'Damping and the read-out time' paragraph (the withdrawal of the x0.5 alpha_t collapse and its read-out cause are stated in S2 and in the Damping outcome of this section). Dropped: seed-scheme details. Table S4 caption shortened. All rule outcomes kept.

### Paragraph 1 of the short version

Original:

```latex
\textbf{Why and how.} S6 showed that judging switching at $t_\mathrm{end}$ misses reversals that complete later. The composition, damping/anisotropy, size and field studies had been judged at $t_\mathrm{end}$, and size and field had been tested only at a saturated cell ($P=1$). We re-ran them to 20~ps (frozen lattice, cutoff 3.4~\AA, set R, step profile), with the conditions, the primary read-out (sign criterion at 20~ps, as in S6), the statistics and the rule for each conclusion recorded before the runs were submitted (\texttt{paper/\allowbreak revision/\allowbreak longtail/\allowbreak SCANS\_PLAN\_2026-12-18.md}, git commit a62807a; driver \texttt{lt\_scans.py}, analysis \texttt{scans\_analyze.py}, which writes \texttt{results/\allowbreak scans\_summary.txt} and \texttt{scans\_cells.csv}; figures \texttt{paper/\allowbreak figure/\allowbreak make\_scans\_figs.py}). Composition: 1100~K, $d=6$, $x=0.18$--0.32, original seeds. Damping/anisotropy: 1100~K, $d=6$, new seeds. Size and field: 1100~K, $d=3$, where $P=0.75$ at 20~ps in S6, so that a change in either direction is visible; size with the seed scheme of the first size scan, field with new seeds. 20 realizations per point, 760 runs.
```

Replacement:

```latex
\textbf{Why and how.} These studies, judged at $t_\mathrm{end}$ (S6) and for size and field at a saturated cell, were re-run to 20~ps (760 runs), with conditions, read-out (sign criterion at 20~ps), statistics and rules recorded before submission (\texttt{SCANS\_PLAN\_2026-12-18.md}, git commit a62807a; \texttt{lt\_scans.py}, \texttt{scans\_analyze.py}, \texttt{make\_scans\_figs.py}): composition and damping/anisotropy at 1100~K, $d=6$; size and field at 1100~K, $d=3$, where $P=0.75$ in S6, so that a change in either direction is visible.
```

### Paragraph 2 of the short version

Original:

```latex
\textbf{Outcomes against the recorded rules.} \emph{Damping:} the rule was to withdraw the reported collapse at $\times0.5\,\alpha_t$ if $P\geq0.5$ at 20~ps; $P=20/20$, so it is withdrawn (S2). \emph{Anisotropy:} ``anisotropy-independent'' was to be kept only if every point had Fisher $p>0.05$ against $\times1.0$; $p=1.0$, 0.23, 1.0, so it is kept. \emph{Composition:} the window ($P\geq0.5$ at 20~ps) is $x=0.18$--0.32, the full scanned range, against 0.18--0.28 at $t_\mathrm{end}$; it shifts by two grid steps on the Gd-rich side, so the composition statements were rewritten. The phrase ``centred on compensation'' was to be kept only if the computed compensation composition lay within $\pm0.02$ of the window centre. By that rule the phrase was allowed (compensation 0.257, centre of the scanned range 0.250); but because the window reaches both edges of the scanned range, its true centre is not known, so we do not use the phrase. This is a conservative deviation from the recorded rule. \emph{Size and field:} ``converged'' and ``field-insensitive'' were to be kept if each condition differed from the baseline with Fisher $p>0.05$; $p=0.70$, 0.70 (size) and 0.70, 0.50 (field), so they were kept. These conclusions refer to the $T=0$ start; from the 300~K start the composition window has no Gd-rich decline and the field results are superseded by the paired field study of S17.
```

Replacement:

```latex
\textbf{Outcomes against the recorded rules.} \emph{Damping:} the reported collapse at $\times0.5\,\alpha_t$ was to be withdrawn if $P\geq0.5$ at 20~ps; $P=20/20$, withdrawn (S2). \emph{Anisotropy:} ``anisotropy-independent'' required Fisher $p>0.05$ against $\times1.0$ at every point; $p=1.0$, 0.23, 1.0, kept. \emph{Composition:} the window ($P\geq0.5$ at 20~ps) is $x=0.18$--0.32, the full scanned range, against 0.18--0.28 at $t_\mathrm{end}$, so the composition statements were rewritten. The rule allowed ``centred on compensation'' (compensation 0.257, range centre 0.250), but the window reaches both edges of the scanned range, so its true centre is not known and the phrase is not used (a conservative deviation from the rule). \emph{Size and field:} ``converged'' and ``field-insensitive'' kept (Fisher $p=0.70$, 0.70 and 0.70, 0.50). These conclusions refer to the $T=0$ start; from the 300~K start the composition window has no Gd-rich decline and the field results are superseded by S17.
```

### Paragraph 3 of the short version

Original:

```latex
\textbf{Compensation composition.} In this model the two species have the same gyromagnetic ratio, so magnetization and angular-momentum compensation coincide. At $T=0$, $x_\mathrm{comp}=\mu_\mathrm{Fe}/(\mu_\mathrm{Fe}+\mu_\mathrm{Gd})=1.92/(1.92+7.63)=0.201$. At finite temperature we estimated it from the sublattice magnetizations averaged over the last 2~ps of the 20-ps composition runs, i.e.\ about 17~ps after the bath returned to 300~K: the net moment per atom, $(1-x)\mu_\mathrm{Fe}|m_{z,\mathrm{Fe}}|-x\mu_\mathrm{Gd}|m_{z,\mathrm{Gd}}|$, is $+0.084$~$\mu_B$ at $x=0.24$ and $-0.015$~$\mu_B$ at $x=0.26$, so it changes sign at $x\approx0.257$. The sublattices are not fully re-equilibrated at that time, so this is an estimate, not an equilibrium 300~K value. From the 300~K equilibrium state at the pulse start of the S14 runs the same formula gives $x=0.255$.
```

Replacement:

```latex
\textbf{Compensation composition.} With equal gyromagnetic ratios, magnetization and angular-momentum compensation coincide. At $T=0$, $x_\mathrm{comp}=\mu_\mathrm{Fe}/(\mu_\mathrm{Fe}+\mu_\mathrm{Gd})=1.92/(1.92+7.63)=0.201$. The net moment $(1-x)\mu_\mathrm{Fe}|m_{z,\mathrm{Fe}}|-x\mu_\mathrm{Gd}|m_{z,\mathrm{Gd}}|$ over the last 2~ps of the composition runs changes sign at $x\approx0.257$, an estimate, because the sublattices are not fully re-equilibrated at that time; from the 300~K pulse-start state of S14 it gives $x=0.255$.
```

### Deleted paragraph

Original:

```latex
\textbf{Damping and the read-out time.} At $\times0.5\,\alpha_t$ every run reverses by 20~ps but none by $t_\mathrm{end}=4.8$~ps. This is the same read-out effect as in S6: the reversal of the larger-moment Gd sublattice is not complete at the last step of the production run, and the production criterion (both $|m_z|>0.2$) counts these runs as not switched.
```

Replacement: deleted.
Where it lives now: deleted; the read-out cause is stated in S2 and in the Damping outcome of this section.

### Caption of Table S4

Original:

```latex
\textbf{Table S4:} Composition (1100~K, $d=6$), size and field (1100~K, $d=3$) re-runs; damping/anisotropy in S2. ``First scan'': the original composition scan, judged at $t_\mathrm{end}$ (same seeds, different machine and build; within 2/20 of the $t_\mathrm{end}$ column at every $x$). The field values in this table are LAMMPS input values, which act with twice the stated strength (S17). The first size and field tests were at $d=6$ and gave $P=1.00$ (size, all three $N$), 9/10 (0.5~T) and 10/10 (10~T).
```

Replacement:

```latex
\textbf{Table S4:} Composition (1100~K, $d=6$), size and field (1100~K, $d=3$) re-runs; damping/anisotropy in S2. ``First scan'': the original composition scan at $t_\mathrm{end}$ (same seeds, different machine and build). Field values are LAMMPS input values, which act with twice the stated strength (S17). The first size and field tests were at $d=6$ and gave $P=1.00$ (size), 9/10 (0.5~T) and 10/10 (10~T).
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

## S14. Main GdFeCo studies from a 300~K equilibrium state, compared with the $T=0$ start

**Summary of cuts.** Condensed from eight paragraphs to four. Dropped: the note that the R8 runs are identical to the corresponding phase-diagram runs, 'iREMB, about 2 h per run', the bootstrap intervals in prose (they are in Table S5), the ovito explanation (only the script name lt_r8_ovito.py is kept). Kept: every rule (0)-(7) outcome, the R8 result with its interval and p, the commit hashes, the statement that S12 was not repeated. Captions of Table S6, Fig. S11, Fig. S12, Table S7 and Table S8 shortened; Table S5 caption unchanged.

### Paragraph 1 of the short version

Original:

```latex
\textbf{Why.} In the submitted version every GdFeCo run started the pulse from the perfectly ordered $T=0$ state. An independent review of the revision pointed out that experiments, and most published ASD and SLD laser simulations that state their initial state, start at room temperature. A first paired test at five cells (100 runs per arm, R8) changed $P$ beyond its interval (pooled $\Delta P=+0.14$ [$+0.03$, $+0.25$] at 20~ps, McNemar $p=0.029$), so all main studies were repeated from a 300~K equilibrium state, with the same seeds as their $T=0$ counterparts. The conditions, read-outs and the rules for what the text states afterwards were committed before the runs were submitted (\texttt{paper/\allowbreak revision/\allowbreak longtail/\allowbreak EQ\_PLAN\_2026-12-19.md}, git commit 9e58cd4; results commit 2bf6eb0).
```

Replacement:

```latex
\textbf{Why.} The submitted version started every pulse from $T=0$, whereas experiments and most published ASD and SLD laser simulations that state their initial state start at room temperature (independent review). A first paired test at five cells (R8, 100 runs per arm) changed $P$ beyond its interval (pooled $\Delta P=+0.14$ [$+0.03$, $+0.25$] at 20~ps, McNemar $p=0.029$), so all main studies were repeated from a 300~K equilibrium state with the same seeds as their $T=0$ counterparts. Conditions, read-outs and rules for the text were committed before the runs were submitted (\texttt{EQ\_PLAN\_2026-12-19.md}, git commit 9e58cd4; results commit 2bf6eb0).
```

### Paragraph 2 of the short version

Original:

```latex
\textbf{Protocol.} Each run is the corresponding $T=0$-start run (frozen lattice, set R, exchange cutoff 3.4~\AA, step profile, 20~ps after the pulse start) with an equilibration in front of the pulse: 5~ps at 300~K with $\alpha=0.1$, then 2~ps at 300~K with the production $\alpha_t$ and new noise seeds. All read-outs are measured from the pulse start. At the pulse start, $m_{z,\mathrm{Fe}}=+0.664$ and $m_{z,\mathrm{Gd}}=-0.490$ on average (1280 phase-diagram runs). Studies: the phase diagram ($8\times8$ cells, $n=20$, 1280 runs, of which the 100 R8 runs are the identical runs of their cells); damping and anisotropy at 1100~K, $d=6$ (120 runs); composition at 1100~K, $d=6$ (160 runs); size and field at 800~K, $d=5$ (80 runs). Size and field moved from 1100~K, $d=3$ (the $T=0$-start condition), because that cell is saturated from the 300~K start ($P=1.00$), whereas $P=0.55$ at 800~K, $d=5$. 1640 runs, none failed (iREMB, about 2~h per run).
```

Replacement:

```latex
\textbf{Protocol.} Each $T=0$-start run is preceded by 5~ps at 300~K with $\alpha=0.1$ and 2~ps with $\alpha_t$ (new noise seeds); read-outs are timed from the pulse start, where on average $m_{z,\mathrm{Fe}}=+0.664$ and $m_{z,\mathrm{Gd}}=-0.490$ (S16). Studies: the phase diagram ($8\times8$ cells, 1280 runs, including the R8 runs); damping and anisotropy (120 runs) and composition (160 runs) at 1100~K, $d=6$; size and field at 800~K, $d=5$ (80 runs), where $P=0.55$, because 1100~K, $d=3$ is saturated from the 300~K start ($P=1.00$). 1640 runs, none failed.
```

### Paragraph 3 of the short version

Original:

```latex
\textbf{Phase diagram.} Table~S5 compares the two starts row by row (same seeds, $d=2$--8, sign criterion at 20~ps and production criterion at $t_\mathrm{end}$). Pooled over all rows, the 300~K start lowers $P$ by 0.054 [0.029, 0.081] at 20~ps ($p=10^{-4}$) and by 0.095 [0.071, 0.119] at $t_\mathrm{end}$ ($p<10^{-4}$); at 800~K it raises $P$ at 20~ps. Table~S6 and Fig.~S11 give $d_c$; Fig.~S12 shows the $T=0$-start phase diagrams of S6.
```

```latex
\textbf{Headline condition and the same-sign interval.} At 1100~K, $d=6$, 17/20 runs switch by the sign criterion from the 300~K start (20/20 from $T=0$) and 11/20 by the production criterion at $t_\mathrm{end}$ (20/20). Single-exponential fits to $|m_z|$ over 0--0.5~ps give $\tau_\mathrm{Fe}=0.508\pm0.049$~ps and $\tau_\mathrm{Gd}=1.151\pm0.324$~ps (20 runs; ratio 2.26). In the 17 switching runs $m_{z,\mathrm{Fe}}$ first falls below $-0.02$ at a median 1.33~ps and $m_{z,\mathrm{Gd}}$ first exceeds $+0.02$ at a median 3.10~ps after the pulse start (Gd later in 17/17). The two definitions of a same-sign interval used in this work give different answers from the two starts (Table~S7). The difference is in the depth of the interval, not in the order of the reversals.
```

Replacement:

```latex
\textbf{Results.} Pooled over the phase diagram, the 300~K start lowers $P$ at both read-outs, but raises it at 800~K at 20~ps (Table~S5); $d_c$: Table~S6, Fig.~S11; $T=0$-start diagrams: Fig.~S12. At the headline condition, 17/20 runs switch by the sign criterion and 11/20 at $t_\mathrm{end}$ (20/20 and 20/20 from $T=0$); fits to $|m_z|$ over 0--0.5~ps give $\tau_\mathrm{Fe}=0.508\pm0.049$~ps and $\tau_\mathrm{Gd}=1.151\pm0.324$~ps (ratio 2.26), and in the 17 switching runs $m_{z,\mathrm{Fe}}$ first falls below $-0.02$ at a median 1.33~ps and $m_{z,\mathrm{Gd}}$ first exceeds $+0.02$ at a median 3.10~ps (Gd later in 17/17). The two same-sign definitions of this work give different answers from the two starts, through the depth of the interval, not the order of the reversals (Table~S7). Damping, anisotropy, composition and size: Table~S8.
```

### Paragraph 4 of the short version

Original:

```latex
\textbf{Damping, anisotropy, composition and size.} Table~S8; the field study is in S17.
```

```latex
\textbf{Outcomes against the pre-stated rules.} (0) The main-text numbers and figures for the phase diagram, $d_c$, headline, damping/anisotropy, composition and size are the 300~K-start values; the field results are those of S17. (1) ``$d_c$ decreases monotonically with $T_e^0$'' was to be stated only if at least 95\% of bootstrap resamples were non-increasing: 99.3\%, stated. (2) ``Switching is reduced at high $T_e^0$ for the longest dwell'' was to be kept only if at least 5 of the 8 cells with $T_e^0\geq2000$~K, $d=7$--8 had $P\leq0.80$: 8/8 (0.40--0.70), kept. (3) ``The non-monotonic $t_\mathrm{end}$ boundary is a property of the read-out time'' was to be kept only if the $t_\mathrm{end}$ boundary were again non-monotonic: it rises with $T_e^0$ instead, so it is restated as found. (4) The headline sentence states 17/20 (sign) and 11/20 ($t_\mathrm{end}$); the representative condition is kept, because $P\geq0.5$. (5) No damping or anisotropy point differs from $\times1.0$ at Fisher $p\leq0.05$ (smallest $p=0.23$): ``no resolved dependence''. (6) The composition window, 0.18--0.32, is the same as from the $T=0$ start, so the window statement stands; the Gd-rich decline at $x=0.32$ seen from $T=0$ (10/20) is absent (17/20) and is no longer stated. (7) Size: Fisher $p=0.51$ and 0.53, ``no size dependence resolved'' kept. The field runs of this study (field also on during the preparation) are superseded by S17 and not used.
```

```latex
\textbf{Not repeated.} The moving-lattice comparisons (S12, E2 and B2) start from $T=0$ in both arms; they compare two lattice treatments from the same initial state and were not repeated. Their boundary cells were chosen from the $T=0$-start diagram (S12). The self-consistent-pulse runs (S11) already start from a 300~K equilibrium state.
```

```latex
\textbf{Reproducibility.} Drivers \texttt{paper/\allowbreak revision/\allowbreak longtail/\allowbreak lt\_r8.py} and \texttt{lt\_eq.py} (with \texttt{lt\_eq.pbs}, \texttt{submit\_eq.sh}); analysis \texttt{eq\_analyze.py} (writes \texttt{results/\allowbreak eq\_summary.txt}, \texttt{eq\_cells.csv}, \texttt{eq\_dc.csv}) and \texttt{eq\_fm\_compare.py} (\texttt{results/\allowbreak eq\_fm\_compare.txt}); figures \texttt{paper/\allowbreak figure/\allowbreak make\_eq\_figs.py} (also writes \texttt{eq\_headline\_stats.txt}); the per-atom rendering re-runs one headline run with a dump (\texttt{lt\_r8\_ovito.py}) and checks that its $m_z(t)$ reproduces the ledger run.
```

Replacement:

```latex
\textbf{Outcomes against the pre-stated rules.} (0) Main-text values for the phase diagram, $d_c$, headline, damping/anisotropy, composition and size are 300~K-start values; field results are from S17. (1) Monotonic decrease of $d_c$ (required: at least 95\% non-increasing resamples): 99.3\%, stated. (2) Reduced switching at high $T_e^0$ for the longest dwell (required: $P\leq0.80$ in at least 5 of the 8 cells with $T_e^0\geq2000$~K, $d=7$--8): 8/8 (0.40--0.70), kept. (3) ``The non-monotonic $t_\mathrm{end}$ boundary is a property of the read-out time'' (required: non-monotonic again): it rises with $T_e^0$ instead and is restated as found. (4) Headline: 17/20 (sign) and 11/20 ($t_\mathrm{end}$), kept as representative ($P\geq0.5$). (5) No damping or anisotropy point differs from $\times1.0$ at Fisher $p\leq0.05$ (smallest $p=0.23$): ``no resolved dependence''. (6) The composition window, 0.18--0.32, is unchanged; the Gd-rich decline at $x=0.32$ seen from $T=0$ (10/20) is absent (17/20) and no longer stated. (7) Size: Fisher $p=0.51$ and 0.53, ``no size dependence resolved''. The field runs of this study (field also on during the preparation) are superseded by S17. S12 (two lattice treatments from the same $T=0$ state) was not repeated; S11 already starts from 300~K (\texttt{lt\_r8.py}, \texttt{lt\_eq.py}, \texttt{eq\_analyze.py}, \texttt{eq\_fm\_compare.py}, \texttt{make\_eq\_figs.py}, \texttt{lt\_r8\_ovito.py}).
```

### Caption of Table S6

Original:

```latex
\textbf{Table S6:} Critical multiplier $d_c$ (linear interpolation of the first crossing of $P=0.5$; 2000 bootstrap resamples). $\leq1$ and $\leq2$: $P\geq0.5$ already at the smallest $d$ run ($d=1$ from the 300~K start; $d=2$ in the $T=0$-start re-runs). Non-increasing $d_c(T_e^0)$ at 20~ps: 99.3\% of resamples (300~K start), 100\% ($T=0$ start). The $T=0$ values are from the 20-ps re-runs of S6 ($d=2$--8); the main text also quotes grid values of the submitted production runs judged at $t_\mathrm{end}$ (S6, Motivation), which differ (e.g.\ none within $d\leq8$ at 2000~K against 7.00 here).
```

Replacement:

```latex
\textbf{Table S6:} Critical multiplier $d_c$ (first crossing of $P=0.5$; 2000 bootstrap resamples). $\leq1$, $\leq2$: $P\geq0.5$ already at the smallest $d$ run. Non-increasing $d_c(T_e^0)$ at 20~ps: 99.3\% of resamples (300~K start), 100\% ($T=0$ start). $T=0$ values: 20-ps re-runs of S6; the grid values of the submitted production runs quoted in the main text differ (e.g.\ none within $d\leq8$ at 2000~K against 7.00 here).
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

### Caption of Fig. S11

Original:

```latex
\textbf{Fig. S11:} $d_c(T_e^0)$ from the 300~K start, judged at 20~ps by the sign criterion (filled squares) and at $t_\mathrm{end}$ (circles), and from the $T=0$ start at 20~ps (open squares, S6). Error bars: 95\% bootstrap intervals. Upward triangles: $P<0.5$ for all $d\leq8$; downward triangles: $d_c$ at or below the smallest $d$ run.
```

Replacement:

```latex
\textbf{Fig. S11:} $d_c(T_e^0)$ from the 300~K start at 20~ps by the sign criterion (filled squares) and at $t_\mathrm{end}$ (circles), and from the $T=0$ start at 20~ps (open squares, S6); 95\% bootstrap intervals. Upward triangles: $P<0.5$ for all $d\leq8$; downward triangles: $d_c$ at or below the smallest $d$ run.
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

### Caption of Fig. S12

Original:

```latex
\textbf{Fig. S12:} Phase diagram from the $T=0$ start (the main-text phase diagram of the submitted version). (a) Production runs ($d=1$--8, 1280 runs), judged at $t_\mathrm{end}=0.8d$~ps by both sublattice $m_z$ reversed with $|m_z|>0.2$. (b) The same cells re-run with the same seeds to 20~ps ($d=2$--8, 1120 runs), judged by the sign criterion (S6).
```

Replacement:

```latex
\textbf{Fig. S12:} Phase diagram from the $T=0$ start (the main-text phase diagram of the submitted version). (a) Production runs ($d=1$--8, 1280 runs) judged at $t_\mathrm{end}=0.8d$~ps with $|m_z|>0.2$. (b) The same cells re-run with the same seeds to 20~ps ($d=2$--8, 1120 runs), sign criterion (S6).
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

### Caption of Table S7

Original:

```latex
\textbf{Table S7:} Same-sign interval in the switching runs (sign criterion; denominators are switching runs, whereas the last column of Table S2 counts all runs of a cell) at the five R8 cells, same seeds from both starts. ``0.05, longest run'': longest contiguous interval in which $m_{z,\mathrm{Fe}}$ and $m_{z,\mathrm{Gd}}$ share a sign with both $|m_z|>0.05$, counted if longer than one sample (the headline statistic of the submitted version). ``0.02, total'': total time with a shared sign and both $|m_z|>0.02$ (the definition used for the self-consistent pulse, S11). Medians in parentheses. Depth: median over runs of the largest value, during shared-sign samples, of the smaller of the two $|m_z|$. This comparison was made after the EQ results and was not part of the pre-stated plan (\texttt{eq\_fm\_compare.py}).
```

Replacement:

```latex
\textbf{Table S7:} Same-sign interval in the switching runs (sign criterion) at the five R8 cells, same seeds from both starts. ``0.05, longest run'': longest contiguous shared-sign interval with both $|m_z|>0.05$, counted if longer than one sample (the headline statistic of the submitted version). ``0.02, total'': total shared-sign time with both $|m_z|>0.02$ (as in S11). Medians in parentheses. Depth: median over runs of the largest smaller-of-the-two $|m_z|$ while signs are shared. Post hoc, not part of the pre-stated plan (\texttt{eq\_fm\_compare.py}).
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

### Caption of Table S8

Original:

```latex
\textbf{Table S8:} Switched runs out of 20. ``(4/20)'': campaign A of the 20-ps re-runs (S6), $T=0$ start, same seeds. The $T=0$-start size tests were at 1100~K, $d=3$ (S3, S13: 15, 17, 17 /20 for $N_\mathrm{side}=13$, 16, 18). The field study is in S17. Composition windows ($P\geq0.5$ at 20~ps): 0.18--0.32 from both starts. Compensation composition from the pulse-start sublattice magnetizations: $x=0.255$ (300~K); $\mu_\mathrm{Fe}/(\mu_\mathrm{Fe}+\mu_\mathrm{Gd})=0.201$ ($T=0$).
```

Replacement:

```latex
\textbf{Table S8:} Switched runs out of 20. ``(4/20)'': campaign A of S6, $T=0$ start, same seeds. The $T=0$-start size tests were at 1100~K, $d=3$ (S3). Composition windows ($P\geq0.5$ at 20~ps): 0.18--0.32 from both starts.
```

Where it lives now: the removed caption text was descriptive; numbers it carried are in the figure/table itself or in the section text.

## S15. Equilibrium test of the moment-dependent thermostat

**Summary of cuts.** Dropped: the 'failing B2 would mean ...' sentence, estimator details (the 2K anisotropy note), the PROD Gd 300.0+-4.5 example and the separate Reproducibility paragraph (fdt_test.py kept in the text; result/ledger paths dropped). Test outcomes kept. Table S9 caption unchanged.

### Paragraph 1 of the short version

Original:

```latex
\textbf{Question.} Main text, Sec.~2.3: with \texttt{fix moment/scale/spin} scaling the torque by $\mu_\mathrm{ref}/\mu_i$, the stochastic field must carry $\sqrt{\mu_i/\mu_\mathrm{ref}}$ (\texttt{mu\_fdt}) for each sublattice to sample the bath temperature. This section tests that claim at equilibrium. The arms, read-outs and decision rules were recorded before the runs (\texttt{paper/\allowbreak revision/\allowbreak longtail/\allowbreak CTRL\_PLAN\_2026-12-21.md}, part b, git commit 584ee3d).
```

Replacement:

```latex
\textbf{Question.} With \texttt{fix moment/scale/spin} scaling the torque by $\mu_\mathrm{ref}/\mu_i$, the stochastic field must carry $\sqrt{\mu_i/\mu_\mathrm{ref}}$ (\texttt{mu\_fdt}) for each sublattice to sample the bath temperature (main text, Sec.~2.3). Arms, read-outs and rules were recorded before the runs (\texttt{CTRL\_PLAN\_2026-12-21.md}, part b, git commit 584ee3d).
```

### Paragraph 2 of the short version

Original:

```latex
\textbf{System.} Production GdFeCo model (set R, $N_\mathrm{side}=13$, $x=0.25$, frozen lattice, no field), electron temperature held at $T_\mathrm{bath}=150$, 300 or 450~K for 20~ps, $\alpha=0.1$ for both species, starting from the ordered state. Three arms: \emph{REF}, the stock thermostat with no moment correction (no \texttt{fix moment/scale/spin}, no \texttt{mu\_fdt}); the deterministic and stochastic torques then carry the same scale for both species, so REF samples the canonical ensemble of the spin Hamiltonian, with wrong time scales only; \emph{PROD}, the production setting (\texttt{fix moment/scale/spin} and \texttt{mu\_fdt}, $\mu_\mathrm{ref}=1.92\,\mu_B$); \emph{NOFDT}, \texttt{fix moment/scale/spin} without \texttt{mu\_fdt}. Four seeds per arm and temperature (36 runs). Read-outs over the last 10~ps: the sublattice $\langle|\mathbf m|\rangle$ from \texttt{compute spin} (every 40 steps), and the sublattice spin temperature from 11 spin snapshots (one per ps, 10--20~ps inclusive; the plan specified 10) with the estimator $T=\hbar\sum_i|\mathbf s_i\times\boldsymbol\omega_i|^2/(2k_B\sum_i\mathbf s_i\cdot\boldsymbol\omega_i)$, where $\hbar\boldsymbol\omega_i=\sum_jJ(r_{ij})\mathbf s_j+K(\mathbf s_i\cdot\hat z)\hat z$ is the unscaled exchange precession vector of \texttt{pair\_style spin/exchange} plus an anisotropy term, evaluated in Python from the snapshots (\texttt{fix precession/spin} uses $2K$ in the anisotropy term; with $K=5\times10^{-5}$~eV against exchange sums of order 0.1~eV per atom the difference is negligible).
```

Replacement:

```latex
\textbf{System.} Production model ($N_\mathrm{side}=13$, no field) held at $T_\mathrm{bath}=150$, 300 or 450~K for 20~ps with $\alpha=0.1$, from the ordered state; four seeds per arm and temperature (36 runs). \emph{REF}: stock thermostat without moment correction (canonical ensemble, wrong time scales only); \emph{PROD}: \texttt{fix moment/scale/spin} and \texttt{mu\_fdt} ($\mu_\mathrm{ref}=1.92\,\mu_B$); \emph{NOFDT}: without \texttt{mu\_fdt}. Read-outs over the last 10~ps: sublattice $\langle|\mathbf m|\rangle$ and spin temperature $T=\hbar\sum_i|\mathbf s_i\times\boldsymbol\omega_i|^2/(2k_B\sum_i\mathbf s_i\cdot\boldsymbol\omega_i)$ (unscaled precession vector $\boldsymbol\omega_i$) from 11 snapshots (the plan specified 10).
```

### Paragraph 3 of the short version

Original:

```latex
\textbf{Rules.} B1 (calibration): REF temperatures within $\pm5\%$ of $T_\mathrm{bath}$ for both sublattices. B2 (claim): PROD $\langle|\mathbf m_\mathrm{Fe}|\rangle$ and $\langle|\mathbf m_\mathrm{Gd}|\rangle$ equal REF within their combined seed-to-seed 95\% intervals, and PROD temperatures within $\pm5\%$ of $T_\mathrm{bath}$. If PROD failed B2, the production thermostat would not sample the canonical ensemble. Prediction for NOFDT: $T_\mathrm{Gd}\approx(\mu_\mathrm{ref}/\mu_\mathrm{Gd})T_\mathrm{bath}=0.25\,T_\mathrm{bath}$, $T_\mathrm{Fe}\approx T_\mathrm{bath}$, and $\langle|\mathbf m_\mathrm{Gd}|\rangle$ above REF.
```

Replacement:

```latex
\textbf{Rules.} B1 (calibration): REF temperatures within $\pm5\%$ of $T_\mathrm{bath}$. B2 (claim): PROD $\langle|\mathbf m|\rangle$ equal to REF within the combined seed-to-seed 95\% intervals for both sublattices, and PROD temperatures within $\pm5\%$. Prediction for NOFDT: $T_\mathrm{Gd}\approx(\mu_\mathrm{ref}/\mu_\mathrm{Gd})T_\mathrm{bath}=0.25\,T_\mathrm{bath}$, $T_\mathrm{Fe}\approx T_\mathrm{bath}$, and $\langle|\mathbf m_\mathrm{Gd}|\rangle$ above REF.
```

### Paragraph 4 of the short version

Original:

```latex
\textbf{Result.} B1 passes at all three temperatures (REF within 0.4\%). B2 passes: PROD agrees with REF in $\langle|\mathbf m|\rangle$ of both sublattices within the intervals and its temperatures are within 0.7\% of the bath. NOFDT differs from REF as predicted in direction: Fe is at the bath temperature, while Gd equilibrates at 0.29--0.30 of it, somewhat above the predicted 0.25, which holds for an isolated Gd sublattice (exchange with the Fe sublattice, which is at the bath temperature, carries heat into Gd, so the two are in a non-equilibrium steady state), and is much more strongly ordered (0.88 instead of 0.55 at 300~K). The spin temperature of LAMMPS's own \texttt{compute spin} agrees with the Python estimator in every arm (within 2~K); this checks the implementation rather than giving an independent measurement, because \texttt{compute spin} reads the torque after the pair style has rewritten it unscaled, i.e.\ the same quantity. Equivalence in B2 is judged by the overlap of 4-seed intervals, so deviations of 1--2\% would not be resolved (PROD Gd at 300~K: $300.0\pm4.5$~K). The noise rescaling of \texttt{mu\_fdt} is therefore required, and with it the production thermostat gives the same equilibrium as the canonical reference.
```

Replacement:

```latex
\textbf{Result.} B1 passes (REF within 0.4\%) and B2 passes (PROD within the intervals, temperatures within 0.7\% of the bath). NOFDT deviates as predicted in direction: Gd equilibrates at 0.29--0.30 of the bath temperature, above the 0.25 that holds for an isolated Gd sublattice (exchange with Fe carries heat into Gd), and is much more strongly ordered (0.88 instead of 0.55 at 300~K). \texttt{compute spin} agrees with the estimator within 2~K (an implementation check, not an independent measurement). With 4-seed intervals, deviations of 1--2\% would not be resolved. The noise rescaling of \texttt{mu\_fdt} is therefore required, and with it the production thermostat gives the same equilibrium as the canonical reference (\texttt{fdt\_test.py}).
```

### Deleted paragraph

Original:

```latex
\textbf{Reproducibility.} \texttt{paper/\allowbreak revision/\allowbreak longtail/\allowbreak fdt\_test.py} (\texttt{run}, \texttt{analyze}); results \texttt{results/\allowbreak fdt\_summary.txt}, \texttt{fdt\_runs.csv}, ledgers \texttt{fdt\_ledger\_w*.csv}.
```

Replacement: deleted.
Where it lives now: script names gathered into the closing parenthesis of the section; paths and result/ledger file names dropped.

## S16. Pulse-free controls for the 300~K start

**Summary of cuts.** Condensed from seven paragraphs to three. Dropped: the 'three-run cells no longer distinguished / four-run cell still is' sentence (the Holm sentence, which carries the same conclusion, is kept), the A5 largest-change examples, and the separate Reproducibility paragraph (script names in the last parenthesis; result/ledger paths dropped). Kept: rule A1 outcome, the record that an earlier draft misapplied rule A1, all p values against 0/40 and 2/60, Holm-adjusted values, the 'could hardly have failed' caveat, the post-hoc tilt check. Table S10 caption unchanged.

### Paragraph 1 of the short version

Original:

```latex
\textbf{Question.} From a 300~K equilibrium state, a small cell can reverse thermally without any pulse. This section measures the pulse-free background of both read-outs and its size dependence. The runs, read-outs and rules were recorded before the runs (\texttt{CTRL\_PLAN\_2026-12-21.md}, parts a and c, git commit 584ee3d).
```

```latex
\textbf{Protocol.} Pulse-free runs: the input of the 300~K-start studies (5~ps at $\alpha=0.1$, 2~ps at $\alpha_t$, then 20~ps), with the electron temperature held at 300~K throughout (the $T_e^0$ and $T_e^0/2$ stages replaced by 300~K; stage lengths as for $d=5$); read-outs from the nominal pulse start exactly as in the main text. New seeds throughout; 80 zero-field runs, none failed. The field runs of the same campaign (pulse-free at $\pm0.5$ and $\pm10$~T, and the 800~K, $d=5$ pulse with the field along $-z$; 120 runs) belong to the superseded field study and are not used (S17).
```

Replacement:

```latex
\textbf{Protocol.} A small cell can reverse thermally from 300~K without a pulse. Pulse-free runs use the 300~K-start input with $T_e$ held at 300~K throughout (stage lengths as for $d=5$), read out from the nominal pulse start; new seeds, 80 zero-field runs. Runs, read-outs and rules were recorded beforehand (\texttt{CTRL\_PLAN\_2026-12-21.md}, parts a and c, git commit 584ee3d); the field runs of this campaign belong to the superseded field study (S17).
```

### Paragraph 2 of the short version

Original:

```latex
\textbf{Background (rules A1, A2).} No pulse-free run at zero field meets the sign criterion (0/40, upper bound 0.09), so the rule that would have withdrawn the interpretation of $P<0.5$ cells as pulse-induced (lower bound $\geq0.10$) is not triggered. Rule A1 then requires only the statement that the background is below 0.09. The seven weakest phase-diagram cells, 800~K, $d=1$--4 (2, 1, 3, 3 /20), 1100~K, $d=1$--2 (1, 4 /20) and 1400~K, $d=1$ (2/20), give Fisher $p=0.33$ (1/20), 0.11 (2/20), 0.033 (3/20) and 0.010 (4/20) against 0/40. (An earlier draft of this revision described all seven as not distinguishable from the background because their Wilson intervals overlap; that misapplied rule A1, which uses the overlap only if the background is nonzero, and overlap of intervals is not a test.) The $t_\mathrm{end}$ criterion applied at $0.8d$~ps, $d=1$--8, to the same 40 pulse-free trajectories gives 0/40 for every $d$. The zero-field pulse-free arm of the field study (S17), run later with other seeds, has 2/20 meeting the sign criterion (Fisher $p=0.11$ against 0/40). As a sensitivity check beyond rule A1, the pooled zero-field background is 2/60 = 0.03 [0.01, 0.11], whose lower bound is still below 0.10; against it the same cells give $p=1.0$ (1/20), 0.26 (2/20), 0.097 (3/20) and 0.032 (4/20). The three-run cells (800~K, $d=3$ and 4) are then no longer distinguished from the background; the four-run cell (1100~K, $d=2$) still is. None of these $p$ values is corrected for testing seven cells; with a Holm correction over the seven, the smallest adjusted $p$ is 0.07 against 0/40 and 0.22 against 2/60 (\texttt{field2\_summary.txt}), so no weak cell is then distinguished from the background.
```

Replacement:

```latex
\textbf{Background (rules A1, A2).} No pulse-free run at zero field meets the sign criterion (0/40, upper bound 0.09; 0/40 also at $t_\mathrm{end}$ for every $d$), so the withdrawal rule for interpreting $P<0.5$ cells as pulse-induced (lower bound $\geq0.10$) is not triggered, and rule A1 requires only the statement that the background is below 0.09. Against 0/40, the seven weakest phase-diagram cells, 800~K, $d=1$--4 (2, 1, 3, 3 /20), 1100~K, $d=1$--2 (1, 4 /20) and 1400~K, $d=1$ (2/20), give Fisher $p=0.33$ (1/20), 0.11 (2/20), 0.033 (3/20) and 0.010 (4/20); an earlier draft called all seven indistinguishable from the background because their Wilson intervals overlap, which misapplied rule A1. Against the pooled zero-field background of 2/60 = 0.03 [0.01, 0.11] (including the 2/20 of S17; Fisher $p=0.11$ against 0/40), a sensitivity check beyond rule A1, they give $p=1.0$, 0.26, 0.097 and 0.032. These $p$ values are uncorrected for seven cells; with a Holm correction over the seven, the smallest adjusted $p$ is 0.07 against 0/40 and 0.22 against 2/60 (\texttt{field2\_summary.txt}), so no weak cell is then distinguished from the background.
```

### Paragraph 3 of the short version

Original:

```latex
\textbf{Size (A3).} The background is 0 at all three sizes (Fisher $p=1.00$, $N_\mathrm{side}=13$ vs 18), so it does not confound the size test. The pulse-start spread narrows with size: $m_{z,\mathrm{Fe}}$ at the pulse start has mean $+0.677$, $+0.688$, $+0.717$ and standard deviation 0.067, 0.043, 0.020 for $N_\mathrm{side}=13$, 16, 18, with no run below 0.3.
```

```latex
\textbf{Initial-state sensitivity (A5).} Excluding the 12 of 1600 zero-field 300~K-start runs with $|m_{z,\mathrm{Fe}}|<0.3$ at the pulse start (8 of them with $m_{z,\mathrm{Fe}}<0$) changes no cell's $P$, by either criterion, by more than 0.05 (largest: 800~K, $d=1$, sign, 0.100 to 0.053; 1100~K, $d=6$, and $\alpha_t\times1.5$, 0.850 to 0.895 and 0.900 to 0.947), so no cell is flagged. Removing one run from a cell of 20 changes $P$ by at most $\max(P,1-P)/19\leq0.053$, and only one cell (2000~K, $d=2$) contains two such runs, so this check could hardly have failed: it shows that such runs are rare, not that the results are robust to them. The 80 zero-field pulse-free runs have no such start.
```

```latex
\textbf{Common tilt of the start state (post hoc).} Over the 1280 phase-diagram runs the pulse-start $m_{z,\mathrm{Fe}}$ and $m_{z,\mathrm{Gd}}$ average 0.664 and $-0.490$, both 0.89 of the equilibrium $|\mathbf m|$ of S15 (0.745 and 0.549 at 300~K): the order parameter of the finite system is tilted by a common angle of about $27^\circ$, which is not incomplete equilibration, and the tilt shrinks with size (pulse-free mean $m_{z,\mathrm{Fe}}$ 0.677, 0.688 and 0.717 for $N_\mathrm{side}=13$, 16 and 18). Within the 48 phase-diagram cells that are not saturated, the start $m_{z,\mathrm{Fe}}$ does not predict switching: switched minus unswitched runs, cell means removed, $-0.001$; stratified permutation $p=0.90$ (\texttt{eq\_tilt\_check.py}, \texttt{results/\allowbreak eq\_tilt\_check.txt}).
```

Replacement:

```latex
\textbf{Size and start state (A3, A5, post hoc).} The background is 0 at all three sizes, so it does not confound the size test. Excluding the 12 of 1600 zero-field 300~K-start runs with $|m_{z,\mathrm{Fe}}|<0.3$ at the pulse start changes no cell's $P$ by more than 0.05, but because removing one run from a cell of 20 changes $P$ by at most 0.053, this check could hardly have failed: it shows that such runs are rare, not that the results are robust to them. Post hoc, the mean pulse-start $m_{z,\mathrm{Fe}}$ and $m_{z,\mathrm{Gd}}$ are both 0.89 of the equilibrium $|\mathbf m|$ of S15: the finite-system order parameter is tilted by a common angle of about $27^\circ$ (not incomplete equilibration), shrinking with size (mean $m_{z,\mathrm{Fe}}$ 0.677, 0.688 and 0.717 for $N_\mathrm{side}=13$, 16 and 18). In the 48 unsaturated phase-diagram cells the start $m_{z,\mathrm{Fe}}$ does not predict switching (stratified permutation $p=0.90$) (\texttt{eq\_tilt\_check.py}, \texttt{lt\_ctrl.py}, \texttt{ctrl\_analyze.py}).
```

### Deleted paragraph

Original:

```latex
\textbf{Reproducibility.} Driver \texttt{paper/\allowbreak revision/\allowbreak longtail/\allowbreak lt\_ctrl.py} (campaign N; campaign Fm and the field rows of N belong to the superseded field study; wrapping \texttt{lt\_eq.py}); analysis \texttt{ctrl\_analyze.py} (\texttt{results/\allowbreak ctrl\_summary.txt}, \texttt{ctrl\_cells.csv}); ledgers \texttt{results/\allowbreak ctrl\_ledger\_w*.csv}; $m_z(t)$ of every run in \texttt{runs\_ctrl/\allowbreak }.
```

Replacement: deleted.
Where it lives now: script names gathered into the closing parenthesis of the section; paths and result/ledger file names dropped.

## S17. Applied field switched on at the pulse start (paired design)

**Summary of cuts.** Condensed from ten paragraphs to four. Dropped: the 'not a machine or seed effect' conclusion sentence, the Larmor-test set-up details (30 deg tilt, N_side=8, T=0), the 2/20 vs 0/40 Fisher comparison in this section (it appears in S16), and the separate Reproducibility paragraph (script names in the F5 parenthesis; result/ledger paths dropped). Kept: the four problems of the first study, its supersession, the pre-recorded plan and commit, rules F0-F5 outcomes, the Holm result, the power caveat, the full F5 correction record. Table S11 and Table S12 captions unchanged.

### Paragraph 1 of the short version

Original:

```latex
\textbf{Why.} An independent review of this revision found four problems in the first field study (the $+z$ runs of S14 and the $-z$ and pulse-free field runs of the CTRL campaign): (1) \texttt{fix precession/spin} applies the Zeeman torque with \texttt{gyro}$\,=2\mu_B/\hbar$, as if from an energy $2\mu_B\mu_i\mathbf B\cdot\mathbf s_i$ with $\mu_i$ in $\mu_B$ (stock LAMMPS \texttt{src/SPIN/fix\_precession\_spin.cpp}, not modified by us; the Larmor test below measures the torque), so the nominal 0.5 and 10~T acted as about 1 and 20~T; (2) the field was on during the 7-ps preparation, and along $-z$ at nominal 10~T it reversed or disordered the start state ($m_{z,\mathrm{Fe}}<0$ at the pulse start in 12 of 20 pulse runs); (3) the ``opposing/assisting'' label rested on the net moment, which is close to compensation at the start; (4) the $+z$ runs were run on one machine and the $-z$ runs on another. That study is superseded by the runs below, and its numbers are not used for any statement. The design, tests and manuscript rules of this section were recorded before the runs (\texttt{FIELD2\_PLAN\_2026-12-22.md}, git commit d900f71).
```

Replacement:

```latex
\textbf{Why.} An independent review found four problems in the first field study (the field runs of S14 and of the CTRL campaign): (1) \texttt{fix precession/spin} applies the Zeeman torque with \texttt{gyro}$\,=2\mu_B/\hbar$ (stock LAMMPS \texttt{src/SPIN/fix\_precession\_spin.cpp}, not modified by us), so the nominal 0.5 and 10~T acted as about 1 and 20~T; (2) the field was on during the preparation and at nominal $-10$~T reversed or disordered the start state (12 of 20 pulse runs); (3) the ``opposing/assisting'' label rested on the net moment, close to compensation at the start; (4) $+z$ and $-z$ ran on different machines. That study is superseded, and its numbers are not used for any statement. Design, tests and manuscript rules were recorded before the runs (\texttt{FIELD2\_PLAN\_2026-12-22.md}, git commit d900f71).
```

### Paragraph 2 of the short version

Original:

```latex
\textbf{Field scale.} A uniform state tilted by $30^\circ$ ($N_\mathrm{side}=8$, $T=0$, no anisotropy, with \texttt{fix moment/scale/spin}) precesses at 53.75~GHz/T for both species at input values 0.25, 5 and 10~T, i.e.\ $1.92\times27.99$~GHz/T, linear in $B$ (\texttt{field\_larmor.py}, \texttt{results/\allowbreak field\_larmor.txt}). We therefore quote the target field $B$ and give LAMMPS the input value $B/2$: the Zeeman energy $\mu_B\mu_iB$ is then exact, and the precession runs at 0.96 of the physical rate, the same time-scale offset that $\mu_\mathrm{ref}=1.92$ gives the whole model (main text Sec.~2.3). The field values of S13 are input values and act with twice the stated strength.
```

```latex
\textbf{Protocol.} The 300~K-start input of S14 ($N_\mathrm{side}=13$, set R, frozen lattice; 5~ps at $\alpha=0.1$ and 2~ps at $\alpha_t$ with zero field), after which \texttt{fix precession/spin} is redefined at the pulse start with the arm's field (and the unchanged anisotropy). Campaign P: 800~K, $d=5$, $B\in\{0,\pm0.5,\pm10\}$~T, 40 replicas. Campaign Q: no pulse (the $T_e^0$ and $T_e^0/2$ stages held at 300~K), the same five fields, 20 replicas. All five arms of a replica use the same seed on the same machine (replicas with index mod 9 $<5$ on one workstation, the others on a second; same LAMMPS build), so they share the start state and the thermostat random numbers. $+z$ is the Fe direction at the start of the preparation. 300 runs, none failed. Read-outs as in the main text.
```

```latex
\textbf{Integrity and start state (rules F0, F4).} In each of the 60 replicas the five arms have identical $m_{z,\mathrm{Fe}}$ and $m_{z,\mathrm{Gd}}$ at the pulse start, so the paired analysis applies. Campaign P: $m_{z,\mathrm{Fe}}=+0.697$ (minimum $+0.555$), $m_{z,\mathrm{Gd}}=-0.514$, net moment $M=(1-x)\mu_\mathrm{Fe}m_{z,\mathrm{Fe}}+x\mu_\mathrm{Gd}m_{z,\mathrm{Gd}}=+0.023\pm0.019\,\mu_B$ per atom (mean $\pm$ s.d.; $M<0$ in 3 of 40); no replica has $|m_{z,\mathrm{Fe}}|<0.3$. Hence $+z$ is parallel to the Fe magnetization at the pulse start in every replica.
```

Replacement:

```latex
\textbf{Field scale and protocol.} A uniform tilted state precesses at 53.75~GHz/T for both species at input values 0.25, 5 and 10~T, i.e.\ $1.92\times27.99$~GHz/T (\texttt{field\_larmor.py}). We therefore quote the target field $B$ and give LAMMPS the input $B/2$: the Zeeman energy is then exact, and the precession runs at 0.96 of the physical rate, the time-scale offset that $\mu_\mathrm{ref}=1.92$ gives the whole model (main text Sec.~2.3). The field values of S13 are input values. The S14 input is prepared at zero field and the arm's field is switched on at the pulse start. Campaign P: 800~K, $d=5$, $B\in\{0,\pm0.5,\pm10\}$~T, 40 replicas; campaign Q: no pulse, the same fields, 20 replicas. All five arms of a replica use the same seed on the same machine and have identical sublattice $m_z$ at the pulse start (rules F0, F4); 300 runs, none failed. In campaign P, $m_{z,\mathrm{Fe}}=+0.697$ (minimum $+0.555$) and the net moment is $+0.023\pm0.019\,\mu_B$ per atom, so $+z$ is parallel to the Fe magnetization at the pulse start in every replica.
```

### Paragraph 3 of the short version

Original:

```latex
\textbf{Primary test (F1).} No comparison has Holm-adjusted $p<0.05$, so by the recorded rule no field effect is stated. The Newcombe intervals of $+0.5$~T vs 0 and $+10$ vs $-10$~T just exclude zero, while the McNemar test, the pre-stated test, gives $p=0.057$ and 0.052 before correction; we follow the pre-stated test. With 40 pairs the first Holm step ($p<0.05/6$) needs at least 8 discordant pairs all in one direction, a difference of 0.20; an uncorrected test needs 6 (0.15). Field effects smaller than this are not excluded.
```

```latex
\textbf{Secondary read-out (F3).} With the $t_\mathrm{end}$ criterion no comparison is resolved either (smallest Holm $p=0.38$, $+10$ vs $-10$~T: 0.18 vs 0.40, uncorrected $p=0.064$).
```

```latex
\textbf{Background (F2).} Every pulse-free upper Wilson bound exceeds 0.10 (0.30 at zero field, 0.16 otherwise), so each pulse arm is read as an excess over the background of its own field: Fisher $p\leq0.004$ for every field (P arm vs Q arm). The 2/20 at zero field do not differ from the 0/40 of S16 (Fisher $p=0.11$); pooled, the zero-field pulse-free rate is 2/60 = 0.03 [0.01, 0.11].
```

```latex
\textbf{Falsification of the paired premise.} The zero-field arm, 20/40, agrees with the 800~K, $d=5$ cell of S14 (11/20, run on the cluster with other seeds; Fisher $p=0.79$), and it is the same on both workstations (12/24 and 8/16). The field results are therefore not a machine or seed effect of this campaign.
```

Replacement:

```latex
\textbf{Tests (rules F1--F3).} No comparison has Holm-adjusted $p<0.05$, so by the recorded rule no field effect is stated. The Newcombe intervals of $+0.5$~T vs 0 and $+10$ vs $-10$~T just exclude zero, while the pre-stated McNemar test gives $p=0.057$ and 0.052 before correction; we follow the pre-stated test. With 40 pairs the first Holm step needs at least 8 one-directional discordant pairs, a difference of 0.20 (uncorrected: 6, 0.15); smaller field effects are not excluded. At $t_\mathrm{end}$ no comparison is resolved either (smallest Holm $p=0.38$). Every pulse-free upper Wilson bound exceeds 0.10, so each pulse arm is read against its own field's background (Fisher $p\leq0.004$ for every field). The zero-field arm agrees with the 800~K, $d=5$ cell of S14 (11/20; Fisher $p=0.79$) and between the two workstations (12/24 and 8/16).
```

### Paragraph 4 of the short version

Original:

```latex
\textbf{Manuscript (F5).} No field effect is resolved at 0.5 or 10~T in either direction at this cell, so the statement of the first study that 0.5~T raised $P$ (0.90 vs 0.55) is withdrawn. Rule F5 also kept the statement that a 10~T field does not reduce switching, consistent with Ostler \textit{et al.} An independent review of this revision (2026-12-23) found that this misdescribes Ostler \textit{et al.}: their 10, 40 and 50~T runs are simulations from a 0~K start, and in their model about 8~T along the initial Fe direction prevents the reversal judged at 10~ps (their Fig.~5). The sentence is therefore replaced by the measured result: at $+10$~T, $P=0.45$ (change $-0.05$ [$-0.28$, $+0.18$]), so 10~T does not prevent the reversal at this condition; the set-ups differ (start state, pulse, read-out), and the field scales are not compared further (main text Sec.~3.6).
```

Replacement:

```latex
\textbf{Manuscript (F5).} The first study's statement that 0.5~T raised $P$ (0.90 vs 0.55) is withdrawn. Rule F5 also kept the statement that 10~T does not reduce switching, consistent with Ostler \textit{et al.}; an independent review (2026-12-23) found that this misdescribes Ostler \textit{et al.}, whose 10, 40 and 50~T runs are simulations from a 0~K start and in whose model about 8~T along the initial Fe direction prevents the reversal judged at 10~ps (their Fig.~5). The sentence is replaced by the measured result: at $+10$~T, $P=0.45$ (change $-0.05$ [$-0.28$, $+0.18$]), so 10~T does not prevent the reversal at this condition; the set-ups differ (start state, pulse, read-out), and the field scales are not compared further (main text Sec.~3.6) (\texttt{lt\_field2.py}, \texttt{field2\_analyze.py}, \texttt{make\_eq\_figs.py}).
```

### Deleted paragraph

Original:

```latex
\textbf{Reproducibility.} Driver \texttt{paper/\allowbreak revision/\allowbreak longtail/\allowbreak lt\_field2.py} (wrapping \texttt{lt\_eq.py}); field scale \texttt{field\_larmor.py}; analysis \texttt{field2\_analyze.py} (\texttt{results/\allowbreak field2\_summary.txt}, \texttt{field2\_cells.csv}, \texttt{field2\_tests.csv}); ledgers \texttt{results/\allowbreak field2\_ledger\_*\_w*.csv}; figure \texttt{paper/\allowbreak figure/\allowbreak make\_eq\_figs.py} (\texttt{fig\_field2}).
```

Replacement: deleted.
Where it lives now: script names gathered into the closing parenthesis of the section; paths and result/ledger file names dropped.
