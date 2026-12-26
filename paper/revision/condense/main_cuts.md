# main_short.tex: record of cut and rewritten passages

Source: `paper/main.tex` (unchanged). Condensed version: `paper/main_short.tex`.

For each passage of `main.tex` (in document order) the original LaTeX is quoted verbatim, followed by the replacement in `main_short.tex` and a note on what was removed and where that information now lives. Line numbers refer to `main.tex` / `main_short.tex` as created on 2026-12-25.

Unchanged in `main_short.tex` (verbatim): preamble and front matter (title, authors, affiliations, emails), keywords, all section/subsection headings and `\label` keys, all equations, the `verbatim` command-syntax block, all figure files and labels, the Fig. 3 caption, Table 1, Code and data availability, Acknowledgments, the Declaration of generative AI, and the bibliography.

Information that was dropped and is NOT kept in the Supplementary (restore from the quotes below if wanted): the per-cell $J_1$ paired-test values and the single-equilibrium-run $J_1$ comparison (Sec. 2.4); the "no cell of 20 runs contains more than two tilted runs" remark (Sec. 2.4); the fix ttm syntax and $C_e$ of the initial three-temperature run (Sec. 3.1); the $1.6\sigma$ threshold remark and the Fe fluctuation 0.007 (Sec. 3.2); Ostler et al.'s 40 T statement (Sec. 3.6).

## Removed `\bibitem` entries

None. All 61 references remain cited and are kept verbatim.

## Abstract

### main.tex line 48

Original:

```latex
Atomistic spin dynamics (ASD) simulations of ultrafast demagnetization and all-optical switching usually assume a rigid lattice, although spin--lattice dynamics with electron-temperature baths exists in SPILADY and UppASD. The SPIN package of LAMMPS propagates spins and lattice together with general interatomic potentials, but its spin thermostat couples only to one global temperature, precluding three-temperature simulations. We add two fixes: \texttt{langevin/spin/ttm}, coupling the spin bath to the local electron temperature of \texttt{fix ttm}, and \texttt{moment/scale/spin}, supplying the per-atom moment dependence required for several magnetic species ($1/\mu_i$ deterministic and, as in standard ASD, fluctuation--dissipation-consistent $1/\sqrt{\mu_i}$ stochastic scaling). Single-species benchmarks, and a two-species equilibrium test in which, with the $1/\mu_i$ torque scaling, both sublattices reach the bath temperature only if the noise is rescaled as well, validate the framework. In a laser-heated Fe slab, replacing the depth-resolved electron temperature by its depth average changes the demagnetization strongly, whereas lattice motion and strain-modulated exchange change it by at most $\approx$5\% (slab) and $\approx$10\% (front) of its depth (upper ends of post-hoc 95\% intervals). For GdFeCo with literature parameters on a frozen lattice, started from a 300~K equilibrium state, thermal switching reaches $P=1.00$, against 2 of 60 pulse-free control runs; Fe reverses before Gd, through a nearly demagnetized state. Judged 20~ps after the pulse start, the critical cooling duration decreases monotonically with peak electron temperature down to the shortest duration simulated, $P\geq0.8$ for Gd fractions 0.18--0.32 at the one condition scanned, and no dependence on size, damping or anisotropy is resolved; judging at $t_\mathrm{end}=0.8d$~ps, shortly after the pulse and before Gd settles, distorts these trends. In a model moving-lattice test started from the ordered $T=0$ state, lattice motion lowers $P$ at $t_\mathrm{end}$ by up to 0.12 (near the switching boundary, $p=0.002$) and causes no resolved change after 20~ps.
```

Replacement (main_short.tex line 48):

```latex
Atomistic spin dynamics (ASD) of ultrafast demagnetization and all-optical switching usually assume a rigid lattice, although spin--lattice dynamics with electron-temperature baths exists in SPILADY and UppASD. LAMMPS SPIN couples spins and lattice with general interatomic potentials, but its spin thermostat has one global temperature. We add two fixes: \texttt{langevin/spin/ttm}, coupling the spin bath to the local electron temperature of \texttt{fix ttm}, and \texttt{moment/scale/spin}, supplying the per-atom moment dependence for several magnetic species ($1/\mu_i$ deterministic and fluctuation--dissipation-consistent $1/\sqrt{\mu_i}$ stochastic scaling). Single-species benchmarks and a two-species equilibrium test (both sublattices reach the bath temperature only if the noise is rescaled) validate the framework. In a laser-heated Fe slab, replacing the depth-resolved electron temperature by its depth average changes the demagnetization strongly, whereas lattice motion and strain-modulated exchange change it by at most $\approx$5\% (slab) and $\approx$10\% (front) of its depth (upper ends of post-hoc 95\% intervals). For GdFeCo with literature parameters on a frozen lattice, from a 300~K equilibrium state, thermal switching reaches $P=1.00$, against 2 of 60 pulse-free control runs; Fe reverses before Gd, through a nearly demagnetized state. Judged 20~ps after the pulse, the critical cooling duration decreases monotonically with peak electron temperature, $P\geq0.8$ for Gd fractions 0.18--0.32 at the one condition scanned, and no dependence on size, damping or anisotropy is resolved; judging at $t_\mathrm{end}=0.8d$~ps, before Gd settles, distorts these trends. In a model moving-lattice test from the ordered $T=0$ state, lattice motion lowers $P$ at $t_\mathrm{end}$ by up to 0.12, with no resolved change after 20~ps.
```

Notes: Shortened from 294 to 248 words (counting inline math as one word). Dropped: "precluding three-temperature simulations"; "as in standard ASD" (stated in Introduction and Sec. 2.3); "with the $1/\mu_i$ torque scaling" and "as well"; "down to the shortest duration simulated" (Sec. 3.3: $d_c\leq1$, the smallest $d$ run, from 2000 K up); "shortly after the pulse"; "(near the switching boundary, $p=0.002$)" for the moving-lattice result (kept in Discussion, Limitations (i)). All retained numbers verbatim.

## 1 Introduction

### main.tex line 61

Original:

```latex
The discovery by Beaurepaire \textit{et al.}\cite{Beaurepaire1996} that a femtosecond laser pulse quenches the magnetization of a Ni film on a sub-picosecond timescale opened the field of ultrafast spin dynamics and posed a question of fundamental importance: how is angular momentum transferred out of the spin system orders of magnitude faster than conventional precessional dynamics allows? Beyond its fundamental interest---the microscopic channels proposed include Elliott--Yafet spin-flip scattering\cite{Koopmans2010,Steiauf2009}, electron--magnon scattering, superdiffusive spin transport\cite{Battiato2010}, optical inter-site spin transfer\cite{Dewhurst2018}, and laser-induced lattice strain, with relative contributions still debated\cite{Chen2025}---ultrafast demagnetization underpins prospective technologies: heat-assisted magnetic recording (HAMR)\cite{Kryder2008}, spintronic terahertz emitters\cite{Seifert2016}, and, most directly, all-optical switching (AOS) of magnetization without any applied field\cite{Stanciu2007,Radu2011,Ostler2012}. A recent comprehensive review of experimental methods, phenomenological models, and proposed microscopic origins is given by Chen \textit{et al.}\cite{Chen2025}; see also the earlier review by Kirilyuk, Kimel, and Rasing\cite{Kirilyuk2010}. Beyond GdFeCo, all-optical helicity-dependent switching has since been demonstrated across a broad range of engineered ferrimagnetic and synthetic multilayer materials\cite{Lambert2014,Mangin2014}, and the reversal pathway itself has been resolved experimentally as proceeding through a strongly nonequilibrium, non-precessional state\cite{Vahaplar2009}, consistent with the atomistic picture developed here.
```

Replacement (main_short.tex line 61):

```latex
The discovery by Beaurepaire \textit{et al.}\cite{Beaurepaire1996} that a femtosecond laser pulse quenches the magnetization of a Ni film on a sub-picosecond timescale opened the field of ultrafast spin dynamics and raised the question of how angular momentum leaves the spin system so quickly. The microscopic channels proposed include Elliott--Yafet spin-flip scattering\cite{Koopmans2010,Steiauf2009}, electron--magnon scattering, superdiffusive spin transport\cite{Battiato2010}, optical inter-site spin transfer\cite{Dewhurst2018}, and laser-induced lattice strain, with relative contributions still debated (see the reviews\cite{Chen2025,Kirilyuk2010}). Ultrafast demagnetization underpins heat-assisted magnetic recording (HAMR)\cite{Kryder2008}, spintronic terahertz emitters\cite{Seifert2016}, and all-optical switching (AOS) of magnetization without any applied field\cite{Stanciu2007,Radu2011,Ostler2012}. All-optical helicity-dependent switching has since been demonstrated in a broad range of ferrimagnetic and synthetic multilayer materials\cite{Lambert2014,Mangin2014}, and the reversal has been resolved as proceeding through a strongly nonequilibrium, non-precessional state\cite{Vahaplar2009}.
```

Notes: Condensed. Dropped the rhetorical phrasing ("posed a question of fundamental importance ... orders of magnitude faster than conventional precessional dynamics allows", "Beyond its fundamental interest", "prospective technologies", "most directly"), the separate review sentence (Chen2025 and Kirilyuk2010 now cited together as "the reviews"), and the closing clause "consistent with the atomistic picture developed here" (dropped). All citations kept.

### main.tex line 63

Original:

```latex
The most celebrated AOS system is the amorphous rare-earth--transition-metal ferrimagnet GdFeCo. Stanciu \textit{et al.} first demonstrated all-optical reversal with circularly polarized pulses\cite{Stanciu2007}; Radu \textit{et al.} revealed a transient ferromagnetic-like state in which the Gd and Fe sublattices, coupled antiferromagnetically in equilibrium, momentarily align during the reversal, under a small applied bias field ($\mu_0 H = 0.5$~T) used to bias the reversal direction for read-out\cite{Radu2011}; and Ostler \textit{et al.} established that a single linearly polarized (purely thermal) pulse suffices with \textit{no} applied field---switching is a deterministic consequence of ultrafast heating alone\cite{Ostler2012}. The theoretical understanding of these experiments rests on atomistic spin dynamics (ASD): stochastic LLG equations for classical atomic spins coupled, through Langevin thermostats, to the electron temperature of a two-temperature model (2TM)\cite{Kazantseva2008,Evans2014}. The atomistic modeling methodology common to this line of work---antiferromagnetically coupled sublattices with a 2TM-driven Langevin spin bath---was later formalized and released as the open-source VAMPIRE code by the same research group\cite{Evans2014}.
```

Replacement (main_short.tex line 63):

```latex
The most celebrated AOS system is the amorphous rare-earth--transition-metal ferrimagnet GdFeCo. Stanciu \textit{et al.} first demonstrated all-optical reversal with circularly polarized pulses\cite{Stanciu2007}; Radu \textit{et al.} revealed a transient ferromagnetic-like state in which the antiferromagnetically coupled Gd and Fe sublattices momentarily align, under a small bias field ($\mu_0 H = 0.5$~T) used for read-out\cite{Radu2011}; and Ostler \textit{et al.} showed that a single linearly polarized (purely thermal) pulse suffices with no applied field\cite{Ostler2012}. The theoretical understanding of these experiments rests on atomistic spin dynamics (ASD): stochastic LLG equations for classical atomic spins coupled, through Langevin thermostats, to the electron temperature of a two-temperature model (2TM)\cite{Kazantseva2008,Evans2014}, a methodology released as the open-source VAMPIRE code\cite{Evans2014}.
```

Notes: Condensed. Dropped "switching is a deterministic consequence of ultrafast heating alone", "used to bias the reversal direction" (read-out purpose kept) and the emphasis on "no"; the VAMPIRE sentence ("The atomistic modeling methodology common to this line of work ... by the same research group") reduced to a clause. All citations kept.

### main.tex line 65

Original:

```latex
Most ASD studies of ultrafast magnetism, including the GdFeCo work performed with VAMPIRE\cite{Evans2014} and calculations with UppASD\cite{Eriksson2017} and SPIRIT\cite{Mueller2019}, treat the lattice as rigid: spins are the only dynamical variables, and phonons enter solely through the 2TM lattice-temperature reservoir. This excludes phenomena in which the lattice responds mechanically to the laser pulse---picosecond strain waves, magnetoelastic anisotropy transients---the ``laser-induced lattice strain'' channel identified as one of the four candidate origins of ultrafast demagnetization\cite{Chen2025,Kimel2019}. Spin--lattice dynamics (SLD), which integrates coupled spin and atomic equations of motion, has however been developed in several codes: SPILADY\cite{Ma2008,Ma2011,Ma2016,Ma2020}, including a spin--lattice--electron model for Fe whose electron temperature can vary in space (heat diffusion between linked cells) and which was applied to laser-induced demagnetization of Fe films with a spatially uniform electron temperature\cite{Ma2012}; UppASD\cite{Hellsvik2019}, applied with a heat-conserving three-temperature model to ultrafast demagnetization of Ni, Fe, and Co and of 4$f$ antiferromagnets\cite{Pankratova2022,Pankratova2024,Pankratova2025}; a development module of VAMPIRE based on the SLD model of Strungaru \textit{et al.}\cite{Strungaru2021}; and in-house codes\cite{Perera2016,Perera2017,Assmann2019,Dednam2022,Weissenhofer2023}, now increasingly combined with machine-learned magnetic interatomic potentials\cite{Yu2024a,Yu2024b,Kostiuchenko2024}. SLD has addressed spin-to-lattice angular-momentum transfer\cite{Mankovsky2022,Weissenhofer2023}, observed experimentally as the ultrafast Einstein--de Haas effect\cite{Dornes2019}, and phonon-driven magnetization switching\cite{Strungaru2024}. In the two-dimensional van der Waals magnets, laser-driven dynamics of CrI$_3$-type materials has been modeled with ASD and generalized two-temperature models\cite{Dabrowski2022,Strungaru2025}, first-principles spin--lattice couplings are now available\cite{Sadhukhan2022}, and SLD of monolayer CrI$_3$ and CrTe$_2$ has been performed with machine-learned potentials\cite{Yu2024b}. The SPIN package\cite{Tranchida2018} of the general-purpose molecular dynamics code LAMMPS\cite{Thompson2022} also integrates coupled spin and lattice equations of motion symplectically, with magnetic exchange forces acting on atomic positions and general interatomic potentials (EAM, or machine-learned potentials such as SNAP) providing lattice cohesion, so that a strained or vibrating lattice modulates the exchange coupling $J(r_{ij})$ through its distance dependence. LAMMPS SPIN has been applied to spin--lattice relaxation in iron\cite{Tranchida2018}, magnetoelastic properties of cubic crystals\cite{Nieves2021}, machine-learned magnetoelastic potentials for $\alpha$-Fe\cite{Nikolov2021}, and the magnetism of iron under compression\cite{dosSantos2023}, and an implicit SLD integrator has been developed for it\cite{Cooke2022}.
```

Replacement (main_short.tex line 65):

```latex
Most ASD studies of ultrafast magnetism, including the GdFeCo work with VAMPIRE\cite{Evans2014} and calculations with UppASD\cite{Eriksson2017} and SPIRIT\cite{Mueller2019}, treat the lattice as rigid, which excludes the laser-induced lattice-strain channel\cite{Chen2025,Kimel2019}. Spin--lattice dynamics (SLD), which integrates coupled spin and atomic equations of motion, has however been developed in SPILADY\cite{Ma2008,Ma2011,Ma2016,Ma2020}, including a spin--lattice--electron model for Fe whose electron temperature can vary in space, applied to laser-induced demagnetization of Fe films with a spatially uniform electron temperature\cite{Ma2012}; in UppASD\cite{Hellsvik2019}, with a heat-conserving three-temperature model for Ni, Fe, Co and 4$f$ antiferromagnets\cite{Pankratova2022,Pankratova2024,Pankratova2025}; in a development module of VAMPIRE\cite{Strungaru2021}; and in in-house codes\cite{Perera2016,Perera2017,Assmann2019,Dednam2022,Weissenhofer2023}, increasingly combined with machine-learned magnetic interatomic potentials\cite{Yu2024a,Yu2024b,Kostiuchenko2024}. SLD has addressed spin-to-lattice angular-momentum transfer\cite{Mankovsky2022,Weissenhofer2023}, observed as the ultrafast Einstein--de Haas effect\cite{Dornes2019}, and phonon-driven switching\cite{Strungaru2024}. For two-dimensional van der Waals magnets, laser-driven dynamics has been modeled with ASD and generalized two-temperature models\cite{Dabrowski2022,Strungaru2025}, first-principles spin--lattice couplings are available\cite{Sadhukhan2022}, and SLD of monolayer CrI$_3$ and CrTe$_2$ has been performed with machine-learned potentials\cite{Yu2024b}. The SPIN package\cite{Tranchida2018} of LAMMPS\cite{Thompson2022} integrates coupled spin and lattice equations symplectically, with general interatomic potentials (EAM, or machine-learned potentials such as SNAP), so that a strained or vibrating lattice modulates the exchange $J(r_{ij})$. It has been applied to spin--lattice relaxation in iron\cite{Tranchida2018}, magnetoelastic properties of cubic crystals\cite{Nieves2021}, machine-learned magnetoelastic potentials for $\alpha$-Fe\cite{Nikolov2021} and iron under compression\cite{dosSantos2023}, and an implicit SLD integrator has been developed for it\cite{Cooke2022}.
```

Notes: Condensed. Dropped "spins are the only dynamical variables, and phonons enter solely through the 2TM lattice-temperature reservoir", the examples "picosecond strain waves, magnetoelastic anisotropy transients" (still in Outlook) and "identified as one of the four candidate origins"; SPILADY "(heat diffusion between linked cells)"; LAMMPS SPIN description shortened ("with magnetic exchange forces acting on atomic positions ... through its distance dependence" condensed; the force is stated in Sec. 2.1). The van der Waals sentence was split; "CrI$_3$-type materials" generalized to "two-dimensional van der Waals magnets" (citations unchanged). All citations kept.

### main.tex line 67

Original:

```latex
(``\texttt{fix}'' below is LAMMPS's own generic term for a time-integration or constraint operator attached to a group of atoms -- unrelated to its colloquial English sense of ``correction''; we use the literal LAMMPS command names throughout, e.g.\ \texttt{fix ttm}, \texttt{fix langevin/spin/ttm}, since these are the actual, citable commands a reader would type.) LAMMPS SPIN as distributed cannot perform three-temperature (3TM) simulations of laser-excited magnets: its spin Langevin thermostat (\texttt{fix langevin/spin}) accepts only a single, global, time-independent bath temperature, and its integrator does not carry the per-atom moment dependence required once a system contains more than one magnetic species. Three-temperature SLD has been demonstrated before outside LAMMPS: for single-element Fe with a spatially resolved electron temperature\cite{Ma2012,Ma2016}, and with a spatially uniform, heat-conserving electron bath in UppASD\cite{Pankratova2022,Pankratova2024}. Our contribution is to make this capability available in LAMMPS, coupled to the existing \texttt{fix ttm} electron-temperature grid and consistent for multiple magnetic species; SPILADY's spin--lattice--electron model already combines a spatially resolved electron temperature with a symplectic SLD integrator for a single magnetic species (Fe)\cite{Ma2012}; to our knowledge, no published code combines these with a moment-consistent thermostat for several magnetic species and general interatomic potentials. We close both gaps. First, \texttt{fix langevin/spin/ttm} couples the stochastic spin bath to the local, time-varying electron-temperature field already computed by \texttt{fix ttm}, so a single electron-temperature reservoir simultaneously and symmetrically drives lattice heating (the pre-existing electron--phonon pathway) and spin disorder (our new electron--spin pathway) the instant the laser deposits energy into the electron subsystem---completing the electron--lattice--spin triangle within one LAMMPS input script. Second, \texttt{fix moment/scale/spin} supplies the atomistic-LLG moment prefactor: the deterministic exchange-precession and damping torques scale as $1/\mu_i$, while---as in standard ASD practice\cite{Evans2014,Skubic2008}, as required by the fluctuation--dissipation theorem, and as we verify explicitly (Sec.~\ref{sec:moment})---the stochastic noise \textit{amplitude} must scale as $1/\sqrt{\mu_i}$, a distinction that matters as soon as a simulation contains atoms of different moment (e.g., Fe and Gd in GdFeCo). We validate the corrected framework on a hierarchy of benchmarks culminating in the GdFeCo AOS problem, and give a general prescription for re-deriving the radial exchange function of \texttt{pair\_style spin/exchange} on non-bcc lattices, a second, independent pitfall encountered en route. The source-level diagnosis, code implementation, and the large statistical simulation campaigns underlying this work were carried out with substantial assistance from an AI coding agent (see the Declaration of generative AI and AI-assisted technologies statement before the references), following a growing body of AI-assisted computational-physics work spanning performance engineering of micromagnetic GPU codes\cite{You2026JMag}, development of a cross-platform CPU/GPU micromagnetic simulator\cite{You2026CSD}, and noise characterization of GPU quantum-circuit simulation\cite{You2026arXiv}.
```

Replacement (main_short.tex line 67):

```latex
(``\texttt{fix}'' is LAMMPS's term for an operator attached to a group of atoms; we use the literal command names.) LAMMPS SPIN as distributed cannot perform three-temperature (3TM) simulations of laser-excited magnets: its spin Langevin thermostat (\texttt{fix langevin/spin}) accepts only a single, global, time-independent bath temperature, and its integrator does not carry the per-atom moment dependence required once a system contains more than one magnetic species. Three-temperature SLD has been demonstrated outside LAMMPS, for Fe with a spatially resolved electron temperature\cite{Ma2012,Ma2016} and with a spatially uniform, heat-conserving electron bath in UppASD\cite{Pankratova2022,Pankratova2024}. SPILADY's spin--lattice--electron model combines a spatially resolved electron temperature with a symplectic SLD integrator for a single magnetic species (Fe)\cite{Ma2012}; to our knowledge, no published code combines these with a moment-consistent thermostat for several magnetic species and general interatomic potentials. We close both gaps in LAMMPS. First, \texttt{fix langevin/spin/ttm} couples the stochastic spin bath to the local, time-varying electron-temperature field already computed by \texttt{fix ttm}, so that one electron-temperature reservoir drives lattice heating and spin disorder in parallel. Second, \texttt{fix moment/scale/spin} supplies the atomistic-LLG moment prefactor: the deterministic torques scale as $1/\mu_i$, while---as in standard ASD practice\cite{Evans2014,Skubic2008}, as required by the fluctuation--dissipation theorem (FDT), and as we verify explicitly (Sec.~\ref{sec:moment})---the noise amplitude must scale as $1/\sqrt{\mu_i}$, which matters as soon as atoms of different moment (Fe and Gd in GdFeCo) are present. We validate the framework on a hierarchy of benchmarks culminating in GdFeCo AOS, and give a prescription for re-deriving the radial exchange function of \texttt{pair\_style spin/exchange} on non-bcc lattices. The source-level diagnosis, implementation and statistical campaigns were carried out with substantial assistance from an AI coding agent (see the Declaration of generative AI and AI-assisted technologies), following AI-assisted computational-physics work on performance engineering of micromagnetic GPU codes\cite{You2026JMag}, a cross-platform CPU/GPU micromagnetic simulator\cite{You2026CSD}, and noise characterization of GPU quantum-circuit simulation\cite{You2026arXiv}.
```

Notes: Condensed. Parenthetical explanation of the LAMMPS term "fix" shortened. Dropped: "Our contribution is to make this capability available in LAMMPS, coupled to the existing fix ttm electron-temperature grid and consistent for multiple magnetic species" (merged into "We close both gaps in LAMMPS"); "simultaneously and symmetrically", "(the pre-existing electron--phonon pathway)", "(our new electron--spin pathway) the instant the laser deposits energy into the electron subsystem---completing the electron--lattice--spin triangle within one LAMMPS input script" (parallel channels stated in Sec. 2.2); "a second, independent pitfall encountered en route"; "statement before the references"; "a growing body of". Novelty hedge "to our knowledge" kept. Three C.-Y. You AI references kept.

### main.tex line 69

Original:

```latex
This paper is organized as a methods paper with application validation (Fig.~\ref{fig:overview} places the work in the context of the field's development). Section~\ref{sec:methods} describes the 3TM coupling, the moment/FDT correction, the GdFeCo model, the exchange-function re-derivation, and our task-parallel computational strategy. Section~\ref{sec:results} validates single-species dynamics (precession, a continuous demagnetization--remagnetization--precession trajectory, and the three-temperature coupling itself directly; the Curie temperature is validated in Supplementary S9, a longitudinal-acoustic strain pulse in a live lattice is demonstrated qualitatively in Supplementary S8, and a controlled laser-heated Fe-slab test separates the lattice and local-electron-temperature channels, Supplementary S10), then presents the GdFeCo results: sublattice dynamics and the transient same-sign interval, the literature-damping phase diagram and its dependence on the read-out time and on the initial state (Supplementary S6, S14), a self-consistent two-temperature pulse (Supplementary S11), the composition dependence, sensitivity and system-size convergence, and the dependence on an applied field. Section~\ref{sec:discussion} discusses the switching mechanism, remaining limitations, and prospects.
```

Replacement (main_short.tex line 69):

```latex
Figure~\ref{fig:overview} places the work in the context of the field. Section~\ref{sec:methods} describes the 3TM coupling, the moment/FDT correction, the GdFeCo model, the exchange-function re-derivation and the computational strategy; Section~\ref{sec:results} presents the single-species validation and the GdFeCo results; Section~\ref{sec:discussion} discusses the switching mechanism, limitations and prospects.
```

Notes: Organization paragraph shortened; the detailed roadmap of Supplementary sections (S6, S8, S9, S10, S11, S14) dropped here; each pointer remains at the relevant place in Secs. 2-4.

## 1 Introduction (Fig. 1 caption)

### main.tex line 74

Original:

```latex
\caption{Conceptual overview of ultrafast-demagnetization research and the position of this work. From the discovery experiments (femtosecond demagnetization, all-optical switching) and their phenomenological description (two- and three-temperature models), the field has developed two atomistic-simulation branches: rigid-lattice atomistic spin dynamics (ASD; e.g., VAMPIRE in the GdFeCo literature) and spin--lattice dynamics (SLD; e.g., SPILADY, UppASD, and the SPIN package of LAMMPS). This work equips LAMMPS SPIN with the 3TM coupling and moment/FDT correction needed to reproduce, qualitatively, the ASD-branch results on the canonical GdFeCo benchmark, while retaining its general interatomic-potential (EAM or machine-learned) lattice description.}
```

Replacement (main_short.tex line 74):

```latex
\caption{Conceptual overview of ultrafast-demagnetization research and the position of this work. From the discovery experiments and their phenomenological description (two- and three-temperature models), the field has developed rigid-lattice atomistic spin dynamics (ASD; e.g., VAMPIRE) and spin--lattice dynamics (SLD; e.g., SPILADY, UppASD, and the SPIN package of LAMMPS). This work equips LAMMPS SPIN with the 3TM coupling and moment/FDT correction needed to reproduce, qualitatively, the ASD-branch results on the GdFeCo benchmark, while retaining its general interatomic-potential lattice description.}
```

Notes: Caption shortened: dropped "(femtosecond demagnetization, all-optical switching)", "two atomistic-simulation branches", "in the GdFeCo literature", "canonical", "(EAM or machine-learned)".

## 2.1 Atomistic spin--lattice dynamics

### main.tex line 86

Original:

```latex
where $\boldsymbol{\omega}_i$ is the precession vector accumulated from magnetic interactions---here Heisenberg exchange with a distance-dependent function $J(r_{ij})$ (\texttt{pair\_style spin/exchange}), uniaxial anisotropy, and the stochastic and dissipative torques of the Langevin spin thermostat\cite{Garcia-Palacios1998}---while atomic positions evolve under the interatomic potential (EAM\cite{Chamati2006}) plus the exchange-mediated mechanical force $-\partial J(r_{ij})/\partial \mathbf{r}_{ij}\,(\mathbf{s}_i \cdot \mathbf{s}_j)$: because $J(r_{ij})$ is explicitly distance-dependent, any lattice strain or vibration directly and bidirectionally modulates the magnetic coupling. Spin and lattice sectors are advanced together by a symplectic Suzuki--Trotter decomposition\cite{Tranchida2018}. Where lattice dynamics are frozen (``lattice fixed''), the same code reduces to conventional rigid-lattice ASD, which we use for the GdFeCo production runs (Sec.~\ref{sec:gdfeco-model}); the live-lattice capability is exercised on single-species Fe (Sec.~\ref{sec:single}).
```

Replacement (main_short.tex line 86):

```latex
where $\boldsymbol{\omega}_i$ is the precession vector accumulated from magnetic interactions---here Heisenberg exchange with a distance-dependent function $J(r_{ij})$ (\texttt{pair\_style spin/exchange}), uniaxial anisotropy, and the stochastic and dissipative torques of the Langevin spin thermostat\cite{Garcia-Palacios1998}---while atomic positions evolve under the interatomic potential (EAM\cite{Chamati2006}) plus the exchange-mediated force $-\partial J(r_{ij})/\partial \mathbf{r}_{ij}\,(\mathbf{s}_i \cdot \mathbf{s}_j)$, so that lattice strain or vibration modulates the magnetic coupling and vice versa. Spin and lattice are advanced together by a symplectic Suzuki--Trotter decomposition\cite{Tranchida2018}. With the lattice frozen, the code reduces to conventional rigid-lattice ASD, which we use for the GdFeCo production runs (Sec.~\ref{sec:gdfeco-model}); the live-lattice capability is exercised on single-species Fe (Sec.~\ref{sec:single}).
```

Notes: Minor: "mechanical force" -> "force"; "because $J(r_{ij})$ is explicitly distance-dependent, any lattice strain or vibration directly and bidirectionally modulates the magnetic coupling" -> "so that lattice strain or vibration modulates the magnetic coupling and vice versa"; "Where lattice dynamics are frozen (lattice fixed)" -> "With the lattice frozen".

## 2.2 fix langevin/spin/ttm

### main.tex line 90

Original:

```latex
\texttt{fix ttm}'s electron-temperature grid $T_e(\mathbf{r},t)$ is heated by the laser source term and cools by two independent, parallel pathways reading the same instantaneous grid: the pre-existing electron--phonon term, which heats the lattice ($T_\mathrm{lattice}$), and our new \texttt{fix langevin/spin/ttm} electron--spin term, which drives the stochastic spin bath ($T_\mathrm{spin}$); a schematic is given in Supplementary S7, and a direct three-temperature verification in Sec.~\ref{sec:single} below. Because both channels are driven off one common source rather than a sequential relay, the relative equilibration rate of $T_\mathrm{spin}$ and $T_\mathrm{lattice}$ toward $T_e$ is set purely by the two coupling constants (electron--phonon: \texttt{fix ttm}'s $\gamma_p$ friction coefficient; electron--spin: $\alpha_t$), not by an artificial ordering.
```

Replacement (main_short.tex line 90):

```latex
\texttt{fix ttm}\cite{Duffy2007} evolves a finite-difference electron-temperature grid $T_e(\mathbf{r},t)$ coupled to the lattice kinetic energy through the electron--phonon coupling (the standard 2TM). Laser energy is injected into the electron subsystem, which relaxes through two parallel pathways reading the same instantaneous grid: the pre-existing electron--phonon term, which heats the lattice ($T_\mathrm{lattice}$), and our new electron--spin term, which drives the stochastic spin bath ($T_\mathrm{spin}$); a schematic is given in Supplementary S7. The relative equilibration rates of $T_\mathrm{spin}$ and $T_\mathrm{lattice}$ are therefore set by the two coupling constants (\texttt{fix ttm}'s $\gamma_p$ friction coefficient and $\alpha_t$), not by an artificial ordering. The new fix inherits from \texttt{fix langevin/spin} and replaces the constant bath temperature in the fluctuation--dissipation relation of the stochastic spin torque by the instantaneous electron temperature of the grid cell containing each atom:
```

Notes: Merged with the original third paragraph (fix ttm description) into one paragraph; the repeated description of the parallel electron--phonon and electron--spin channels is stated once. Dropped "and a direct three-temperature verification in Sec. 3.1 below" (the verification is in Sec. 3.1) and "Because both channels are driven off one common source rather than a sequential relay" (kept as "not by an artificial ordering").

### main.tex line 92

Original:

```latex
Throughout this paper, ``live-lattice'' denotes a simulation in which the atomic positions are a genuine dynamical degree of freedom, integrated under a real interatomic potential (here, EAM), as opposed to the frozen/rigid lattice used in most ASD simulations; a dynamical lattice, as in SLD codes generally\cite{Ma2008,Hellsvik2019,Tranchida2018,Strungaru2021}, is what makes lattice-strain and magnetoelastic phenomena accessible (Sec.~\ref{sec:single}), and it is the sense in which we say LAMMPS SPIN has a genuine spin--lattice coupling channel: because \texttt{pair\_style} \texttt{spin/exchange}'s $J(r_{ij})$ is evaluated at the instantaneous interatomic distance, a live lattice's strain or vibration modulates $J$, and $J$'s spatial derivative simultaneously exerts a mechanical force back on the atoms -- the channel is bidirectional for the exchange interaction specifically, though no additional magnetostrictive (spin-state-dependent anisotropy-strain) term is implemented.
```

Replacement (main_short.tex line 101):

```latex
``Live lattice'' below denotes a simulation in which the atomic positions are dynamical variables integrated under a real interatomic potential (here, EAM), as in SLD codes generally\cite{Ma2008,Hellsvik2019,Tranchida2018,Strungaru2021}. Because $J(r_{ij})$ is evaluated at the instantaneous interatomic distance, strain modulates $J$, and its spatial derivative acts back on the atoms; the channel is bidirectional for the exchange interaction, but no magnetostrictive (spin-state-dependent anisotropy-strain) term is implemented.
```

Notes: "Live-lattice" definition shortened: dropped "genuine", "as opposed to the frozen/rigid lattice used in most ASD simulations", "is what makes lattice-strain and magnetoelastic phenomena accessible (Sec. 3.1), and it is the sense in which we say LAMMPS SPIN has a genuine spin--lattice coupling channel". Kept: bidirectional for exchange only; no magnetostrictive term.

### main.tex line 94

Original:

```latex
\texttt{fix ttm}\cite{Duffy2007} evolves a finite-difference electron-temperature grid $T_e(\mathbf{r}, t)$ coupled to the atomic (lattice) kinetic energy through the electron--phonon coupling, i.e., the standard 2TM: when the laser deposits energy, it is injected directly into the electron subsystem, $T_e$, which then relaxes into the lattice via the existing electron--phonon term of \texttt{fix ttm} and, through our new fix, into the spin system via the electron--spin term below---both channels reading the \textit{same} instantaneous, spatially resolved $T_e(\mathbf{r},t)$, so lattice heating and spin disorder are driven in parallel from a common source rather than sequentially. Our new fix inherits from \texttt{fix langevin/spin} and replaces the constant bath temperature in the fluctuation--dissipation relation of the stochastic spin torque by the instantaneous electron temperature of the grid cell containing each atom:
```

Replacement: merged into the new paragraph at main_short.tex line 90 (quoted above).

Notes: Merged into the first paragraph of Sec. 2.2. Dropped the repetition "when the laser deposits energy ... both channels reading the same instantaneous, spatially resolved $T_e$ ... in parallel from a common source rather than sequentially".

### main.tex line 103

Original:

```latex
Implementation requires the base-class methods \texttt{compute\_single\_\allowbreak langevin}/\allowbreak\texttt{add\_temperature} to be virtual (a two-line upstream patch), after which the derived fix is picked up transparently by the SPIN integrator's existing thermostat lookup. In laboratory time, the electron grid is either driven by \texttt{fix ttm}'s own laser source term or, following the initial-condition convention of Ref.~\cite{Ostler2012}, instantaneously thermalized to a peak temperature $T_e^0$ and then allowed to recool through a prescribed schedule (Sec.~\ref{sec:gdfeco-model}); both drive spin disorder through the physically correct local channel.
```

Replacement (main_short.tex line 99):

```latex
Implementation requires the base-class methods \texttt{compute\_single\_\allowbreak langevin}/\allowbreak\texttt{add\_temperature} to be virtual (a two-line upstream patch), after which the derived fix is picked up transparently by the SPIN integrator's existing thermostat lookup. The electron grid is either driven by \texttt{fix ttm}'s own laser source term or, following Ref.~\cite{Ostler2012}, instantaneously thermalized to a peak temperature $T_e^0$ and recooled through a prescribed schedule (Sec.~\ref{sec:gdfeco-model}).
```

Notes: Dropped "In laboratory time", "the initial-condition convention of", "then allowed to", and "both drive spin disorder through the physically correct local channel".

## 2.3 fix moment/scale/spin

### main.tex line 107

Original:

```latex
In the atomistic LLG formalism the precession frequency of spin $i$ derives from the effective field $\mathbf{H}_i = -(1/\mu_i)\, \partial H/\partial \mathbf{s}_i$\cite{Evans2014,Atxitia2017}: the same exchange energy precesses a larger moment more slowly. \texttt{pair\_style spin/exchange} computes $\omega_i = (1/\hbar) \sum_j J(r_{ij})\, \mathbf{s}_j$ with no $\mu_i$ dependence, as documented; for a single species this omission is a benign rescaling of $J$ and of the time axis, but for a heterogeneous-moment system such as GdFeCo ($\mu_{Gd} = 7.63\,\mu_B$ vs $\mu_{Fe} = 1.92\,\mu_B$\cite{Ostler2011}) it eliminates the moment contrast responsible for the distinct sublattice time constants central to the switching mechanism. \texttt{fix moment/scale/spin} rescales the fully accumulated torque of atom $i$ by $\mu_{ref}/\mu_i$; because the SPIN integrator's Suzuki--Trotter loop recomputes the magnetic torque from scratch at every quarter-substep, the correct hook point is inside the integrator's per-atom recomputation itself (the point used by \texttt{fix setforce/spin}), requiring a minimal patch to \texttt{fix nve/spin}. With this correction the precession rate is $\boldsymbol\omega_i=(\mu_{ref}/\mu_i)(1/\hbar)\,\partial H/\partial\mathbf s_i$, against the physical $(g/\mu_i)(1/\hbar)\,\partial H/\partial\mathbf s_i$ with $g\approx2$. The moments fix the ratio between species, while $\mu_{ref}$ sets the absolute time scale. Because the electron-temperature profile and the read-out times are given in picoseconds, the results do depend on $\mu_{ref}$, and only $\mu_{ref}=g$ reproduces the physical time scale. With our choice $\mu_{ref}=\mu_{Fe}=1.92$ the spin dynamics run at $1.92/2.00=0.96$ of the physical rate (a 4\% smaller effective gyromagnetic ratio); we keep it for consistency with all production runs.
```

Replacement (main_short.tex line 105):

```latex
In the atomistic LLG formalism the precession frequency of spin $i$ derives from the effective field $\mathbf{H}_i = -(1/\mu_i)\, \partial H/\partial \mathbf{s}_i$\cite{Evans2014,Atxitia2017}: the same exchange energy precesses a larger moment more slowly. \texttt{pair\_style spin/exchange} computes $\omega_i = (1/\hbar) \sum_j J(r_{ij})\, \mathbf{s}_j$ with no $\mu_i$ dependence; for a single species this is a benign rescaling of $J$ and of the time axis, but for GdFeCo ($\mu_{Gd} = 7.63\,\mu_B$ vs $\mu_{Fe} = 1.92\,\mu_B$\cite{Ostler2011}) it eliminates the moment contrast responsible for the distinct sublattice time constants. \texttt{fix moment/scale/spin} rescales the fully accumulated torque of atom $i$ by $\mu_{ref}/\mu_i$ inside the integrator's per-atom torque recomputation, which the Suzuki--Trotter loop repeats at every quarter-substep (the hook point used by \texttt{fix setforce/spin}; a minimal patch to \texttt{fix nve/spin}). The precession rate is then $\boldsymbol\omega_i=(\mu_{ref}/\mu_i)(1/\hbar)\,\partial H/\partial\mathbf s_i$, against the physical $(g/\mu_i)(1/\hbar)\,\partial H/\partial\mathbf s_i$ with $g\approx2$: the moments fix the ratio between species, while $\mu_{ref}$ sets the absolute time scale, and only $\mu_{ref}=g$ reproduces the physical one. With our choice $\mu_{ref}=\mu_{Fe}=1.92$ the spin dynamics run at $1.92/2.00=0.96$ of the physical rate; we keep it for consistency with all production runs.
```

Notes: Condensed. Dropped "as documented"; "central to the switching mechanism"; the hook-point explanation reworded; "Because the electron-temperature profile and the read-out times are given in picoseconds, the results do depend on $\mu_{ref}$" condensed to "only $\mu_{ref}=g$ reproduces the physical one"; "(a 4\% smaller effective gyromagnetic ratio)" dropped (follows from 0.96).

### main.tex line 109

Original:

```latex
A separate, independent requirement governs the \textit{stochastic} part of the thermostat. The fluctuation--dissipation theorem fixes the noise variance to be proportional to the damping coefficient and the temperature; since the deterministic damping torque already carries $1/\mu_i$, the noise \textit{variance} must also carry $1/\mu_i$, and hence the noise \textit{amplitude} (standard deviation) must scale as $1/\sqrt{\mu_i}$---not $1/\mu_i$, which would over-suppress fluctuations on the heavy sublattice and violate FDT at equilibrium. This is the standard atomistic Langevin prescription, with noise variance $\propto \alpha k_B T/(\gamma \mu_i \Delta t)$ (Evans \textit{et al.}\cite{Evans2014}, Eq.~15; likewise in UppASD\cite{Skubic2008} and in the SLD model of Strungaru \textit{et al.}\cite{Strungaru2021}). The issue addressed here is specific to LAMMPS SPIN, whose \texttt{fix langevin/spin} carries no $\mu_i$ dependence, so a moment-dependent torque prefactor must be paired with a matching noise rescaling. \texttt{fix langevin/spin/ttm}'s optional \texttt{mu\_fdt <mu\_ref>} argument pre-scales the stochastic field by $\sqrt{\mu_i/\mu_{ref}}$, so that combined with \texttt{fix moment/scale/spin}'s $1/\mu_i$ torque scaling the net noise dependence is exactly $1/\sqrt{\mu_i}$. We verified this in an equilibrium test of the two-species production model (Supplementary S15; frozen lattice, $\alpha=0.1$ for both species, bath held at 150, 300 or 450~K for 20~ps, four seeds each, averages over the last 10~ps; plan recorded before the runs). The reference is the stock thermostat without any moment correction, which samples the canonical ensemble of the same spin Hamiltonian (only its time scales are wrong); its sublattice spin temperatures, from the estimator $T=\hbar\sum_i|\mathbf s_i\times\boldsymbol\omega_i|^2/(2k_B\sum_i\mathbf s_i\cdot\boldsymbol\omega_i)$ with the exchange and anisotropy precession vector $\boldsymbol\omega_i$\cite{Tranchida2018}, are within 1\% of the bath. With the production setting (\texttt{fix moment/scale/spin} and \texttt{mu\_fdt}), both sublattices also reach the bath temperature within 1\% (four seeds per arm resolve deviations of about 1--2\%), and $\langle|\mathbf m_\mathrm{Fe}|\rangle$ and $\langle|\mathbf m_\mathrm{Gd}|\rangle$ agree with the reference within the seed-to-seed 95\% intervals at all three temperatures (at 300~K, 0.7452 and 0.5492 against 0.7455 and 0.5507). With \texttt{mu\_fdt} disabled, Fe is still at the bath temperature, but the Gd sublattice equilibrates at 0.29--0.30 of it (88~K in a 300~K bath; somewhat above the noise-variance ratio $\mu_\mathrm{ref}/\mu_\mathrm{Gd}=0.25$) and is too strongly ordered ($\langle|\mathbf m_\mathrm{Gd}|\rangle=0.88$ instead of 0.55 at 300~K). The noise rescaling is therefore required, not optional. All results below use the FDT-consistent thermostat, which we further verify does not introduce spurious energy drift in the exact production configuration (adiabatic energy-conservation check, Supplementary S1).
```

Replacement (main_short.tex line 107):

```latex
A separate requirement governs the \textit{stochastic} part of the thermostat. The fluctuation--dissipation theorem makes the noise variance proportional to the damping coefficient and the temperature; since the damping torque carries $1/\mu_i$, the noise variance must also carry $1/\mu_i$, and the noise \textit{amplitude} must scale as $1/\sqrt{\mu_i}$---not $1/\mu_i$, which would over-suppress fluctuations on the heavy sublattice. This is the standard atomistic Langevin prescription, with noise variance $\propto \alpha k_B T/(\gamma \mu_i \Delta t)$ (Evans \textit{et al.}\cite{Evans2014}, Eq.~15; likewise in UppASD\cite{Skubic2008} and in the SLD model of Strungaru \textit{et al.}\cite{Strungaru2021}); the issue is specific to LAMMPS SPIN, whose \texttt{fix langevin/spin} carries no $\mu_i$ dependence. The optional \texttt{mu\_fdt <mu\_ref>} argument of \texttt{fix langevin/spin/ttm} pre-scales the stochastic field by $\sqrt{\mu_i/\mu_{ref}}$, so that combined with the $1/\mu_i$ torque scaling the net noise dependence is exactly $1/\sqrt{\mu_i}$. We verified this in an equilibrium test of the two-species production model (Supplementary S15; frozen lattice, $\alpha=0.1$, bath held at 150, 300 or 450~K, four seeds each; plan recorded before the runs). The reference is the stock thermostat without any moment correction, which samples the canonical ensemble of the same spin Hamiltonian (only its time scales are wrong); its sublattice spin temperatures\cite{Tranchida2018} are within 1\% of the bath. With the production setting, both sublattices also reach the bath temperature within 1\%, and $\langle|\mathbf m_\mathrm{Fe}|\rangle$ and $\langle|\mathbf m_\mathrm{Gd}|\rangle$ agree with the reference within the seed-to-seed 95\% intervals (at 300~K, 0.7452 and 0.5492 against 0.7455 and 0.5507). With \texttt{mu\_fdt} disabled, the Gd sublattice equilibrates at 0.29--0.30 of the bath temperature (88~K in a 300~K bath) and is too strongly ordered ($\langle|\mathbf m_\mathrm{Gd}|\rangle=0.88$ instead of 0.55 at 300~K). The noise rescaling is therefore required, not optional. All results below use the FDT-consistent thermostat, which introduces no spurious energy drift in the production configuration (Supplementary S1).
```

Notes: Condensed. Dropped: "and violate FDT at equilibrium"; the averaging window "averages over the last 10 ps" and "for both species" (Supplementary S15); the spin-temperature estimator formula $T=\hbar\sum_i|\mathbf s_i\times\boldsymbol\omega_i|^2/(2k_B\sum_i\mathbf s_i\cdot\boldsymbol\omega_i)$ (citation Tranchida2018 kept; formula in Supplementary S15); "(four seeds per arm resolve deviations of about 1--2\%)" (Supplementary S15); "With mu_fdt disabled, Fe is still at the bath temperature, but" and "somewhat above the noise-variance ratio $\mu_\mathrm{ref}/\mu_\mathrm{Gd}=0.25$" (Supplementary S15); "(fix moment/scale/spin and mu_fdt)" after "production setting"; "which we further verify does not introduce ... (adiabatic energy-conservation check" reworded.

## 2.4 GdFeCo model

### main.tex line 113

Original:

```latex
Following the established amorphous-GdFeCo modeling literature\cite{Ostler2012,Ostler2011}, we represent $Gd_{25}(FeCo)_{75}$ as a random binary alloy on an fcc lattice with $a = 3.6\,\text{\AA}$ (Fe and Co merged into one effective transition-metal species, denoted Fe); the production system is $N = 8788$ atoms (2197 Gd, 6591 Fe), with an independent random alloy configuration (Python's \texttt{random.sample}, an unbiased sample-without-replacement over lattice sites) drawn for every realization; this placement is verified quantitatively against the closed-form random-occupancy prediction in Supplementary S4. All magnetic parameters are literature values (Table~\ref{tab:params}), taken from Ostler \textit{et al.}\cite{Ostler2011,Ostler2012} except that both species share one gyromagnetic ratio (they set $\gamma_\mathrm{Fe}=1.05\gamma_\mathrm{Gd}$\cite{Ostler2012}), and consistent with Radu \textit{et al.}\cite{Radu2011}: $\mu_{Fe} = 1.92\,\mu_B$, $\mu_{Gd} = 7.63\,\mu_B$; nearest-neighbor exchange amplitudes $J_1(\text{Fe--Fe}) = 0.01762\,\text{eV}$, $J_1(\text{Gd--Gd}) = 0.007864\,\text{eV}$, $J_1(\text{Fe--Gd}) = -0.006803\,\text{eV}$ (antiferromagnetic inter-sublattice coupling). (Radu \textit{et al.}'s value $J_\text{Fe--Fe}=2.835\times10^{-21}$~J\cite{Radu2011} converts to $0.01769$~eV; our $0.01762$~eV is $0.4\%$ lower; we retain it for consistency with all production runs. A paired test (same alloy configurations and seeds for both values, $n=40$ per cell, $T=0$ start, judged at $t_\mathrm{end}$) at the three boundary cells most sensitive to it ($T_e^0=1100$~K, $d=5$; 1400~K, $d=5$ and 5.5) gives $P=0.600/0.625$, $0.325/0.475$ and $0.750/0.875$ for the production/Radu value: no cell changes side of $P=0.5$, so $d_c$ is unchanged, and the pooled difference $\Delta P=+0.10$ (95\% CI $-0.01$ to $+0.21$; exact McNemar $p=0.10$) is not significant; in single equilibrium runs ($\alpha=0.1$, $m_z$ averaged over 10--15~ps) the sublattice magnetizations differ by at most $3.1\times10^{-3}$ at 100--250~K, whereas at 300--500~K the single-run $m_z$ is dominated by collective tilting of the order parameter (it is not monotonic in $T$) and differs by 0.04 (300~K) to 0.16 (500~K), so this check does not resolve a difference there. This test predates the 300~K-start protocol and uses the $t_\mathrm{end}$ read-out, which Sec.~\ref{sec:phase} shows can mislead; it was not repeated.) $J_1$, $J_2$, $J_3$ (the literature amplitude and the re-derived radial-shape parameters, Sec.~\ref{sec:jr}) are held fixed in time and temperature throughout -- $J(r_{ij})$'s only variation is through the pair distance $r_{ij}$ itself, per \texttt{pair\_style spin/exchange}'s functional form (Sec.~\ref{sec:methods}); since the GdFeCo production lattice is frozen, $r_{ij}$ never changes during a run, so $J(r_{ij})$ is in practice numerically constant for every pair in these specific runs, with no explicit $T$-dependent term and no sign reversal; uniaxial easy-axis anisotropy $K = 5.0384\times10^{-5}\,\text{eV/atom}$; identical transverse damping $\alpha_t = 0.01$ for both species, the literature value used by Ostler \textit{et al.}\cite{Ostler2012} (Radu \textit{et al.} used $\alpha=0.05$\cite{Radu2011}; we report the sensitivity to this choice in Sec.~\ref{sec:results}). Each realization starts from antiferromagnetically aligned sublattices (Fe along $+z$), which are first equilibrated at the 300~K base temperature, for 5~ps with $\alpha=0.1$ and then 2~ps with the production $\alpha_t$ and new noise seeds; at the pulse start the sublattice magnetizations average $m_{z,\mathrm{Fe}}=+0.66$ and $m_{z,\mathrm{Gd}}=-0.49$ (1280 runs), both 0.89 of the equilibrium $|\mathbf m|$ of the thermostat test: the finite system's order parameter is tilted by a common angle of about $27^\circ$, which shrinks with size and, within cells, does not predict switching (post hoc, Supplementary S16). Where a field is applied (Sec.~\ref{sec:field}), it is switched on at the pulse start, so the preparation is the same as at zero field. Thermal fluctuations during the preparation leave a few runs tilted or reversed at the pulse start: $|m_{z,\mathrm{Fe}}|<0.3$ in 12 of the 1600 runs (8 of them with $m_{z,\mathrm{Fe}}<0$) of the zero-field 300~K-start studies, and in none of the 60 start states of the field study. Both read-outs below take the pulse-start sign as the reference. Excluding these 12 runs changes no reported $P$ by more than 0.05 (Supplementary S16); because no cell of 20 runs contains more than two of them, this describes how rare they are rather than being a test that could have failed. (The submitted version started the pulse directly from the ordered $T=0$ state; the same studies repeated from that state, with the same seeds, are compared in Supplementary S14.) The heat pulse is then modeled by a three-stage step profile of the electron grid---peak temperature $T_e^0$, then $T_e^0/2$, then the 300~K base temperature---whose stage durations are scaled by a dimensionless cooling-duration multiplier $d$, while the spin bath follows $T_e(t)$ through \texttt{fix langevin/spin/ttm}. This step-profile is an approximation to the continuous 2TM relaxation used by the source-term mode of \texttt{fix ttm}; we quantify its consequence directly by scanning $d$ (Sec.~\ref{sec:results}) and by replacing it with a self-consistent source-term pulse (Supplementary S11). Lattice dynamics are frozen for the GdFeCo production runs (ASD mode, as in the rigid-lattice atomistic models of Radu \textit{et al.} and Ostler \textit{et al.}); no strain-dependent exchange is exercised in these runs. No external field is applied in the production runs, following Ostler \textit{et al.}'s zero-field protocol\cite{Ostler2012}; we separately apply 0.5~T (the magnitude of Radu \textit{et al.}'s bias field) and 10~T (the smallest opposing field in Ostler \textit{et al.}'s simulations) (Sec.~\ref{sec:field}).
```

Replacement (main_short.tex line 111):

```latex
Following the amorphous-GdFeCo modeling literature\cite{Ostler2012,Ostler2011}, we represent $Gd_{25}(FeCo)_{75}$ as a random binary alloy on an fcc lattice with $a = 3.6\,\text{\AA}$ (Fe and Co merged into one effective transition-metal species, denoted Fe); the production system is $N = 8788$ atoms (2197 Gd, 6591 Fe), with an independent random alloy configuration for every realization (verified against the random-occupancy prediction in Supplementary S4). All magnetic parameters are literature values (Table~\ref{tab:params}), taken from Ostler \textit{et al.}\cite{Ostler2011,Ostler2012} except that both species share one gyromagnetic ratio (they set $\gamma_\mathrm{Fe}=1.05\gamma_\mathrm{Gd}$\cite{Ostler2012}), and consistent with Radu \textit{et al.}\cite{Radu2011}: $\mu_{Fe} = 1.92\,\mu_B$, $\mu_{Gd} = 7.63\,\mu_B$; $J_1(\text{Fe--Fe}) = 0.01762\,\text{eV}$, $J_1(\text{Gd--Gd}) = 0.007864\,\text{eV}$, $J_1(\text{Fe--Gd}) = -0.006803\,\text{eV}$ (antiferromagnetic); $K = 5.0384\times10^{-5}\,\text{eV/atom}$; identical damping $\alpha_t = 0.01$ for both species, the value used by Ostler \textit{et al.}\cite{Ostler2012} (Radu \textit{et al.} used $\alpha=0.05$\cite{Radu2011}; sensitivity in Sec.~\ref{sec:sens}). (Radu \textit{et al.}'s $J_\text{Fe--Fe}$ converts to $0.01769$~eV; ours is $0.4\%$ lower. A paired test at the three boundary cells most sensitive to it ($n=40$ per cell, $T=0$ start, judged at $t_\mathrm{end}$) moves no cell across $P=0.5$, so $d_c$ is unchanged (pooled $\Delta P=+0.10$, 95\% CI $-0.01$ to $+0.21$; exact McNemar $p=0.10$); this test predates the 300~K-start protocol and was not repeated.) $J_1$, $J_2$, $J_3$ (Sec.~\ref{sec:jr}) are fixed in time and temperature; since the GdFeCo lattice is frozen, $J(r_{ij})$ is constant for every pair, with no $T$-dependent term and no sign reversal. Each realization starts from antiferromagnetically aligned sublattices (Fe along $+z$) equilibrated at the 300~K base temperature, for 5~ps with $\alpha=0.1$ and then 2~ps with the production $\alpha_t$ and new noise seeds; at the pulse start the sublattice magnetizations average $m_{z,\mathrm{Fe}}=+0.66$ and $m_{z,\mathrm{Gd}}=-0.49$ (1280 runs), the finite system's order parameter being tilted by about $27^\circ$ (Supplementary S16). Both read-outs below take the pulse-start sign as the reference; excluding the 12 of the 1600 zero-field runs with $|m_{z,\mathrm{Fe}}|<0.3$ at the pulse start changes no reported $P$ by more than 0.05 (Supplementary S16). The heat pulse is a three-stage step profile of the electron grid---$T_e^0$, then $T_e^0/2$, then the 300~K base temperature---whose stage durations are scaled by a cooling-duration multiplier $d$. We test this approximation to the continuous 2TM relaxation by scanning $d$ and by a self-consistent source-term pulse (Supplementary S11). Lattice dynamics are frozen for the GdFeCo production runs (ASD mode, as in the rigid-lattice models of Radu \textit{et al.} and Ostler \textit{et al.}), so no strain-dependent exchange is exercised. No external field is applied in the production runs, following Ostler \textit{et al.}'s zero-field protocol\cite{Ostler2012}; fields of 0.5 and 10~T, switched on at the pulse start, are studied in Sec.~\ref{sec:field}.
```

Notes: Condensed (746 -> 373 texcount words). Dropped: "(Python's random.sample, an unbiased sample-without-replacement over lattice sites)" (Supplementary S4); "nearest-neighbor exchange amplitudes", "inter-sublattice coupling", "uniaxial easy-axis", "transverse"; the $J_1$ paired-test per-cell values ($P=0.600/0.625$, $0.325/0.475$, $0.750/0.875$ at 1100 K, $d=5$; 1400 K, $d=5$ and 5.5) and the single-equilibrium-run comparison ("differ by at most $3.1\times10^{-3}$ at 100--250 K ... differs by 0.04 (300 K) to 0.16 (500 K), so this check does not resolve a difference there") -- NOT in the Supplementary; dropped (restore from here if needed); the conclusion (no cell changes side, $d_c$ unchanged, pooled $\Delta P$, CI, McNemar $p$, predates the 300 K protocol, not repeated) is kept. Condensed the explanation that $J(r_{ij})$ varies only through $r_{ij}$. Dropped "both 0.89 of the equilibrium $|\mathbf m|$ of the thermostat test" and "which shrinks with size and, within cells, does not predict switching (post hoc" (Supplementary S16); "Where a field is applied ... the preparation is the same as at zero field" (Sec. 3.6 states the field is switched on at the pulse start); "(8 of them with $m_{z,\mathrm{Fe}}<0$)", "and in none of the 60 start states of the field study" (Supplementary S16/S17), and "because no cell of 20 runs contains more than two of them, this describes how rare they are rather than being a test that could have failed" (not in the SI; dropped); "(The submitted version started the pulse directly from the ordered $T=0$ state ...)" (stated in Secs. 3.2, 3.3; Supplementary S14); "while the spin bath follows $T_e(t)$ through fix langevin/spin/ttm" (Sec. 2.2); the step-profile approximation sentence condensed; the descriptions of the 0.5 T and 10 T field magnitudes (Sec. 3.6 and Fig. 10 caption).

## 2.5 Radial exchange function

### main.tex line 117

Original:

```latex
\texttt{pair\_style spin/exchange} represents $J(r)$ by the three-parameter function $J(r) = 4J_1 x(1 - J_2 x)e^{-x}$, $x=(r/J_3)^2$, whose published parameterizations are fitted for \textit{bcc} lattices. Reusing the bcc-Fe example parameterization on our fcc lattice silently delivers only $\sim66\%$ of the nominal $J_1$ at the fcc nearest-neighbor distance $r_1=a/\sqrt2=2.546\,\text{\AA}$, because the function's maximum does not coincide with $r_1$.
```

Replacement: unchanged.

Notes: No change.

### main.tex line 119

Original:

```latex
Published $(J_2, J_3)$ sets are fitted to bcc metals; on any other geometry the nominal $J_1$ is \textit{not} the effective nearest-neighbor coupling. We re-derive $(J_2,J_3)$ for an arbitrary lattice with nearest-neighbor distance $r_1$ by: (1) imposing $dJ/dx=0$ at $x_1=(r_1/J_3)^2$, giving $J_2=(x_1-1)/(x_1(x_1-2))$; (2) imposing $J(x_1)=J_1$ so that $J(r_1)=J_1$ exactly; (3) solving (1)--(2) simultaneously for $(x_1,J_2)$, then setting $J_3=r_1/\sqrt{x_1}$. For fcc with $a=3.6\,\text{\AA}$ ($r_1=2.5456\,\text{\AA}$), this gives $x_1=0.6458$, $J_2=0.4050$, $J_3=3.1677\,\text{\AA}$; the cutoff (3.4~\AA) is chosen between the first and second neighbor shells to restrict coupling to nearest neighbors. Placing the extremum at $r_1$ additionally makes $J(r)$ locally flat there, minimizing the spurious dependence of the effective coupling on thermal or mechanical bond-length fluctuations.
```

Replacement (main_short.tex line 117):

```latex
We therefore re-derive $(J_2,J_3)$ for an arbitrary lattice with nearest-neighbor distance $r_1$ by: (1) imposing $dJ/dx=0$ at $x_1=(r_1/J_3)^2$, giving $J_2=(x_1-1)/(x_1(x_1-2))$; (2) imposing $J(x_1)=J_1$ so that $J(r_1)=J_1$ exactly; (3) solving (1)--(2) simultaneously for $(x_1,J_2)$, then setting $J_3=r_1/\sqrt{x_1}$. For fcc with $a=3.6\,\text{\AA}$ ($r_1=2.5456\,\text{\AA}$), this gives $x_1=0.6458$, $J_2=0.4050$, $J_3=3.1677\,\text{\AA}$; the cutoff (3.4~\AA) lies between the first and second neighbor shells. Placing the extremum at $r_1$ also makes $J(r)$ locally flat there, minimizing the dependence of the effective coupling on bond-length fluctuations.
```

Notes: Dropped the first sentence ("Published $(J_2, J_3)$ sets are fitted to bcc metals; on any other geometry the nominal $J_1$ is not the effective nearest-neighbor coupling", repeating the previous paragraph); "is chosen ... to restrict coupling to nearest neighbors" -> "lies between"; "spurious", "thermal or mechanical".

## 2.6 Computational strategy

### main.tex line 123

Original:

```latex
The statistical results below (phase diagrams, composition\slash sensitivity\slash convergence scans) require thousands of independent replicas of a modest-sized system ($N=8788$ atoms). We parallelize \textit{across} replicas---independent LAMMPS processes launched concurrently, one system-realization per process---rather than \textit{within} a single replica via MPI domain decomposition or OpenMP threading. At this system size the per-rank atom count under MPI decomposition becomes small enough that communication and synchronization overhead exceeds the compute saved, so intra-replica parallelism scales poorly; task-level parallelism instead has zero inter-replica communication and scales linearly with the number of available cores, up to core count. Campaigns were distributed across three independent, cross-verified LAMMPS builds (a DGIST internal workstation, a second internal workstation, and the DGIST iREMB HPC cluster; identical source at a pinned commit, built independently on each machine); a single-seed run gave identical output on two of the machines (Supplementary S5). Runs on different machines are not bit-identical in general; pooling them rests on the statistical agreement of 1120 runs repeated on a different machine (Supplementary S6). The control runs of Supplementary S15 and S16 were made on the 12th-generation workstation, and the field study of Sec.~\ref{sec:field} on both workstations, all with the same pinned source.
```

Replacement (main_short.tex line 121):

```latex
The statistical results below require thousands of independent replicas of a modest-sized system ($N=8788$ atoms). We parallelize \textit{across} replicas, one realization per LAMMPS process, rather than \textit{within} a replica by MPI domain decomposition or OpenMP threading, whose communication and synchronization overhead exceeds the compute saved at this size; task-level parallelism has no inter-replica communication and scales linearly up to the core count. Campaigns were distributed across three independently built LAMMPS installations with identical source at a pinned commit (two DGIST internal workstations and the DGIST iREMB HPC cluster); a single-seed run gave identical output on two of the machines (Supplementary S5). Runs on different machines are not bit-identical in general; pooling them rests on the statistical agreement of 1120 runs repeated on a different machine (Supplementary S6).
```

Notes: Condensed. Dropped "(phase diagrams, composition/sensitivity/convergence scans)", "independent LAMMPS processes launched concurrently", "the per-rank atom count under MPI decomposition becomes small enough that", "so intra-replica parallelism scales poorly"; machine description condensed; dropped "The control runs of Supplementary S15 and S16 were made on the 12th-generation workstation, and the field study of Sec. 3.6 on both workstations, all with the same pinned source" (machine provenance stated in the SI).

## 2.7 Statistical procedure

### main.tex line 127

Original:

```latex
Every GdFeCo run continues for 20~ps after the pulse start. A realization counts as switched if both sublattice $m_z$, averaged over the last 2~ps, have the sign opposite to their values at the pulse start, with no sign change of $m_{z,\mathrm{Fe}}$ within that window (sign criterion; primary read-out). We also report the criterion of the submitted version, applied at $t_\mathrm{end}=0.8d$~ps, 0.4$d$~ps after the return to 300~K: both sublattice $m_z$ reversed with $|m_z|>0.2$ (\texttt{classify\_switching} in \texttt{gdfeco\_switching.py}). The 300~K-start studies, their read-outs and the rules for what the text states afterwards were recorded before the runs (\texttt{paper/revision/longtail/EQ\_PLAN\_2026-12-19.md} in the repository). Each condition is repeated over $n$ independent realizations (random alloy configuration and independent thermal-noise seed); probabilities are reported with Wilson 95\% confidence intervals. As a pulse-free background, 40 runs with the same preparation and with the electron temperature held at 300~K for the whole 20~ps were judged in the same way (Supplementary S16; plan recorded before the runs, \texttt{CTRL\_PLAN\_2026-12-21.md}): none meets the sign criterion (0/40; Wilson upper bound 0.09), and none meets the $t_\mathrm{end}$ criterion at $0.8d$~ps for any $d=1$--8. The zero-field pulse-free arm of the field study (Sec.~\ref{sec:field}), run later with other seeds, has 2 of 20 runs meeting the sign criterion (Fisher $p=0.11$ against 0/40); pooled, the zero-field pulse-free rate is 2/60 = 0.03 [0.01, 0.11]. Unless stated otherwise, every run below uses this same production configuration and statistical convention (summarized for reference in Supplementary S0). Where we state that a plan or decision rule was recorded before the runs, the evidence is that it was committed to the repository before the corresponding results; the run ledgers carry no start times.
```

Replacement (main_short.tex line 125):

```latex
Every GdFeCo run continues for 20~ps after the pulse start. A realization counts as switched if both sublattice $m_z$, averaged over the last 2~ps, have the sign opposite to their values at the pulse start, with no sign change of $m_{z,\mathrm{Fe}}$ within that window (sign criterion; primary read-out). We also report the criterion of the submitted version, applied at $t_\mathrm{end}=0.8d$~ps, 0.4$d$~ps after the return to 300~K: both sublattice $m_z$ reversed with $|m_z|>0.2$. The 300~K-start studies, their read-outs and the rules for what the text states were recorded before the runs (\texttt{paper/revision/longtail/EQ\_PLAN\_2026-12-19.md} in the repository; here and below, the evidence is that a plan was committed before the corresponding results, since the run ledgers carry no start times). Each condition is repeated over $n$ independent realizations (random alloy configuration and thermal-noise seed); probabilities are reported with Wilson 95\% confidence intervals. As a pulse-free background, 40 runs with the same preparation and $T_e$ held at 300~K for 20~ps give 0/40 by the sign criterion (Wilson upper bound 0.09) and none by the $t_\mathrm{end}$ criterion for any $d=1$--8; the later zero-field pulse-free arm of the field study (Sec.~\ref{sec:field}), with other seeds, has 2 of 20, and the pooled zero-field pulse-free rate is 2/60 = 0.03 [0.01, 0.11] (Supplementary S16). The production configuration and conventions are summarized in Supplementary S0.
```

Notes: Condensed. Dropped "(classify_switching in gdfeco_switching.py)" and the control-plan file name "CTRL_PLAN_2026-12-21.md" (Supplementary S16); "afterwards"; "(Fisher $p=0.11$ against 0/40)" for the 2/20 pulse-free field arm (Supplementary S16/S17); "Unless stated otherwise, every run below uses this same production configuration and statistical convention" condensed to the S0 pointer. The pre-registration evidence caveat ("committed ... before the corresponding results; the run ledgers carry no start times") is kept, moved into the parenthesis after the EQ plan.

## 3.1 Single-species validation

### main.tex line 133

Original:

```latex
We first validate the framework on single-species systems, independent of the GdFeCo two-sublattice physics, following the natural validation hierarchy of increasing complexity. As an independent precession benchmark distinct from the GdFeCo exchange parameterization, single-spin precession under uniaxial anisotropy and a small exchange-coupled 128-spin bcc-Fe block (bcc lattice, $a=2.8665\,\text{\AA}$, Tranchida-2018 SPIN-example exchange parameterization, magnetization initialized $20^\circ$ from the easy axis) propagated for 1~ns under weak damping ($\alpha=0.01$) reproduce the analytic precession frequency of the code's own equation of motion, $\omega=(2K/\hbar)\cos\theta$ (the physical Kittel frequency carries a further factor $g/\mu$, Sec.~\ref{sec:moment}), and LLG damping-envelope decay rate to relative error $<10^{-2}$ over $\sim$25 precession periods (Fig.~\ref{fig:single_fe}c,d), confirming that the corrected integrator preserves accurate long-timescale precessional dynamics. A separate bcc-Fe $\langle|m|\rangle$ vs.\ temperature scan, using the validated LAMMPS SPIN example exchange parameterization\cite{Tranchida2018}, reproduces the expected Curie-shaped ferromagnetic-to-paramagnetic transition, with the well-documented classical-Heisenberg underestimate of the absolute $T_C$ relative to experiment for this parameterization (Supplementary S9).
```

Replacement (main_short.tex line 131):

```latex
We first validate the framework on single-species systems. Single-spin precession under uniaxial anisotropy and a 128-spin bcc-Fe block ($a=2.8665\,\text{\AA}$, Tranchida-2018 SPIN-example exchange parameterization, magnetization initialized $20^\circ$ from the easy axis, $\alpha=0.01$, 1~ns) reproduce the analytic precession frequency of the code's own equation of motion, $\omega=(2K/\hbar)\cos\theta$ (the physical Kittel frequency carries a further factor $g/\mu$, Sec.~\ref{sec:moment}), and the LLG damping-envelope decay rate to relative error $<10^{-2}$ over $\sim$25 precession periods (Fig.~\ref{fig:single_fe}c,d). A bcc-Fe $\langle|m|\rangle$ vs.\ temperature scan with the same parameterization\cite{Tranchida2018} reproduces the Curie-shaped transition, with the well-documented classical-Heisenberg underestimate of $T_C$ (Supplementary S9).
```

Notes: Condensed. Dropped "independent of the GdFeCo two-sublattice physics, following the natural validation hierarchy of increasing complexity", "As an independent precession benchmark distinct from the GdFeCo exchange parameterization", "small exchange-coupled", "propagated for", "weak damping", "confirming that the corrected integrator preserves accurate long-timescale precessional dynamics", "validated LAMMPS SPIN example", "ferromagnetic-to-paramagnetic", "absolute ... relative to experiment for this parameterization".

### main.tex line 135

Original:

```latex
The three-temperature coupling itself is verified directly, by tracking $T_e$, $T_\mathrm{lattice}$, and $T_\mathrm{spin}$ (via \texttt{compute spin}'s spin-temperature field) simultaneously in one live-lattice bcc-Fe simulation, following an instantaneously thermalized $T_e^0=1500$~K electron grid left to freely cool with no further source term (a schematic of the coupling architecture is given in Supplementary S7). \texttt{fix ttm}'s syntax is \texttt{seed $C_e$ $\rho_e$ $\kappa_e$ $\gamma_p$ $\gamma_s$ $v_0$ ...}, where $C_e$ is the electronic specific heat and $\gamma_p$ (a friction coefficient, mass/time units) is the electron--phonon coupling knob. An initial illustrative run ($C_e=2.2\times10^{-5}$, $\gamma_p=1.0$, $N=432$, both LAMMPS metal units) used an untuned $\gamma_p$, giving an unphysically slow lattice equilibration ($>$20~ps) and a visibly noisy $T_\mathrm{spin}$ estimator. We corrected both: $\gamma_p$ was tuned by an explicit scan ($\gamma_p=5,10,20,50,100,200$, Fig.~\ref{fig:gscan}) to bring the lattice equilibration time inside the accepted $\sim$2--3~ps window for Fe, and $N$ was increased from 432 to 2000 atoms to reduce the shot noise in the \texttt{compute spin} estimator. At $\gamma_p=20$, $N=2000$ (Fig.~\ref{fig:threetemp}), the lattice reaches 90\% of its equilibrium range at $t=3.0$~ps, and $T_e$, $T_\mathrm{lattice}$, $T_\mathrm{spin}$ converge to a common value ($\approx$830--850~K) by $\sim$5~ps -- a physically normal 3TM profile. $T_\mathrm{spin}$ separates from $T_e$ and begins tracking the lattice within the first few ps, consistent with the fast electron--spin coupling used ($\alpha_t=0.05$ at this representative setting) relative to the (now correctly tuned) electron--phonon channel. Converting $\gamma_p$ to SI W/(m$^3\cdot$K) is not a direct unit conversion: \texttt{fix ttm} implements the electron--phonon channel as a Langevin-type friction/random-force term on ion velocities (Duffy \& Rutherford's formalism), not the textbook volumetric $G(T_e-T_l)$ source term, so we report $\gamma_p$ in its native LAMMPS metal units here rather than give a possibly misleading SI number.
```

Replacement (main_short.tex line 133):

```latex
The three-temperature coupling is verified directly by tracking $T_e$, $T_\mathrm{lattice}$ and $T_\mathrm{spin}$ (via \texttt{compute spin}) in one live-lattice bcc-Fe simulation after an instantaneously thermalized $T_e^0=1500$~K electron grid is left to cool freely. An initial run with an untuned electron--phonon friction coefficient ($\gamma_p=1.0$, $N=432$, LAMMPS metal units) gave an unphysically slow lattice equilibration ($>$20~ps) and a noisy $T_\mathrm{spin}$ estimator. We therefore tuned $\gamma_p$ by a scan ($\gamma_p=5,10,20,50,100,200$, Fig.~\ref{fig:gscan}) to bring the lattice equilibration time inside the accepted $\sim$2--3~ps window for Fe, and increased $N$ from 432 to 2000. At $\gamma_p=20$, $N=2000$ (Fig.~\ref{fig:threetemp}), the lattice reaches 90\% of its equilibrium range at $t=3.0$~ps, and the three temperatures converge to $\approx$830--850~K by $\sim$5~ps. Because \texttt{fix ttm} implements the electron--phonon channel as a Langevin-type friction on ion velocities, not as a volumetric $G(T_e-T_l)$ term, we give $\gamma_p$ in its native units rather than an SI value.
```

Notes: Condensed. Dropped "(a schematic of the coupling architecture is given in Supplementary S7)" (S7 pointer is in Sec. 2.2); the fix ttm syntax "seed $C_e$ $\rho_e$ $\kappa_e$ $\gamma_p$ $\gamma_s$ $v_0$ ..." with the definitions of $C_e$ and $\gamma_p$, and "$C_e=2.2\times10^{-5}$" of the initial run (dropped); "We corrected both"; "to reduce the shot noise in the compute spin estimator"; "-- a physically normal 3TM profile"; the sentence "$T_\mathrm{spin}$ separates from $T_e$ and begins tracking the lattice within the first few ps, consistent with the fast electron--spin coupling used ($\alpha_t=0.05$ at this representative setting) relative to the (now correctly tuned) electron--phonon channel" (dropped; visible in Fig. 2); "(Duffy \& Rutherford's formalism)" and "possibly misleading SI number" condensed.

## 3.1 (Fig. 2 caption)

### main.tex line 140

Original:

```latex
\caption{Three-temperature benchmark, bcc Fe, $N=2000$, tuned electron--phonon coupling $\gamma_p=20$ (LAMMPS metal units), after an instantaneous $T_e^0=1500$~K pulse with no further source term. Dashed line: lattice reaches 90\% of its equilibrium range at $t=3.0$~ps. All three temperatures converge to $\approx$830--850~K by $\sim$5~ps.}
```

Replacement (main_short.tex line 138):

```latex
\caption{Three-temperature benchmark, bcc Fe, $N=2000$, $\gamma_p=20$ (LAMMPS metal units), after an instantaneous $T_e^0=1500$~K pulse with no further source term. Dashed line: lattice reaches 90\% of its equilibrium range at $t=3.0$~ps. All three temperatures converge to $\approx$830--850~K by $\sim$5~ps.}
```

Notes: Dropped "tuned electron--phonon coupling".

## 3.1 Single-species validation

### main.tex line 151

Original:

```latex
To directly address whether the framework reproduces the \textit{qualitative sequence} expected of a real ferromagnet after a laser pulse---not as three disconnected benchmarks, but as one continuous trajectory---we simulate a single-species Fe block (864 atoms, fcc, literature exchange, $\alpha_t=0.01$) through a single simulation spanning a laser-like electron-temperature pulse ($T_e^0=1500\,\text{K}\to750\,\text{K}\to300\,\text{K}$) followed by 0.8~ns of free evolution at the 300~K base temperature (Fig.~\ref{fig:single_fe}). The trajectory shows, in sequence: (i) sub-picosecond collapse of $m_z$ during the pulse (ultrafast demagnetization); (ii) recovery of $m_z$ on a picosecond timescale as the electron bath recools (remagnetization); and (iii) a long-timescale precessional tail once the system re-equilibrates near the base temperature, consistent with the independently validated ns-precession benchmark above. This continuous single-species trajectory is the natural prerequisite check before the two-sublattice GdFeCo problem, and it passes.
```

Replacement (main_short.tex line 149):

```latex
As one continuous trajectory, a single-species Fe block (864 atoms, fcc, literature exchange, $\alpha_t=0.01$) is driven by a laser-like pulse ($T_e^0=1500\,\text{K}\to750\,\text{K}\to300\,\text{K}$) and followed for 0.8~ns at 300~K (Fig.~\ref{fig:single_fe}a,b). It shows, in sequence, sub-picosecond collapse of $m_z$ during the pulse, recovery on a picosecond timescale as the bath recools, and a long-timescale tail at the base temperature. The run ends at $|m|\approx0.896$, the finite-temperature (300~K) equilibrium value of the order parameter rather than the $T=0$ saturation, while $m_z\approx0.067$ is an instantaneous snapshot of a moment that keeps fluctuating at finite temperature.
```

Notes: Merged with the original paragraph after Fig. 4 (trajectory end state). Dropped "To directly address whether the framework reproduces the qualitative sequence expected of a real ferromagnet after a laser pulse---not as three disconnected benchmarks, but as one continuous trajectory", the item labels (i)-(iii), "(ultrafast demagnetization)", "(remagnetization)", "consistent with the independently validated ns-precession benchmark above", and "This continuous single-species trajectory is the natural prerequisite check before the two-sublattice GdFeCo problem, and it passes." NOTE: original item (iii) called the tail "a long-timescale precessional tail", while the Fig. 4 caption calls it thermal fluctuation, "not a coherent precession signal"; the condensed text says "a long-timescale tail at the base temperature" and keeps the caption wording.

### main.tex line 153

Original:

```latex
Separately, as a qualitative demonstration of the lattice-strain capability that distinguishes SLD from rigid-lattice ASD, a compressive longitudinal-acoustic strain pulse launched by impulsively heating one free surface of a bcc-Fe slab (EAM, microcanonical, lattice only) travels through the slab at $\approx$49~\AA/ps, of the order of the Fe longitudinal sound velocity (5.9~km/s), with total energy conserved to $1.2\times10^{-6}$ relative over 4~ps (Supplementary S8). This demonstration does not involve the spin subsystem or \texttt{fix ttm}; the coupled electron--lattice--spin response to a live lattice is the subject of the three-temperature benchmark above and of the controlled test below.
```

Replacement (main_short.tex line 151):

```latex
As a qualitative demonstration of the lattice-strain capability, a compressive longitudinal-acoustic strain pulse launched by impulsively heating one free surface of a bcc-Fe slab (EAM, microcanonical, lattice only) travels at $\approx$49~\AA/ps, of the order of the Fe longitudinal sound velocity (5.9~km/s), with total energy conserved to $1.2\times10^{-6}$ relative over 4~ps (Supplementary S8); this demonstration does not involve the spins.
```

Notes: Dropped "Separately", "that distinguishes SLD from rigid-lattice ASD", "through the slab", "or fix ttm; the coupled electron--lattice--spin response to a live lattice is the subject of the three-temperature benchmark above and of the controlled test below" (condensed to "does not involve the spins").

## 3.1 Single-species validation (Fe-slab test)

### main.tex line 155

Original:

```latex
To ask which ingredients of the full model actually change the laser-induced demagnetization, we ran a controlled test in which they can be switched off one at a time (Supplementary S10, Table S1, Fig.~S9). A 28.7~nm bcc-Fe slab (7200 atoms, EAM plus Tranchida $J(r)$) is heated by a 0.1~ps pulse absorbed through the source term of \texttt{fix ttm/mod} with a 10~nm absorption depth (nominal absorbed fluence 1~mJ/cm$^2$), and the spin bath reads the local $T_e(x,t)$ through \texttt{fix langevin/spin/ttm}. Four arms, eight realizations each, differ in one ingredient: a live lattice with the distance-dependent $J(r)$; a live lattice with $J$ made flat at the nearest-neighbor distance (same mean-field exchange), which removes the strain modulation of the exchange; a rigid lattice whose spin bath replays the recorded $T_e(x,t)$; and a rigid lattice replaying the depth average of the same $T_e$ (same electron energy). The first three arms thus all see a depth-resolved $T_e$, and each compared pair differs in one ingredient: the strain modulation of $J$ (first vs second arm), lattice motion (first vs third) and the spatial resolution of $T_e$ (third vs fourth). The decision rule (exact permutation test of the maximum ensemble-mean difference in $\langle|m|\rangle$, Bonferroni-corrected $p<0.025$ over two regions) was written into the analysis script before the runs (not independently timestamped; Supplementary S10). Neither the strain modulation of the exchange ($p=0.26$ and 0.29 for the whole slab and for the front region 0.9--6.6~nm below the irradiated surface) nor lattice motion as such ($p=0.27$, 0.83) changes $\langle|m|\rangle$ detectably: the observed difference needed for $p<0.05$ (the 95th percentile of the permutation null) was $\approx$0.010 (slab) and $\approx$0.035 (front), and a true difference of that size would be detected only about half the time. As post-hoc effect sizes, the minimum of $\langle|m|\rangle$ differs by $+0.007$ [0.001, 0.013] (slab) and $+0.023$ [$-0.005$, 0.051] (front) between the live arms with and without the strain modulation, and by $-0.001$ [$-0.006$, 0.004] and $+0.010$ [$-0.012$, 0.033] between the live and the rigid lattice (Welch 95\% intervals, eight runs per arm), i.e.\ by at most $\approx$5\% (slab) and $\approx$10\% (front) of the demagnetization depth. The small slab difference between the two live arms, whose interval just excludes zero, is not detected by the pre-registered test; it is of the size expected from their different static exchange models (Supplementary S10). Replacing the depth-resolved $T_e$ by its depth average, by contrast, changes the response strongly ($p=0.0002$, the smallest attainable value, in both regions): the front region demagnetizes to $\langle|m|\rangle\approx0.25$ under the local $T_e$ but only to $\approx0.56$ under the uniform one, and the slab-averaged demagnetization depth is 10\% larger (95\% interval 6--14\%, post hoc) although the deposited energy is the same. For this Fe slab at this fluence, therefore, the spatial resolution of the electron temperature matters far more than the motion of the lattice during the first 15~ps. The test is limited to one material, thickness and fluence, and the model contains no magnetostrictive anisotropy term (Supplementary S10).
```

Replacement (main_short.tex line 153):

```latex
To ask which ingredients of the full model change the laser-induced demagnetization, we switched them off one at a time (Supplementary S10, Table S1, Fig.~S9). A 28.7~nm bcc-Fe slab (7200 atoms, EAM plus Tranchida $J(r)$) is heated by a 0.1~ps pulse absorbed through the source term of \texttt{fix ttm/mod} (10~nm absorption depth, nominal absorbed fluence 1~mJ/cm$^2$), and the spin bath reads the local $T_e(x,t)$. Four arms of eight realizations each differ in one ingredient: live lattice with distance-dependent $J(r)$; live lattice with $J$ flat at the nearest-neighbor distance (no strain modulation of the exchange); rigid lattice replaying the recorded $T_e(x,t)$; rigid lattice replaying its depth average. Under the decision rule written into the analysis script before the runs (exact permutation test, Bonferroni-corrected $p<0.025$ over two regions), neither the strain modulation of the exchange ($p=0.26$ and 0.29 for the whole slab and for the front region 0.9--6.6~nm below the irradiated surface) nor lattice motion as such ($p=0.27$, 0.83) changes $\langle|m|\rangle$ detectably. As post-hoc effect sizes (Welch 95\% intervals), these ingredients change the minimum of $\langle|m|\rangle$ by at most $\approx$5\% (slab) and $\approx$10\% (front) of the demagnetization depth; the test's power and the small slab difference between the two live arms, of the size expected from their different static exchange models, are discussed in Supplementary S10. Replacing the depth-resolved $T_e$ by its depth average, by contrast, changes the response strongly ($p=0.0002$, the smallest attainable value, in both regions): the front region demagnetizes to $\langle|m|\rangle\approx0.25$ under the local $T_e$ but only to $\approx0.56$ under the uniform one, and the slab-averaged demagnetization depth is 10\% larger (95\% interval 6--14\%, post hoc) although the deposited energy is the same. For this Fe slab at this fluence, the spatial resolution of the electron temperature therefore matters far more than the motion of the lattice during the first 15~ps; the test is limited to one material, thickness and fluence, and the model contains no magnetostrictive anisotropy term.
```

Notes: Condensed. Dropped "actually", "through fix langevin/spin/ttm", "(same mean-field exchange)", "(same electron energy)", the sentence "The first three arms thus all see a depth-resolved $T_e$, and each compared pair differs in one ingredient: ... (third vs fourth)", "of the maximum ensemble-mean difference in $\langle|m|\rangle$", "(not independently timestamped; Supplementary S10)"; the power statement "the observed difference needed for $p<0.05$ (the 95th percentile of the permutation null) was $\approx$0.010 (slab) and $\approx$0.035 (front), and a true difference of that size would be detected only about half the time" (Supplementary S10; pointer kept); the four post-hoc effect sizes "$+0.007$ [0.001, 0.013] (slab) and $+0.023$ [$-0.005$, 0.051] (front) ... $-0.001$ [$-0.006$, 0.004] and $+0.010$ [$-0.012$, 0.033] ... (eight runs per arm)" (Supplementary S10; the summary "at most $\approx$5\% (slab) and $\approx$10\% (front)" is kept); "whose interval just excludes zero, is not detected by the pre-registered test" (Supplementary S10).

## 3.1 (Fig. 4 caption)

### main.tex line 160

Original:

```latex
\caption{(a,b) Single-species Fe, one continuous trajectory, anisotropy along $z$ only, no applied Zeeman field: sub-ps laser-induced demagnetization, ps-scale remagnetization (a, early-time detail), and the long-timescale ($\sim$0.8~ns) thermal-equilibrium tail (b), both showing $m_z$ and the total moment magnitude $|m|=\sqrt{m_x^2+m_y^2+m_z^2}$. With no transverse field or initial tilt, the long-timescale variation of $m_z$ here is finite-temperature (300~K) thermal fluctuation about the easy axis, not a coherent precession signal. (c,d) Independent long-timescale (1~ns) precession benchmark, distinct from the single-species trajectory of (a,b): 128-spin bcc-Fe block, weak damping ($\alpha=0.01$), initialized $20^\circ$ from the easy axis; measured precession frequency and damping-envelope decay rate agree with the analytic LLG/Kittel-mode reference to $<10^{-2}$ relative error over $\sim$25 periods (c, $m_x$ with analytic envelope; d, $m_z$ relaxation toward the easy axis).}
```

Replacement (main_short.tex line 158):

```latex
\caption{(a,b) Single-species Fe, one continuous trajectory, anisotropy along $z$ only, no applied field: sub-ps demagnetization and ps-scale remagnetization (a, early-time detail) and the $\sim$0.8~ns tail (b), showing $m_z$ and $|m|=\sqrt{m_x^2+m_y^2+m_z^2}$. With no transverse field or initial tilt, the long-timescale variation of $m_z$ is thermal (300~K) fluctuation about the easy axis, not a coherent precession signal. (c,d) Independent 1~ns precession benchmark: 128-spin bcc-Fe block, $\alpha=0.01$, initialized $20^\circ$ from the easy axis; precession frequency and damping-envelope decay rate agree with the analytic reference to $<10^{-2}$ relative error over $\sim$25 periods (c, $m_x$ with analytic envelope; d, $m_z$ relaxation toward the easy axis).}
```

Notes: Shortened: dropped "laser-induced", "the long-timescale ($\sim$0.8 ns) thermal-equilibrium tail" -> "the $\sim$0.8 ns tail", "total moment magnitude", "finite-temperature", "distinct from the single-species trajectory of (a,b)", "weak damping", "measured", "LLG/Kittel-mode".

## 3.1 Single-species validation (trajectory end state)

### main.tex line 164

Original:

```latex
The trajectory ends at $m_z\approx0.067$ and $|m|\approx0.896$, i.e., \textit{not} at the fully remagnetized $m_z=|m|=1$ of the $T=0$ ground state, and this is the physically correct outcome rather than an incomplete simulation. $|m|<1$ reflects the finite-temperature (300~K) equilibrium value of the order parameter under thermal fluctuations of the Langevin bath (a Curie--Weiss-like reduction from saturation, not a residual defect), while the small, noisy value of $m_z$ specifically is an instantaneous snapshot of the still-precessing moment's $z$-projection at the end of the plotted window---since the system continues to precess and thermally fluctuate indefinitely at finite temperature, $m_z$ itself is not expected to sit at any fixed value, only $|m|$ is.
```

Replacement: merged into the new paragraph at main_short.tex line 149 (quoted above).

Notes: Merged into the continuous-trajectory paragraph (two sentences). Dropped "and this is the physically correct outcome rather than an incomplete simulation", "(a Curie--Weiss-like reduction from saturation, not a residual defect)", "still-precessing", "at the end of the plotted window---since the system continues to precess and thermally fluctuate indefinitely at finite temperature, $m_z$ itself is not expected to sit at any fixed value, only $|m|$ is".

## 3.2 Sublattice dynamics

### main.tex line 168

Original:

```latex
At the representative GdFeCo condition used throughout this section ($T_e^0=1100$~K, cooling-duration multiplier $d=6$, literature $\alpha_t=0.01$, set-R parameters, $N=8788$, $n=20$, 300~K start), 17 of 20 realizations switch by the sign criterion ($P=0.85$ [0.64,0.95]) and 11 of 20 by the production criterion at $t_\mathrm{end}=4.8$~ps. Figure~\ref{fig:sublattice} shows a representative sublattice trajectory. Single-exponential fits to the initial collapse (0--0.5~ps, all 20 runs) give $\tau_{Fe}=0.51\pm0.05$~ps and $\tau_{Gd}=1.15\pm0.32$~ps (mean $\pm$ standard deviation), i.e., $\tau_{Gd}/\tau_{Fe}=2.26$ (bootstrap 95\% interval [2.10, 2.49]), smaller by a factor of 1.76 than the ratio $\mu_{Gd}/\mu_{Fe}=3.97$ of a pure $1/\mu$ scaling (the two need not match, since $\tau$ also depends on the local exchange field each sublattice experiences, which differs between species; the 0.5~ps fit window is also less than half of $\tau_{Gd}$, so $\tau_{Gd}$ is only approximate). In every switching run Fe reverses first: $m_{z,\mathrm{Fe}}$ first falls below $-0.02$ at a median 1.33~ps (range 1.07--1.71~ps) after the pulse start, the median falling in the $T_e^0/2$ stage (1.2--2.4~ps), and $m_{z,\mathrm{Gd}}$ first exceeds $+0.02$ at a median 3.10~ps (range 2.63--3.42~ps), after the return to 300~K. In between, both sublattices are nearly demagnetized and their $m_z$ share a sign: with both $|m_z|>0.02$, the definition we also use for the self-consistent pulse below, a same-sign interval occurs in all 17 switching runs (median total duration 1.03~ps). With so low a threshold this follows almost from the order of the reversals: the interval appears whenever $m_{z,\mathrm{Fe}}$ falls below $-0.02$ while $|m_{z,\mathrm{Gd}}|$ is still above 0.02, so its occurrence is not by itself evidence of a ferromagnetic-like state. The interval is shallow: during it, the smaller of the two $|m_z|$ reaches at most 0.04 (median over runs), and with a 0.05 threshold on both sublattices it is resolved in only 3 of the 17 runs. The same seeds started from the ordered $T=0$ state, as in the submitted version, give a deeper interval (0.05 threshold: 20 of 20 switching runs, median 1.10~ps; median depth 0.10; Supplementary S14). For comparison, the finite-size fluctuation of $m_z$ for a fully disordered sublattice is about $1/\sqrt{3N_s}$: 0.012 for Gd ($N_s=2197$) and 0.007 for Fe. The 0.02 threshold is therefore about $1.6\sigma$ for Gd and a depth of 0.04 about $3\sigma$, so from the 300~K start the same-sign interval is not resolved from these fluctuations; from the $T=0$ start (depth 0.10, about $8\sigma$) it is. The sequence---Fe, with its smaller moment and faster $1/\mu$-scaled response, reverses while Gd is still relaxing---is the one reported by Radu \textit{et al.}\cite{Radu2011}, and no external field is needed to produce it; in this model, however, from a 300~K start the two sublattices share a sign only while both are close to zero, not as the pronounced transient parallel alignment seen in the experiment. The comparison is qualitative: Radu \textit{et al.}, starting from 83~K, measured net sublattice moments of up to 25\% of the equilibrium value in that state and $\tau_\mathrm{Fe}=100$~fs with $\tau_\mathrm{Gd}/\tau_\mathrm{Fe}\approx4$\cite{Radu2011}, against a same-sign depth of 0.10 ($T=0$ start) or 0.04 (300~K start) in units of the saturation moment, $\tau_\mathrm{Fe}=0.51$~ps and a ratio of 2.26 here.
```

Replacement (main_short.tex line 164):

```latex
At the representative GdFeCo condition ($T_e^0=1100$~K, cooling-duration multiplier $d=6$, literature $\alpha_t=0.01$, set-R parameters, $N=8788$, $n=20$, 300~K start), 17 of 20 realizations switch by the sign criterion ($P=0.85$ [0.64,0.95]) and 11 of 20 by the production criterion at $t_\mathrm{end}=4.8$~ps (Fig.~\ref{fig:sublattice}). Single-exponential fits to the initial collapse (0--0.5~ps, all 20 runs) give $\tau_{Fe}=0.51\pm0.05$~ps and $\tau_{Gd}=1.15\pm0.32$~ps, i.e., $\tau_{Gd}/\tau_{Fe}=2.26$ (bootstrap 95\% interval [2.10, 2.49]), smaller than the ratio $\mu_{Gd}/\mu_{Fe}=3.97$ of a pure $1/\mu$ scaling, since $\tau$ also depends on the local exchange field of each sublattice (the fit window is also less than half of $\tau_{Gd}$, so $\tau_{Gd}$ is only approximate). In every switching run Fe reverses first: $m_{z,\mathrm{Fe}}$ first falls below $-0.02$ at a median 1.33~ps (range 1.07--1.71~ps), in the $T_e^0/2$ stage, and $m_{z,\mathrm{Gd}}$ first exceeds $+0.02$ at a median 3.10~ps (range 2.63--3.42~ps), after the return to 300~K. In between, both sublattices are nearly demagnetized and share a sign: with both $|m_z|>0.02$, a same-sign interval occurs in all 17 switching runs (median total duration 1.03~ps). With so low a threshold this follows almost from the order of the reversals, so its occurrence is not by itself evidence of a ferromagnetic-like state. The interval is shallow: the smaller of the two $|m_z|$ reaches at most 0.04 (median over runs), about $3\sigma$ of the finite-size fluctuation $1/\sqrt{3N_s}$ of a disordered Gd sublattice (0.012), and with a 0.05 threshold it is resolved in only 3 of the 17 runs; from the 300~K start it is therefore not resolved from these fluctuations. The same seeds started from the ordered $T=0$ state, as in the submitted version, give a deeper interval (0.05 threshold: 20 of 20 switching runs; median depth 0.10, about $8\sigma$; Supplementary S14). The sequence---Fe, with its smaller moment and faster $1/\mu$-scaled response, reverses while Gd is still relaxing---is the one reported by Radu \textit{et al.}\cite{Radu2011}, and no external field is needed to produce it; from a 300~K start, however, the two sublattices share a sign only while both are close to zero, not as the pronounced transient parallel alignment seen in the experiment. The comparison is qualitative: Radu \textit{et al.}, starting from 83~K, measured net sublattice moments of up to 25\% of the equilibrium value in that state and $\tau_\mathrm{Fe}=100$~fs with $\tau_\mathrm{Gd}/\tau_\mathrm{Fe}\approx4$\cite{Radu2011}.
```

Notes: Condensed. Dropped "used throughout this section", "Figure ... shows a representative sublattice trajectory", "(mean $\pm$ standard deviation)", "by a factor of 1.76", "which differs between species", "after the pulse start, the median falling in the $T_e^0/2$ stage (1.2--2.4 ps)" -> "in the $T_e^0/2$ stage", "the definition we also use for the self-consistent pulse below" (the same threshold is restated in Sec. 3.3), "the interval appears whenever $m_{z,\mathrm{Fe}}$ falls below $-0.02$ while $|m_{z,\mathrm{Gd}}|$ is still above 0.02"; "median 1.10 ps" for the $T=0$-start interval (Supplementary S14); "and 0.007 for Fe" and "The 0.02 threshold is therefore about $1.6\sigma$ for Gd" (dropped); "in this model"; the closing comparison "against a same-sign depth of 0.10 ($T=0$ start) or 0.04 (300 K start) in units of the saturation moment, $\tau_\mathrm{Fe}=0.51$ ps and a ratio of 2.26 here" (values stated earlier in the same paragraph).

## 3.2 (Fig. 5 caption)

### main.tex line 173

Original:

```latex
\caption{Representative sublattice trajectory at the headline condition (set R, $\alpha_t=0.01$, $T_e^0=1100$~K, $d=6$, 300~K start; realization 0, which switches by both criteria), (a) first 5~ps and (b) the whole run. The step profile holds $T_e^0$ for 1.2~ps and $T_e^0/2$ for a further 1.2~ps (dotted lines), then 300~K. Fe collapses and reverses first, Gd follows more slowly ($\tau_{Gd}/\tau_{Fe}=2.26$ [2.10, 2.49] over the 20 runs); between the two reversals both sublattices are nearly demagnetized. Shading: both sublattice $m_z$ share a sign with $|m_z|>0.02$ (0.76~ps in total, between 1.38 and 2.90~ps); in this run the two never share a sign with both $|m_z|>0.05$.}
```

Replacement (main_short.tex line 169):

```latex
\caption{Representative sublattice trajectory at the headline condition (set R, $\alpha_t=0.01$, $T_e^0=1100$~K, $d=6$, 300~K start; realization 0, which switches by both criteria), (a) first 5~ps and (b) the whole run. The step profile holds $T_e^0$ for 1.2~ps and $T_e^0/2$ for a further 1.2~ps (dotted lines), then 300~K. Fe collapses and reverses first, Gd follows more slowly. Shading: both sublattice $m_z$ share a sign with $|m_z|>0.02$ (0.76~ps in total, between 1.38 and 2.90~ps); in this run the two never share a sign with both $|m_z|>0.05$.}
```

Notes: Dropped "($\tau_{Gd}/\tau_{Fe}=2.26$ [2.10, 2.49] over the 20 runs); between the two reversals both sublattices are nearly demagnetized" (in text).

## 3.2 Sublattice dynamics (microscopic)

### main.tex line 177

Original:

```latex
Figure~\ref{fig:microscopic} resolves this pathway in real space with a per-atom rendering of the run shown in Fig.~\ref{fig:sublattice} (a re-run of that ledger run with a spin dump added, which reproduces its $m_z(t)$ exactly). At the pulse start the 300~K equilibrium state is already visibly disordered at the atomic scale ($m_{z,\mathrm{Fe}}=+0.71$, $m_{z,\mathrm{Gd}}=-0.52$; slightly more ordered than the ensemble mean, $+0.66$ and $-0.49$). At the end of the $T_e^0$ stage (1.2~ps; $-0.01$, $-0.09$) and at 2.2~ps ($-0.03$, $-0.04$) both sublattices are close to zero, and the snapshots show no ordered ferromagnetic-like arrangement; at 20~ps the net reversal ($-0.63$, $+0.46$) is established. The final frame looks qualitatively similar in local disorder to the initial one rather than re-ordering into a clean reversed antiferromagnetic lattice: switching in this thermally driven regime is a statistical, finite-temperature phenomenon (consistent with the $|m|<1$ equilibrium value discussed in Sec.~\ref{sec:single}), and the net reversal, like the brief same-sign interval, is only unambiguous in the sublattice-averaged $m_z(t)$ of Fig.~\ref{fig:sublattice}, not in any single-frame per-atom snapshot.
```

Replacement (main_short.tex line 173):

```latex
Figure~\ref{fig:microscopic} renders the run of Fig.~\ref{fig:sublattice} per atom (a re-run with a spin dump, which reproduces its $m_z(t)$ exactly). At 1.2 and 2.2~ps both sublattices are close to zero and show no ordered ferromagnetic-like arrangement; at 20~ps the net reversal is established, but the local disorder resembles that of the initial frame. Switching in this thermally driven regime is a statistical, finite-temperature phenomenon, unambiguous only in the sublattice-averaged $m_z(t)$.
```

Notes: Condensed. Dropped "resolves this pathway in real space", "ledger run", the start-state values "($m_{z,\mathrm{Fe}}=+0.71$, $m_{z,\mathrm{Gd}}=-0.52$; slightly more ordered than the ensemble mean, $+0.66$ and $-0.49$)" and the remark that the 300 K state is visibly disordered, the intermediate values "($-0.01$, $-0.09$)", "($-0.03$, $-0.04$)" and final "($-0.63$, $+0.46$)" (given in the panel titles of Fig. 6), "(consistent with the $|m|<1$ equilibrium value discussed in Sec. 3.1)", "like the brief same-sign interval", "not in any single-frame per-atom snapshot".

## 3.2 (Fig. 6 caption)

### main.tex line 182

Original:

```latex
\caption{Microscopic switching pathway of the run in Fig.~\ref{fig:sublattice} (set R, $\alpha_t=0.01$, $T_e^0=1100$~K, $d=6$, 300~K equilibrium start): per-atom spin orientation (OVITO \texttt{VectorVis}, central-region crop, thin $z$-slab), orange~=~Fe, purple~=~Gd, at $t=0$ (pulse start), 1.2~ps (end of the $T_e^0$ stage), 2.2~ps and 20~ps after the pulse onset. Panel titles give the whole-system sublattice $m_z$. Atom positions are static (lattice frozen, spin-only dynamics).}
```

Replacement (main_short.tex line 178):

```latex
\caption{Microscopic switching pathway of the run in Fig.~\ref{fig:sublattice}: per-atom spin orientation (OVITO \texttt{VectorVis}, central-region crop, thin $z$-slab), orange~=~Fe, purple~=~Gd, at $t=0$ (pulse start), 1.2~ps (end of the $T_e^0$ stage), 2.2~ps and 20~ps. Panel titles give the whole-system sublattice $m_z$. Atom positions are static (lattice frozen).}
```

Notes: Dropped the repeated condition list "(set R, ..., 300 K equilibrium start)", "after the pulse onset", "spin-only dynamics".

## 3.3 Phase diagram

### main.tex line 188

Original:

```latex
Figure~\ref{fig:phase_diagram}(a) shows an $8\times8$ phase diagram---the full literature peak-temperature range ($T_e^0=800$--2900~K) crossed with cooling-duration multiplier $d=1$--8---at the literature damping $\alpha_t=0.01$ (set R), $n=20$ per cell (1280 runs, each started from the 300~K equilibrium state). The step profile holds $T_e^0$ for $0.2d$~ps and $T_e^0/2$ for a further $0.2d$~ps, then returns to 300~K; every run lasts 20~ps after the pulse start and is judged by the sign criterion. $P=1.00$ (Wilson 95\% CI [0.84,1.00]) in 16 cells. The critical cooling-duration multiplier $d_c$ (where $P$ crosses 0.5, by linear interpolation between grid points; bootstrap 95\% intervals over realizations) decreases monotonically with $T_e^0$: 4.88 [4.53, 5.29] at 800~K, 2.38 [2.17, 2.47] at 1100~K, 1.50 [1.38, 1.62] at 1400~K, 1.23 [1.00, 1.41] at 1700~K, and $\leq1$, the smallest $d$ run, from 2000~K up (Supplementary Fig.~S11; non-increasing in 99.3\% of 2000 bootstrap resamples, against a pre-stated threshold of 95\%). At high $T_e^0$ switching decreases progressively with the dwell: from 2000~K up, $P\geq0.85$ for $d\leq3$, decreases from $d\approx4$--5, and is 0.40--0.70 at $d=7$--8 in all eight cells. At the other end, the weakest pulses (800~K, $d=1$--4; 1100~K, $d=1$--2; 1400~K, $d=1$) give $P=0.05$--0.20, against the pre-stated pulse-free background of 0/40 (95\% upper bound 0.09) or the pooled 2/60 (Sec.~\ref{sec:stat}). Against 0/40, Fisher's exact test gives $p=0.33$ for one switching run in 20, 0.11 for two, 0.033 for three (800~K, $d=3$ and 4) and 0.010 for four (1100~K, $d=2$); against 2/60 it gives 1.0, 0.26, 0.097 and 0.032. The cells with one or two switching runs are therefore not distinguished from the background, those with three only against 0/40, and the cell with four against both. These $p$ values are not corrected for testing seven cells; after a Holm correction over the seven, none is distinguished from either background (smallest adjusted $p=0.07$; Supplementary S16).
```

Replacement (main_short.tex line 184):

```latex
Figure~\ref{fig:phase_diagram}(a) shows an $8\times8$ phase diagram---$T_e^0=800$--2900~K crossed with $d=1$--8---at $\alpha_t=0.01$ (set R), $n=20$ per cell (1280 runs from the 300~K equilibrium state), judged by the sign criterion. The step profile holds $T_e^0$ for $0.2d$~ps and $T_e^0/2$ for a further $0.2d$~ps, then returns to 300~K. $P=1.00$ (Wilson 95\% CI [0.84,1.00]) in 16 cells. The critical cooling-duration multiplier $d_c$ (where $P$ crosses 0.5, by linear interpolation; bootstrap 95\% intervals) decreases monotonically with $T_e^0$: 4.88 [4.53, 5.29] at 800~K, 2.38 [2.17, 2.47] at 1100~K, 1.50 [1.38, 1.62] at 1400~K, 1.23 [1.00, 1.41] at 1700~K, and $\leq1$, the smallest $d$ run, from 2000~K up (Supplementary Fig.~S11; non-increasing in 99.3\% of 2000 bootstrap resamples, against a pre-stated threshold of 95\%). From 2000~K up, $P\geq0.85$ for $d\leq3$ but 0.40--0.70 at $d=7$--8: switching decreases with a long dwell. The weakest pulses (800~K, $d=1$--4; 1100~K, $d=1$--2; 1400~K, $d=1$) give $P=0.05$--0.20; after a Holm correction over these seven cells, none is distinguished from the pulse-free background of 0/40 or 2/60 (smallest adjusted $p=0.07$; Supplementary S16).
```

Notes: Condensed. Dropped "the full literature peak-temperature range"; "every run lasts 20 ps after the pulse start" (Sec. 2.7); "between grid points", "over realizations"; "decreases from $d\approx4$--5" and "in all eight cells"; the per-cell Fisher tests "Against 0/40, Fisher's exact test gives $p=0.33$ ... against 2/60 it gives 1.0, 0.26, 0.097 and 0.032. The cells with one or two switching runs are therefore not distinguished from the background, those with three only against 0/40, and the cell with four against both. These $p$ values are not corrected for testing seven cells;" (Supplementary S16); "(95\% upper bound 0.09)" and "(Sec. 2.7)". The Holm-corrected conclusion is kept.

## 3.3 Phase diagram (read-out time)

### main.tex line 190

Original:

```latex
The outcome depends on when switching is judged (Fig.~\ref{fig:phase_diagram}(b)). Judged at $t_\mathrm{end}=0.8d$~ps by the production criterion, the same runs give at most $P=0.95$ (800~K, $d=8$), $d_c=5.44$ [5.00, 5.83] at 800~K and 5.67 [4.78, 7.50] at 1100~K, and $P<0.5$ for every $d\leq8$ from 1400~K up, so that switching would appear to need a longer, not a shorter, cooling stage at higher $T_e^0$. Of the 959 runs that are switched at 20~ps, 807 do not meet the production criterion at $t_\mathrm{end}$, because the Gd sublattice has not yet recovered $|m_z|>0.2$ (Fig.~\ref{fig:sublattice}: Gd crosses zero about 3~ps after the pulse start at the headline condition); 2 runs switched at $t_\mathrm{end}$ have returned by 20~ps. The $t_\mathrm{end}$ read-out therefore measures how fast the reversal completes rather than whether it occurs.
```

Replacement (main_short.tex line 186):

```latex
The outcome depends on when switching is judged (Fig.~\ref{fig:phase_diagram}(b)). Judged at $t_\mathrm{end}=0.8d$~ps by the production criterion, the same runs give at most $P=0.95$, $d_c=5.44$ [5.00, 5.83] at 800~K and 5.67 [4.78, 7.50] at 1100~K, and $P<0.5$ for every $d\leq8$ from 1400~K up, so that switching would appear to need a longer, not a shorter, cooling stage at higher $T_e^0$. Of the 959 runs that are switched at 20~ps, 807 do not meet the production criterion at $t_\mathrm{end}$, because the Gd sublattice has not yet recovered $|m_z|>0.2$; 2 runs switched at $t_\mathrm{end}$ have returned by 20~ps. The $t_\mathrm{end}$ read-out therefore measures how fast the reversal completes rather than whether it occurs.
```

Notes: Dropped "(800 K, $d=8$)" location of the maximum and "(Fig. 5: Gd crosses zero about 3 ps after the pulse start at the headline condition)" (Sec. 3.2 gives the Gd crossing time).

## 3.3 Phase diagram (initial state)

### main.tex line 192

Original:

```latex
Compared with the ordered $T=0$ start of the submitted version (same seeds and step profiles, $d=2$--8, 1120 pairs; Supplementary S14), the 300~K start changes $P$ at 20~ps by $-0.054$ [$-0.081$, $-0.029$] overall (exact McNemar $p=10^{-4}$): it raises $P$ at 800~K ($+0.09$ [$+0.02$, $+0.17$], $p=0.03$), so that $d_c$ moves from 5.50 to 4.88, and lowers it at 1700--2600~K ($-0.09$ to $-0.15$ per $T_e^0$ row, $p\leq0.03$; at 2900~K, $-0.09$, $p=0.08$). Judged at $t_\mathrm{end}$ it lowers $P$ by 0.095 [0.071, 0.119]. In the submitted version, the $t_\mathrm{end}$ read-out from the $T=0$ start gave a non-monotonic $d_c(T_e^0)$ (grid values of the production runs: 7 at 800~K, 5 at 1100~K, 6 at 1400--1700~K, absent from 2000~K up; the interpolated values from the 1120 re-runs are 6.0, 4.8, 5.4, 5.8 and 7.0 at 800--2000~K, Supplementary Table~S6); from the 300~K start the $t_\mathrm{end}$ boundary instead rises with $T_e^0$, while the 20-ps boundary decreases monotonically from either start.
```

Replacement (main_short.tex line 188):

```latex
Compared with the ordered $T=0$ start of the submitted version (same seeds and step profiles, $d=2$--8, 1120 pairs; Supplementary S14), the 300~K start changes $P$ at 20~ps by $-0.054$ [$-0.081$, $-0.029$] overall (exact McNemar $p=10^{-4}$): it raises $P$ at 800~K, so that $d_c$ moves from 5.50 to 4.88, and lowers it at 1700--2600~K ($-0.09$ to $-0.15$ per $T_e^0$ row, $p\leq0.03$). In the submitted version, the $t_\mathrm{end}$ read-out from the $T=0$ start gave a non-monotonic $d_c(T_e^0)$ (Supplementary Table~S6); from the 300~K start the $t_\mathrm{end}$ boundary instead rises with $T_e^0$, while the 20-ps boundary decreases monotonically from either start.
```

Notes: Dropped "($+0.09$ [$+0.02$, $+0.17$], $p=0.03$)" at 800 K, "at 2900 K, $-0.09$, $p=0.08$", "Judged at $t_\mathrm{end}$ it lowers $P$ by 0.095 [0.071, 0.119]", and the $T=0$-start $t_\mathrm{end}$ boundary values "(grid values of the production runs: 7 at 800 K, 5 at 1100 K, 6 at 1400--1700 K, absent from 2000 K up; the interpolated values from the 1120 re-runs are 6.0, 4.8, 5.4, 5.8 and 7.0 at 800--2000 K" (Supplementary S14 / Table S6).

## 3.3 Phase diagram (self-consistent pulse)

### main.tex line 194

Original:

```latex
Because the step profile prescribes $T_e(t)$, we repeated the switching test with the electron temperature produced self-consistently by a laser source term and electron--phonon relaxation (\texttt{fix ttm/mod} with $C_e=\gamma_eT_e$, a moving model lattice, no heat sink; Supplementary S11). With a moving lattice, the production exchange cutoff of 3.4~\AA\ lets second-neighbour pairs interact intermittently (Supplementary S12), so these runs use a cutoff of 3.0~\AA, between the first and second shells; a first version with the 3.4~\AA\ cutoff and the same seeds is reported in Supplementary S11. Two literature parameter sets were used, since none is traceable to a measurement\cite{JakobsAtxitia2022}: $\gamma_e=600$ and 222~J\,m$^{-3}$\,K$^{-2}$, $G_{ep}=7\times10^{17}$ and $6.6\times10^{17}$~W\,m$^{-3}$\,K$^{-1}$. Absorbed energies were $3$--$8\times10^8$~J\,m$^{-3}$, with 8 realizations per cell (96 runs). Both features of the step-profile runs reappear. There is a threshold: with the first set, 1/8 runs reverse at $3\times10^8$~J\,m$^{-3}$ and 7/8 at $4\times10^8$, the same order as the $\approx5\times10^8$~J\,m$^{-3}$ estimated for experiment\cite{Jakobs2021}. There is a transient same-sign interval (both $|m_z|>0.02$, as defined above), in 69 of the 71 reversing runs; these runs, too, start from a 300~K equilibrium state. (Both outcomes meet the criterion we recorded before this repeat: $P\leq0.25$ at $3\times10^8$, $P\geq0.75$ at $4\times10^8$~J\,m$^{-3}$, and a same-sign interval in at least 75\% of reversing runs. That criterion was, however, set after the 3.4~\AA\ runs with the same seeds were known, so it carries little weight; and, as noted above, the interval also occurs in runs that end unreversed, Supplementary Table~S2.) Switching at high peak temperature is also consistent between the two descriptions: with the second set, 8 of 8 runs reverse at peak $T_e\approx2260$~K and 4 of 8 at 2450~K, where $T_e$ falls below 1000~K within 0.65--0.75~ps, and the step-profile runs judged at 20~ps likewise switch at $T_e^0\geq2000$~K when the dwell is short (Fig.~\ref{fig:phase_diagram}(a)). The reduction of switching seen in the step-profile runs at high $T_e^0$ is therefore tied to a long dwell at high temperature, not to the peak temperature itself.
```

Replacement (main_short.tex line 190):

```latex
Because the step profile prescribes $T_e(t)$, we repeated the switching test with the electron temperature produced self-consistently by a laser source term and electron--phonon relaxation (\texttt{fix ttm/mod} with $C_e=\gamma_eT_e$, a moving model lattice, no heat sink, 300~K start; Supplementary S11), with the exchange cutoff reduced to 3.0~\AA\ because with a moving lattice the production cutoff lets second-neighbour pairs interact intermittently (Supplementary S12). Two literature 2TM parameter sets were used, since none is traceable to a measurement\cite{JakobsAtxitia2022}, with absorbed energies $3$--$8\times10^8$~J\,m$^{-3}$ and 8 realizations per cell (96 runs). Both features of the step-profile runs reappear. There is a threshold: with the first set, 1/8 runs reverse at $3\times10^8$~J\,m$^{-3}$ and 7/8 at $4\times10^8$, the same order as the $\approx5\times10^8$~J\,m$^{-3}$ estimated for experiment\cite{Jakobs2021}. A same-sign interval (both $|m_z|>0.02$) occurs in 69 of the 71 reversing runs, although it also occurs in runs that end unreversed (Supplementary Table~S2), and the success criterion recorded for this repeat was set after earlier runs with the same seeds were known, so it carries little weight. With the second set, 8 of 8 runs reverse at peak $T_e\approx2260$~K and 4 of 8 at 2450~K, where $T_e$ falls below 1000~K within 0.65--0.75~ps; the step-profile runs likewise switch at $T_e^0\geq2000$~K when the dwell is short (Fig.~\ref{fig:phase_diagram}(a)). The reduction of switching at high $T_e^0$ in the step-profile runs is therefore tied to a long dwell at high temperature, not to the peak temperature itself.
```

Notes: Condensed. Dropped the 2TM parameter values "$\gamma_e=600$ and 222 J m$^{-3}$ K$^{-2}$, $G_{ep}=7\times10^{17}$ and $6.6\times10^{17}$ W m$^{-3}$ K$^{-1}$" (Supplementary S11); "a first version with the 3.4 A cutoff and the same seeds is reported in Supplementary S11"; "as defined above"; "these runs, too, start from a 300 K equilibrium state" (moved into the parenthesis); the recorded criterion values "$P\leq0.25$ at $3\times10^8$, $P\geq0.75$ at $4\times10^8$ J m$^{-3}$, and a same-sign interval in at least 75\% of reversing runs" (Supplementary S11); "Switching at high peak temperature is also consistent between the two descriptions" reworded; "judged at 20 ps".

## 3.3 (Fig. 7 caption)

### main.tex line 199

Original:

```latex
\caption{Switching-probability phase diagram, set R (literature) parameters, $\alpha_t=0.01$ (literature), 300~K start, $n=20$/cell (1280 runs). (a) Judged 20~ps after the pulse start by the sign of both sublattice $m_z$ averaged over the last 2~ps, with no sign change of $m_{z,\mathrm{Fe}}$ in that window. (b) The same runs judged at $t_\mathrm{end}=0.8d$~ps by both sublattice $m_z$ reversed with $|m_z|>0.2$. The corresponding diagrams from the $T=0$ start of the submitted version are in Supplementary S6 and S14.}
```

Replacement (main_short.tex line 195):

```latex
\caption{Switching-probability phase diagram, set R parameters, $\alpha_t=0.01$, 300~K start, $n=20$/cell (1280 runs). (a) Judged 20~ps after the pulse start by the sign criterion (both sublattice $m_z$ averaged over the last 2~ps, no sign change of $m_{z,\mathrm{Fe}}$ in that window). (b) The same runs judged at $t_\mathrm{end}=0.8d$~ps by both sublattice $m_z$ reversed with $|m_z|>0.2$. The corresponding diagrams from the $T=0$ start are in Supplementary S6 and S14.}
```

Notes: Dropped "(literature)" twice and "of the submitted version".

## 3.4 Composition dependence

### main.tex line 205

Original:

```latex
Sweeping the Gd fraction $x=0.18$--0.32 at the headline condition ($T_e^0=1100$~K, $d=6$, $n=20$/point, 300~K start, Fig.~\ref{fig:composition}) and judging switching 20~ps after the pulse start by the sign criterion, $P=0.80$--0.95 at every composition (0.85 [0.64,0.95] at $x=0.18$ and at $x=0.32$): switching persists over the whole scanned range, and no decline at either end is resolved. Judged at $t_\mathrm{end}=4.8$~ps, the same runs give $P$ between 0.05 ($x=0.18$) and 0.85 ($x=0.28$), lowest on the Gd-poor side; as for the phase diagram, this reflects how far the reversal has progressed at $t_\mathrm{end}$. From the $T=0$ start (same seeds), $P$ at 20~ps was 1.00 for $x=0.18$--0.28, 0.90 at 0.30 and 0.50 at 0.32 (Supplementary S13, S14): the Gd-rich decline seen there is not reproduced from the 300~K start. The magnetization-compensation composition of this parameterization is $x=\mu_{Fe}/(\mu_{Fe}+\mu_{Gd})\approx0.20$ at $T=0$; from the sublattice magnetizations of the 300~K equilibrium state at the pulse start it is $x=0.255$. The two species share one gyromagnetic ratio in this model, so magnetization and angular-momentum compensation coincide; in Ostler \textit{et al.}'s model ($\gamma_\mathrm{Fe}=1.05\gamma_\mathrm{Gd}$) they differ slightly\cite{Ostler2012}. The switching window contains both compositions and extends beyond them on both sides; the grid reaches neither edge of the window. Experimentally, single-pulse AOS occurs only in a limited composition range\cite{Ostler2012,Ostler2011}; within $x=0.18$--0.32, at the one condition scanned, the model does not reproduce such a limit, and it does not establish the width of the window. An earlier version of this scan, judged only at $t_\mathrm{end}$, is compared in Supplementary S13.
```

Replacement (main_short.tex line 201):

```latex
Sweeping the Gd fraction $x=0.18$--0.32 at the headline condition ($T_e^0=1100$~K, $d=6$, $n=20$/point, 300~K start, Fig.~\ref{fig:composition}), the sign criterion at 20~ps gives $P=0.80$--0.95 at every composition: no decline at either end is resolved. Judged at $t_\mathrm{end}=4.8$~ps, the same runs give $P$ between 0.05 ($x=0.18$) and 0.85 ($x=0.28$), which reflects how far the reversal has progressed. From the $T=0$ start (same seeds), $P$ at 20~ps fell to 0.50 at $x=0.32$ (Supplementary S13, S14); this Gd-rich decline is not reproduced from the 300~K start. The compensation composition of this parameterization is $x=\mu_{Fe}/(\mu_{Fe}+\mu_{Gd})\approx0.20$ at $T=0$ and $x=0.255$ from the sublattice magnetizations at the pulse start (with one gyromagnetic ratio, magnetization and angular-momentum compensation coincide; in Ostler \textit{et al.}'s model they differ slightly\cite{Ostler2012}); the switching window contains both, and the grid reaches neither edge of it. Experimentally, single-pulse AOS occurs only in a limited composition range\cite{Ostler2012,Ostler2011}; within $x=0.18$--0.32, at the one condition scanned, the model does not reproduce such a limit, and it does not establish the width of the window.
```

Notes: Condensed. Dropped "(0.85 [0.64,0.95] at $x=0.18$ and at $x=0.32$)", "switching persists over the whole scanned range", "lowest on the Gd-poor side", "as for the phase diagram", the $T=0$-start values "1.00 for $x=0.18$--0.28, 0.90 at 0.30" (Supplementary S13, S14; the 0.50 at 0.32 is kept), "magnetization-" (compensation), "of the 300 K equilibrium state", "and extends beyond them on both sides", "An earlier version of this scan, judged only at $t_\mathrm{end}$, is compared in Supplementary S13" (S13 still cited).

## 3.4 (Fig. 8 caption)

### main.tex line 210

Original:

```latex
\caption{Composition dependence, set R, $\alpha_t=0.01$, $T_e^0=1100$~K, $d=6$, $n=20$/point, 300~K start, Wilson 95\% intervals. Filled: sign criterion at 20~ps; open: production criterion at $t_\mathrm{end}=4.8$~ps (same runs); crosses: sign criterion at 20~ps from the $T=0$ start (same seeds). Dotted lines: magnetization-compensation composition at $T=0$ and from the sublattice magnetizations of the 300~K state at the pulse start.}
```

Replacement (main_short.tex line 206):

```latex
\caption{Composition dependence, set R, $\alpha_t=0.01$, $T_e^0=1100$~K, $d=6$, $n=20$/point, 300~K start, Wilson 95\% intervals. Filled: sign criterion at 20~ps; open: production criterion at $t_\mathrm{end}=4.8$~ps (same runs); crosses: sign criterion at 20~ps from the $T=0$ start (same seeds). Dotted lines: compensation composition at $T=0$ and at the pulse start.}
```

Notes: Dropped "magnetization-" and "from the sublattice magnetizations of the 300 K state".

## 3.5 Sensitivity

### main.tex line 216

Original:

```latex
At the headline condition (300~K start), we scaled the damping $\alpha_t$ and the uniaxial anisotropy constant $K$ (Table~\ref{tab:params}) independently by $\times0.5$--$\times1.5$, $n=20$ per point (Fig.~\ref{fig:s2}). Judged 20~ps after the pulse start, $P=0.85$--1.00 at every damping value and 0.70--1.00 at every anisotropy value; no point differs from $\times1.0$ ($P=0.85$) at Fisher $p\leq0.05$ (smallest $p=0.23$; $\times0.5\,K$: 0.70, $p=0.45$). With $n=20$ per point, a decrease from 0.85 to about 0.40 would be detected with 80\% power, so smaller changes are not excluded. Judged at $t_\mathrm{end}=4.8$~ps, the same damping runs give $P=0.05$, 0.25, 0.55 and 0.50 at $\times0.5$, $\times0.75$, $\times1.0$ and $\times1.5$: $\alpha_t$ sets the rate of energy exchange between spins and the electron bath, and with weaker damping the reversal is not yet complete at $t_\mathrm{end}$, but it completes by 20~ps. Within this range, at this condition, the damping sets how fast the reversal completes, not whether it occurs. The same conclusion was reached from the $T=0$ start (Supplementary S2, S14); an earlier version of this scan, judged only at $t_\mathrm{end}$ with $n=14$--16, had reported a collapse to $P=0$ at $\times0.5\,\alpha_t$, a read-out-time effect (Supplementary S2, S13).
```

Replacement (main_short.tex line 212):

```latex
At the headline condition (300~K start), we scaled $\alpha_t$ and the anisotropy constant $K$ (Table~\ref{tab:params}) independently by $\times0.5$--$\times1.5$, $n=20$ per point (Fig.~\ref{fig:s2}). Judged 20~ps after the pulse start, $P=0.85$--1.00 at every damping value and 0.70--1.00 at every anisotropy value; no point differs from $\times1.0$ at Fisher $p\leq0.05$ (smallest $p=0.23$), but with $n=20$ only a decrease from 0.85 to about 0.40 would be detected with 80\% power, so smaller changes are not excluded. Judged at $t_\mathrm{end}=4.8$~ps, the same damping runs give $P=0.05$, 0.25, 0.55 and 0.50 at $\times0.5$, $\times0.75$, $\times1.0$ and $\times1.5$: with weaker damping the reversal is not yet complete at $t_\mathrm{end}$, but it completes by 20~ps. Within this range, the damping sets how fast the reversal completes, not whether it occurs, as also found from the $T=0$ start (Supplementary S2, S13, S14).
```

Notes: Condensed. Dropped "uniaxial", "($P=0.85$)", "$\times0.5\,K$: 0.70, $p=0.45$", "$\alpha_t$ sets the rate of energy exchange between spins and the electron bath, and", "at this condition"; the history "an earlier version of this scan, judged only at $t_\mathrm{end}$ with $n=14$--16, had reported a collapse to $P=0$ at $\times0.5\,\alpha_t$, a read-out-time effect" (Supplementary S2, S13; pointer S13 added).

## 3.5 System size

### main.tex line 218

Original:

```latex
System size was tested where switching is not saturated 20~ps after the pulse start, so that a size effect in either direction would be visible. From the 300~K start the condition used for this test from the $T=0$ start (1100~K, $d=3$) is saturated ($P=1.00$), so the test was moved, as planned, to $T_e^0=800$~K, $d=5$ ($P=0.55$ at the production size): $N_\mathrm{side}=13$, 16 and 18 ($N=8788$, 16384 and 23328 atoms), $n=20$ each, give $P=0.55$ [0.34,0.74], 0.70 [0.48,0.85] and 0.40 [0.22,0.61] (Fisher $p=0.51$ and 0.53 against $N_\mathrm{side}=13$; Fig.~\ref{fig:s3}). No size dependence is resolved, and the two larger sizes lie on opposite sides of the production size; with 20 realizations per point near $P=0.5$, differences of about 0.4 or less cannot be excluded (the 95\% intervals of the two differences reach $\pm0.41$). The pulse-free background is zero at all three sizes (0/40, 0/20 and 0/20; Supplementary S16), so the comparison is not confounded by a size-dependent background, although the spread of the pulse-start state narrows with size (standard deviation of $m_{z,\mathrm{Fe}}$ 0.067, 0.043 and 0.020 in those runs). The size scans from the $T=0$ start (1100~K, $d=3$ at 20~ps, and the headline condition at $t_\mathrm{end}$) also resolved no size dependence (Supplementary S3).
```

Replacement (main_short.tex line 214):

```latex
System size was tested where switching is not saturated 20~ps after the pulse start, at $T_e^0=800$~K, $d=5$: $N=8788$, 16384 and 23328 atoms, $n=20$ each, give $P=0.55$ [0.34,0.74], 0.70 [0.48,0.85] and 0.40 [0.22,0.61] (Fisher $p=0.51$ and 0.53 against the production size; Fig.~\ref{fig:s3}). No size dependence is resolved, although differences of about 0.4 or less cannot be excluded. The pulse-free background is zero at all three sizes (Supplementary S16), and the size scans from the $T=0$ start also resolved no size dependence (Supplementary S3).
```

Notes: Condensed. Dropped "so that a size effect in either direction would be visible"; "From the 300 K start the condition used for this test from the $T=0$ start (1100 K, $d=3$) is saturated ($P=1.00$), so the test was moved, as planned," (Supplementary S3/S16); "$N_\mathrm{side}=13$, 16 and 18"; "the two larger sizes lie on opposite sides of the production size"; "with 20 realizations per point near $P=0.5$" and "(the 95\% intervals of the two differences reach $\pm0.41$)"; "(0/40, 0/20 and 0/20" and "so the comparison is not confounded by a size-dependent background, although the spread of the pulse-start state narrows with size (standard deviation of $m_{z,\mathrm{Fe}}$ 0.067, 0.043 and 0.020 in those runs)" (Supplementary S16); "(1100 K, $d=3$ at 20 ps, and the headline condition at $t_\mathrm{end}$)" (Supplementary S3).

## 3.5 (Fig. 9 caption)

### main.tex line 233

Original:

```latex
\caption{(a) Sensitivity to the damping $\alpha_t$ and the uniaxial anisotropy constant $K$ (scale factor relative to their literature values) at the headline condition ($T_e^0=1100$~K, $d=6$); crosses: sign criterion at 20~ps from the $T=0$ start (same seeds). (b) System size at $T_e^0=800$~K, $d=5$. Set R, 300~K start, $n=20$ per point, Wilson 95\% intervals. Filled: sign criterion at 20~ps; open: production criterion at $t_\mathrm{end}$. The $\times1.0$ point in (a) and $N=8788$ in (b) are the corresponding cells of the phase diagram (Fig.~\ref{fig:phase_diagram}).}
```

Replacement (main_short.tex line 229):

```latex
\caption{(a) Sensitivity to $\alpha_t$ and $K$ (scale factor relative to the literature values) at $T_e^0=1100$~K, $d=6$; crosses: sign criterion at 20~ps from the $T=0$ start (same seeds). (b) System size at $T_e^0=800$~K, $d=5$. Set R, 300~K start, $n=20$ per point, Wilson 95\% intervals. Filled: sign criterion at 20~ps; open: production criterion at $t_\mathrm{end}$. The $\times1.0$ point in (a) and $N=8788$ in (b) are cells of the phase diagram (Fig.~\ref{fig:phase_diagram}).}
```

Notes: Dropped "the damping", "the uniaxial anisotropy constant", "their", "headline condition", "corresponding".

## 3.6 Applied field

### main.tex line 239

Original:

```latex
Neither reference AOS study used a field to drive the reversal. Ostler \textit{et al.}'s central result is single-pulse switching at zero field; in their simulations, started at 0~K, an opposing field of 40~T does not prevent the reversal within a few ps, but the field needed to prevent it falls with the read-out time, to about 8~T for a read-out at 10~ps (their Fig.~5)\cite{Ostler2012}. Radu \textit{et al.} applied a 0.5~T bias field to set the pump--probe read-out direction\cite{Radu2011}. We apply 0.5 and 10~T along $+z$, parallel to the Fe magnetization at the pulse start (the direction of Ostler \textit{et al.}'s opposing field), and along $-z$, at a condition where switching is not saturated from the 300~K start ($T_e^0=800$~K, $d=5$). The field is switched on at the pulse start, so the five arms of a replica (0, $\pm0.5$, $\pm10$~T) share the start state and the thermostat random numbers; $n=40$ replicas per field. This paired design, the tests and the wording rules were recorded before the runs (Supplementary S17). \texttt{fix precession/spin} makes the spins precess twice as fast as the Zeeman energy $\mu_B\mu_iB$ requires (a Larmor test gives $53.75$~GHz/T $=1.92\times27.99$~GHz/T), so the LAMMPS input value is half the field quoted here (Supplementary S17).
```

Replacement (main_short.tex line 235):

```latex
Neither reference AOS study used a field to drive the reversal. Ostler \textit{et al.}'s central result is single-pulse switching at zero field; in their simulations, started at 0~K, the opposing field needed to prevent the reversal falls with the read-out time, to about 8~T for a read-out at 10~ps (their Fig.~5)\cite{Ostler2012}. Radu \textit{et al.} applied a 0.5~T bias field to set the read-out direction\cite{Radu2011}. We apply 0.5 and 10~T along $+z$, parallel to the Fe magnetization at the pulse start (the direction of Ostler \textit{et al.}'s opposing field), and along $-z$, at $T_e^0=800$~K, $d=5$, where switching is not saturated. The field is switched on at the pulse start, so the five arms of a replica share the start state and the thermostat random numbers; $n=40$ replicas per field. This paired design, the tests and the wording rules were recorded before the runs (Supplementary S17). Because \texttt{fix precession/spin} makes the spins precess twice as fast as the Zeeman energy requires, the LAMMPS input value is half the field quoted here (Supplementary S17).
```

Notes: Condensed. Dropped "an opposing field of 40 T does not prevent the reversal within a few ps, but" (dropped; Ostler et al., Fig. 5); "pump--probe"; "(0, $\pm0.5$, $\pm10$ T)"; the Larmor-test numbers "(a Larmor test gives $53.75$ GHz/T $=1.92\times27.99$ GHz/T)" and "$\mu_B\mu_iB$" (Supplementary S17).

### main.tex line 241

Original:

```latex
By the sign criterion at 20~ps (Fig.~\ref{fig:field_comparison}), $P=0.50$ [0.35,0.65] at zero field, 0.70 [0.55,0.82] and 0.55 [0.40,0.69] at $+0.5$ and $-0.5$~T, and 0.45 [0.31,0.60] and 0.73 [0.57,0.84] at $+10$ and $-10$~T. No difference is resolved: in exact McNemar tests on the paired outcomes, Holm-corrected over six comparisons (each field against zero field, and $+B$ against $-B$ at each magnitude), the smallest adjusted $p$ is 0.31. The two largest differences are $+0.20$ [$+0.02$,$+0.36$] for $+0.5$~T against zero field and $-0.28$ [$-0.49$,$-0.03$] for $+10$ against $-10$~T (Newcombe 95\% intervals for paired proportions), with uncorrected McNemar $p=0.057$ and 0.052; their intervals barely exclude zero, but the pre-stated test does not resolve them. With 40 pairs, a difference of 0.20 (eight discordant pairs, all in one direction) is the smallest that could pass the first Holm step, so smaller field effects cannot be excluded. Without a pulse, 2 of 20 runs reverse at zero field and none of 20 at each nonzero field. The zero-field arm agrees with the 800~K, $d=5$ cell of the phase diagram (0.55, Fisher $p=0.79$), which was run on a different machine with different seeds. Judged at $t_\mathrm{end}=4$~ps, $P=0.18$--0.40 at the five fields, again with no resolved difference. Along $+z$, 10~T leaves $P=0.45$ (change $-0.05$ [$-0.28$, $+0.18$]), so it does not prevent the reversal at this condition, whereas in Ostler \textit{et al.}'s simulations about 8~T along the initial Fe direction prevents it when judged at 10~ps\cite{Ostler2012}; the two set-ups differ in start state (300~K against 0~K), pulse and read-out time, and we do not compare the field scales further. Whether a weak bias field changes $P$ near the switching boundary is not resolved at this sample size. An earlier field study in this revision, with the field also on during the preparation and acting at twice its stated strength, is superseded by these runs (Supplementary S17); its nominal $+0.5$~T arm had given $P=0.90$ against 0.55 at zero field (Fisher $p=0.031$), the same direction as the unresolved $+0.20$ here.
```

Replacement (main_short.tex line 237):

```latex
By the sign criterion at 20~ps (Fig.~\ref{fig:field_comparison}), $P=0.50$ [0.35,0.65] at zero field, 0.70 [0.55,0.82] and 0.55 [0.40,0.69] at $+0.5$ and $-0.5$~T, and 0.45 [0.31,0.60] and 0.73 [0.57,0.84] at $+10$ and $-10$~T. No difference is resolved: in exact McNemar tests on the paired outcomes, Holm-corrected over six comparisons, the smallest adjusted $p$ is 0.31. The two largest differences, $+0.20$ [$+0.02$,$+0.36$] for $+0.5$~T against zero field and $-0.28$ [$-0.49$,$-0.03$] for $+10$ against $-10$~T (Newcombe 95\% intervals), have uncorrected $p=0.057$ and 0.052 and are not resolved by the pre-stated test; with 40 pairs, a difference of 0.20 is the smallest that could pass the first Holm step, so smaller field effects cannot be excluded. Without a pulse, 2 of 20 runs reverse at zero field and none of 20 at each nonzero field. The zero-field arm agrees with the corresponding phase-diagram cell (0.55, Fisher $p=0.79$; different machine and seeds). Judged at $t_\mathrm{end}=4$~ps, $P=0.18$--0.40 at the five fields, again with no resolved difference. Along $+z$, 10~T does not prevent the reversal at this condition ($P=0.45$), whereas about 8~T prevents it in Ostler \textit{et al.}'s simulations judged at 10~ps\cite{Ostler2012}; the two set-ups differ in start state, pulse and read-out time, and we do not compare the field scales further.
```

Notes: Condensed. Dropped "(each field against zero field, and $+B$ against $-B$ at each magnitude)" (Supplementary S17); "for paired proportions"; "their intervals barely exclude zero" (intervals given); "(eight discordant pairs, all in one direction)"; "(change $-0.05$ [$-0.28$, $+0.18$])"; "Whether a weak bias field changes $P$ near the switching boundary is not resolved at this sample size" (covered by "smaller field effects cannot be excluded"); "(300 K against 0 K)"; the superseded earlier field study "An earlier field study in this revision, with the field also on during the preparation and acting at twice its stated strength, is superseded by these runs (Supplementary S17); its nominal $+0.5$ T arm had given $P=0.90$ against 0.55 at zero field (Fisher $p=0.031$), the same direction as the unresolved $+0.20$ here." (Supplementary S17).

## 3.6 (Fig. 10 caption)

### main.tex line 246

Original:

```latex
\caption{Switching probability vs.\ applied field along $z$, switched on at the pulse start ($+z$: parallel to the Fe magnetization at the pulse start): zero field, $\pm0.5$~T (Radu \textit{et al.}'s bias-field magnitude\cite{Radu2011}) and $\pm10$~T (the smallest opposing field in Ostler \textit{et al.}'s simulations\cite{Ostler2012}), at $T_e^0=800$~K, $d=5$, 300~K start; $n=40$ paired replicas per field (the same 40 start states in every field). Blue: sign criterion at 20~ps; grey: production criterion at $t_\mathrm{end}=4$~ps; crosses: pulse-free runs in the same field (sign criterion at 20~ps, $n=20$). Wilson 95\% intervals. No paired difference is resolved after Holm correction (smallest adjusted $p=0.31$; Supplementary S17).}
```

Replacement (main_short.tex line 242):

```latex
\caption{Switching probability vs.\ applied field along $z$, switched on at the pulse start ($+z$: parallel to the Fe magnetization at the pulse start): zero field, $\pm0.5$~T (Radu \textit{et al.}'s bias-field magnitude\cite{Radu2011}) and $\pm10$~T (the smallest opposing field in Ostler \textit{et al.}'s simulations\cite{Ostler2012}), at $T_e^0=800$~K, $d=5$, 300~K start; $n=40$ paired replicas per field. Blue: sign criterion at 20~ps; grey: production criterion at $t_\mathrm{end}=4$~ps; crosses: pulse-free runs in the same field ($n=20$). Wilson 95\% intervals. No paired difference is resolved after Holm correction (smallest adjusted $p=0.31$; Supplementary S17).}
```

Notes: Dropped "(the same 40 start states in every field)" and "sign criterion at 20 ps" for the pulse-free crosses.

## 4 Discussion (Switching mechanism)

### main.tex line 252

Original:

```latex
\textbf{Switching mechanism.} The results above support a picture that requires no external field: heating disorders both sublattices, but the smaller-moment Fe sublattice, with its faster $1/\mu_i$-scaled response, collapses and reverses first, while the larger-moment, more slowly responding Gd sublattice is still relaxing; Gd then follows, after the electron temperature has returned to 300~K, and the antiferromagnetic order is restored with its sign reversed. Between the two reversals both sublattices are nearly demagnetized and share a sign (Sec.~\ref{sec:sublattice}). From the ordered $T=0$ start this same-sign interval is pronounced, qualitatively as in the experiment of Radu \textit{et al.}\cite{Radu2011}; from the 300~K start it is shallow ($|m_z|\lesssim0.04$, about three times the finite-size fluctuation of $m_{z,\mathrm{Gd}}$), so in this model the reversal proceeds mainly through a common, nearly demagnetized state rather than through a pronounced transient parallel alignment. Each sublattice's response is governed by its own temperature-dependent susceptibility and its $1/\mu_i$-scaled precession/damping rate, and switching occurs at zero field, as in Ostler \textit{et al.}'s demonstration\cite{Ostler2012}; at one condition near the switching boundary, fields of 0.5 and 10~T in either direction change $P$ by no resolved amount (Sec.~\ref{sec:field}); in particular, 10~T along the initial Fe direction does not prevent the reversal there, unlike in Ostler \textit{et al.}'s 0~K-start simulations judged at 10~ps.
```

Replacement (main_short.tex line 248):

```latex
\textbf{Switching mechanism.} The results support a picture that requires no external field: heating disorders both sublattices, the smaller-moment Fe sublattice reverses first, and Gd follows after the electron temperature has returned to 300~K, restoring the antiferromagnetic order with reversed sign. From the 300~K start the intermediate same-sign interval is shallow, so in this model the reversal proceeds mainly through a common, nearly demagnetized state rather than through a pronounced transient parallel alignment, which appears only from the ordered $T=0$ start (Sec.~\ref{sec:sublattice}). Switching occurs at zero field, as in Ostler \textit{et al.}'s demonstration\cite{Ostler2012}, and at one condition near the switching boundary fields of 0.5 and 10~T in either direction change $P$ by no resolved amount (Sec.~\ref{sec:field}).
```

Notes: Condensed; repetition of Sec. 3.2 removed. Dropped "with its faster $1/\mu_i$-scaled response, collapses", "larger-moment, more slowly responding", "Between the two reversals both sublattices are nearly demagnetized and share a sign", "qualitatively as in the experiment of Radu et al.", "($|m_z|\lesssim0.04$, about three times the finite-size fluctuation of $m_{z,\mathrm{Gd}}$)" (Sec. 3.2), "Each sublattice's response is governed by its own temperature-dependent susceptibility and its $1/\mu_i$-scaled precession/damping rate", "in particular, 10 T along the initial Fe direction does not prevent the reversal there, unlike in Ostler et al.'s 0 K-start simulations judged at 10 ps" (Sec. 3.6).

## 4 Discussion (Limitations)

### main.tex line 254

Original:

```latex
\textbf{Limitations.} (i) The GdFeCo production runs freeze the lattice (ASD mode), as do the rigid-lattice atomistic models of Radu \textit{et al.} and Ostler \textit{et al.}; no strain-dependent exchange coupling is exercised for GdFeCo specifically, although the underlying pair style is distance-dependent and the live-lattice capability is demonstrated on single-species Fe (Sec.~\ref{sec:single}). In the controlled Fe-slab test (Supplementary S10), lattice motion and the strain modulation of the exchange changed the sub-15~ps demagnetization by at most $\approx$5\% (slab average) and $\approx$10\% (front region) of its depth (upper ends of post-hoc 95\% intervals), which supports but, for GdFeCo, does not prove the frozen-lattice approximation. The same test shows that the electron temperature must be resolved on the length scale over which it varies; the spatially uniform $T_e$ of the GdFeCo runs describes a volume element ($\approx$4.7~nm on a side) small compared with an optical absorption depth, not a film thicker than it. Extending the strain-coupled treatment to GdFeCo quantitatively requires a validated Fe--Gd interatomic potential, which we do not currently have. In both the Fe-slab and the GdFeCo tests, the only spin--lattice channel is the distance dependence of $J$: LAMMPS SPIN has no spin--lattice damping and no transfer of angular momentum between spins and lattice, so these tests do not probe the Einstein--de Haas or phonon-driven channels mentioned in the Introduction. As a model test (Supplementary S12), we let the GdFeCo lattice move under a Morse potential fitted to $a=3.6$~\AA, a cohesive energy of 4.2~eV and a bulk modulus of 100~GPa, with real masses and three strengths of the exchange's distance dependence, $\eta=-d\ln J/d\ln r|_{r_1}=0$, 3 and 6. $\eta$ sets how strongly $J$ responds to a change of the pair distance, not how far the atoms move; the frozen-lattice reference keeps every nearest-neighbour pair at $r_1$ and so uses only $J(r_1)$, which is the same for the three strengths (300 paired runs per strength, $T_e^0=800$--2000~K, $d=4$--6). Judged at $t_\mathrm{end}$, the read-out fixed before the runs, lattice motion lowers $P$ by 0.04--0.05 (for $\eta=0$, $-0.04$ [$-0.09$, $+0.02$], $p=0.22$, not resolved; for $\eta=3$ and 6 the 95\% intervals exclude zero, although the exact McNemar test gives $p=0.053$ for $\eta=3$ and 0.040 for $\eta=6$, uncorrected for the three strengths). Judged at 20~ps, a read-out chosen afterwards, $|\Delta P|\le0.017$ (all $p\geq0.44$); but at 20~ps 12 of the 15 cells have $P\geq0.9$ in the frozen arm, so this grid is only weakly sensitive there. The grid also differs from the plan, which had $d=4$, 6 and 8; $d=4$, 5 and 6 were run. In this model the moving lattice therefore delays the recovery of the order parameter. We then repeated the test, with the cells, read-out and decision rule recorded before the runs, at five cells near the 20-ps switching boundary ($T_e^0=1100$--2900~K, $d=3$--8, $P=0.50$--0.85 in the frozen arm; 100 pairs per strength, cutoff 3.0~\AA; chosen from the $T=0$-start diagram, and one of them, 1100~K, $d=3$, is saturated from the 300~K start). Pooled over these cells, $\Delta P$ at 20~ps is $-0.08$ [$-0.20$, $+0.04$], $0.00$ [$-0.12$, $+0.12$] and $-0.04$ [$-0.16$, $+0.08$] for $\eta=0$, 3 and 6 (all $p\geq0.27$), and single cells range from $-0.30$ to $+0.30$ without a consistent sign. The rule for calling the rigid lattice adequate (for every $\eta$, $p>0.05$ and the interval within $\pm0.10$) is not met, because the intervals are wider than $\pm0.10$: no effect of lattice motion on the 20-ps outcome is detected, but effects of up to about 0.2 near the boundary are not excluded. Judged at $t_\mathrm{end}$, the same runs again show the delay ($\eta=6$: $-0.12$ [$-0.19$, $-0.05$], $p=0.002$). A first version of this test, run with the production exchange cutoff of 3.4~\AA, gave reductions of up to 0.15; we traced these to second-neighbour pairs (3.6~\AA\ at rest) that thermal motion brings inside the cutoff (about 0.4 extra neighbours per atom on average), where $J(r)$ at 3.4~\AA\ is still 0.78, 0.05 and $-0.37$ of $J_1$ for the three strengths; in the frozen lattice these pairs never interact. With the cutoff at 3.0~\AA, between the first and second shells, these large reductions disappear. (ii) The production electron-temperature pulse is a prescribed step profile. A self-consistent source-term pulse (Supplementary S11) reproduces the switching threshold and the transient same-sign state, and, like the step-profile runs judged at 20~ps with a short dwell, still switches at peak $T_e$ above 2000~K. That test uses a single uniform cell without a heat sink, a model lattice potential and 2TM parameters that are not tied to measurement, so it does not give a quantitative threshold for real GdFeCo. (iii) Fe and Co are merged into one effective species and amorphous GdFeCo is represented by a random alloy on a crystalline lattice, both standard in the ASD literature\cite{Ostler2012,Ostler2011}. (iv) The switching outcome depends on when it is judged. The production criterion is applied at $t_\mathrm{end}=0.8d$~ps, which precedes the completion of the Gd reversal in most runs (Sec.~\ref{sec:phase}); we therefore base $d_c$, and the composition, sensitivity, size and field results, on the state 20~ps after the pulse start. Judged at $t_\mathrm{end}$, weak damping and a high Gd fraction appeared to suppress switching; the 20-ps re-runs show that they delay it. Even 20~ps is not a strict final state: in a few runs the reversed state lasted 10--16~ps before the sublattices returned, so $P$ at much later times could be somewhat lower. (v) The outcome also depends on the initial state. The main GdFeCo studies start from a 300~K equilibrium state; starting instead from the ordered $T=0$ state, as in the submitted version, changes $P$ by up to 0.15 per $T_e^0$ row at 20~ps (Sec.~\ref{sec:phase}, Supplementary S14). The moving-lattice comparison in (i) and Supplementary S12 starts from the $T=0$ state in both of its arms and was not repeated.
```

Replacement (main_short.tex line 250):

```latex
\textbf{Limitations.} (i) The GdFeCo production runs freeze the lattice, as do the rigid-lattice models of Radu \textit{et al.} and Ostler \textit{et al.}; the live-lattice capability is demonstrated only on single-species Fe. In the Fe-slab test, lattice motion and the strain modulation of the exchange changed the sub-15~ps demagnetization by at most $\approx$5\% (slab average) and $\approx$10\% (front region) of its depth (upper ends of post-hoc 95\% intervals), which supports but, for GdFeCo, does not prove the frozen-lattice approximation. The same test shows that the electron temperature must be resolved on the length scale over which it varies; the spatially uniform $T_e$ of the GdFeCo runs describes a volume element ($\approx$4.7~nm on a side) small compared with an optical absorption depth, not a film thicker than it. A quantitative strain-coupled treatment of GdFeCo requires a validated Fe--Gd interatomic potential, which we do not currently have. The only spin--lattice channel in these tests is the distance dependence of $J$: LAMMPS SPIN has no spin--lattice damping and no transfer of angular momentum between spins and lattice, so the Einstein--de Haas and phonon-driven channels are not probed. In a model test (Supplementary S12), the GdFeCo lattice moves under a Morse potential, with three strengths of the exchange's distance dependence, $\eta=-d\ln J/d\ln r|_{r_1}=0$, 3 and 6, both arms starting from the ordered $T=0$ state. Judged at $t_\mathrm{end}$, lattice motion lowers $P$ by 0.04--0.05 over 300 paired runs per strength (not resolved for $\eta=0$, $p=0.22$), and by up to 0.12 at five cells near the 20-ps switching boundary ($\eta=6$: $-0.12$ [$-0.19$, $-0.05$], $p=0.002$): in this model the moving lattice delays the recovery of the order parameter. Judged at 20~ps, pooled over the boundary cells (cells, read-out and decision rule recorded before the runs), $\Delta P=-0.08$ [$-0.20$, $+0.04$], $0.00$ [$-0.12$, $+0.12$] and $-0.04$ [$-0.16$, $+0.08$] for $\eta=0$, 3 and 6 (all $p\geq0.27$): no effect is detected, but the rule for calling the rigid lattice adequate (interval within $\pm0.10$) is not met, and effects of up to about 0.2 near the boundary are not excluded. (Larger reductions in a first version with the production cutoff of 3.4~\AA\ were traced to second-neighbour pairs that thermal motion brings inside the cutoff; Supplementary S12.) (ii) The production electron-temperature pulse is a prescribed step profile. The self-consistent source-term pulse (Supplementary S11) reproduces the switching threshold, the same-sign interval and switching at peak $T_e$ above 2000~K, but uses a single uniform cell without a heat sink, a model lattice potential and 2TM parameters not tied to measurement, so it does not give a quantitative threshold for real GdFeCo. (iii) Fe and Co are merged into one effective species and amorphous GdFeCo is represented by a random alloy on a crystalline lattice, both standard in the ASD literature\cite{Ostler2012,Ostler2011}. (iv) The switching outcome depends on when it is judged: $t_\mathrm{end}=0.8d$~ps precedes the completion of the Gd reversal in most runs (Sec.~\ref{sec:phase}), so we base $d_c$ and the composition, sensitivity, size and field results on the state 20~ps after the pulse start. Even 20~ps is not a strict final state: in a few runs the reversed state lasted 10--16~ps before the sublattices returned, so $P$ at much later times could be somewhat lower. (v) The outcome also depends on the initial state: starting from the ordered $T=0$ state instead of 300~K changes $P$ by up to 0.15 per $T_e^0$ row at 20~ps (Supplementary S14), and the moving-lattice comparison in (i) starts from the $T=0$ state and was not repeated.
```

Notes: Condensed (largest single cut). (i) Dropped: "(ASD mode)", "no strain-dependent exchange coupling is exercised for GdFeCo specifically, although the underlying pair style is distance-dependent" (Sec. 2.4), "(Supplementary S10)", "mentioned in the Introduction"; Morse fit details "fitted to $a=3.6$ A, a cohesive energy of 4.2 eV and a bulk modulus of 100 GPa, with real masses" (Supplementary S12); "$\eta$ sets how strongly $J$ responds to a change of the pair distance, not how far the atoms move; the frozen-lattice reference keeps every nearest-neighbour pair at $r_1$ and so uses only $J(r_1)$, which is the same for the three strengths" (Supplementary S12); "($T_e^0=800$--2000 K, $d=4$--6)"; "the read-out fixed before the runs"; "(for $\eta=0$, $-0.04$ [$-0.09$, $+0.02$], $p=0.22$, not resolved; for $\eta=3$ and 6 the 95\% intervals exclude zero, although the exact McNemar test gives $p=0.053$ for $\eta=3$ and 0.040 for $\eta=6$, uncorrected for the three strengths)" (shortened to "(not resolved for $\eta=0$, $p=0.22$)"; rest in S12); the first test's 20 ps result "Judged at 20 ps, a read-out chosen afterwards, $|\Delta P|\le0.017$ (all $p\geq0.44$); but at 20 ps 12 of the 15 cells have $P\geq0.9$ in the frozen arm, so this grid is only weakly sensitive there" (Supplementary S12); "The grid also differs from the plan, which had $d=4$, 6 and 8; $d=4$, 5 and 6 were run" (Supplementary S12); the boundary-cell description "($T_e^0=1100$--2900 K, $d=3$--8, $P=0.50$--0.85 in the frozen arm; 100 pairs per strength, cutoff 3.0 A; chosen from the $T=0$-start diagram, and one of them, 1100 K, $d=3$, is saturated from the 300 K start)" (Supplementary S12); "single cells range from $-0.30$ to $+0.30$ without a consistent sign" (Supplementary S12); "for every $\eta$, $p>0.05$ and" in the adequacy rule; "because the intervals are wider than $\pm0.10$"; the 3.4 A history "gave reductions of up to 0.15; ... (about 0.4 extra neighbours per atom on average), where $J(r)$ at 3.4 A is still 0.78, 0.05 and $-0.37$ of $J_1$ for the three strengths; in the frozen lattice these pairs never interact. With the cutoff at 3.0 A, between the first and second shells, these large reductions disappear." (Supplementary S12; condensed to one parenthetical). (ii) "like the step-profile runs judged at 20 ps with a short dwell, still" and "That test" reworded. (iv) Dropped "The production criterion is applied at", "we therefore", and "Judged at $t_\mathrm{end}$, weak damping and a high Gd fraction appeared to suppress switching; the 20-ps re-runs show that they delay it." (Secs. 3.4, 3.5). (v) Dropped "The main GdFeCo studies start from a 300 K equilibrium state", "as in the submitted version", "Sec. 3.3", "and Supplementary S12".

## 4 Discussion (Outlook)

### main.tex line 256

Original:

```latex
\textbf{Outlook.} The validated three-temperature spin--lattice framework, complementing existing SLD codes\cite{Ma2016,Hellsvik2019}, opens problems inaccessible to rigid-lattice ASD: the role of picosecond strain pulses and magnetoelastic anisotropy transients in AOS and HAMR media; heat transport across magnetic/nonmagnetic interfaces in spintronic THz emitters and in two-dimensional van der Waals magnets on substrates\cite{Strungaru2025}; and, once a validated Fe--Gd interatomic potential is available, strain-coupled multi-sublattice dynamics in ferrimagnets near compensation.
```

Replacement: unchanged.

Notes: No change.

## 5 Conclusion

### main.tex line 260

Original:

```latex
We have equipped LAMMPS SPIN with the two ingredients required for quantitative three-temperature simulations of ultrafast magnetism: local electron-temperature coupling of the spin bath (\texttt{fix langevin/spin/ttm}) and a fluctuation--dissipation-consistent, per-atom moment-dependent prefactor (\texttt{fix moment/scale/spin}, with $1/\mu_i$ deterministic scaling and $1/\sqrt{\mu_i}$ noise scaling, with which, in an equilibrium test, both sublattices reach the bath temperature). Validated first on a hierarchy of single-species benchmarks---including, in one continuous trajectory, sub-ps demagnetization, ps remagnetization, and ns precessional ringdown---and supplemented by a qualitative live-lattice strain-pulse demonstration and a controlled laser-heated Fe-slab test (in which the depth resolution of the electron temperature, not lattice motion, controls the sub-15~ps demagnetization), the framework reproduces, on the canonical GdFeCo all-optical-switching benchmark at literature parameters and from a 300~K equilibrium state: zero-field thermal switching (2 of 60 pulse-free control runs reverse) reaching $P=1.00$ across a literature-damping phase diagram; a reversal in which Fe reverses before Gd, through a nearly demagnetized state (with a pronounced interval of equal sublattice sign only from an ordered $T=0$ start); a critical-cooling-duration boundary that decreases monotonically with peak electron temperature when switching is judged 20~ps after the pulse start (judged at $t_\mathrm{end}=0.8d$~ps, before Gd has recovered, it appears to rise); switching at every composition scanned ($x=0.18$--0.32); and no resolved dependence on system size, anisotropy or damping (weak damping delays the reversal beyond $t_\mathrm{end}$ but does not prevent it), while fields of $\pm0.5$ and $\pm10$~T, switched on at the pulse start, change $P$ by no resolved amount at one condition near the switching boundary (10~T along the initial Fe direction does not prevent the reversal there). Together with a general prescription for radial-exchange-function re-derivation on non-bcc lattices, these results make LAMMPS, alongside existing SLD codes such as SPILADY\cite{Ma2016} and UppASD\cite{Hellsvik2019}, a validated, openly available platform for three-temperature studies of laser-induced magnetism, with LAMMPS's general interatomic-potential and lattice-strain capabilities now available within a 3TM framework. The GdFeCo validation itself used a frozen lattice; a model moving lattice, started from $T=0$, lowers the switching probability judged at $t_\mathrm{end}$ by up to 0.12 (near the switching boundary), and no change is resolved 20~ps after the pulse start, including at cells near the switching boundary, where changes of up to about 0.2 are not excluded (Sec.~\ref{sec:discussion}, Limitations).
```

Replacement (main_short.tex line 256):

```latex
We have equipped LAMMPS SPIN with local electron-temperature coupling of the spin bath (\texttt{fix langevin/spin/ttm}) and a fluctuation--dissipation-consistent, per-atom moment-dependent prefactor (\texttt{fix moment/scale/spin}, with $1/\mu_i$ deterministic and $1/\sqrt{\mu_i}$ noise scaling, with which both sublattices reach the bath temperature in an equilibrium test). The framework passes single-species benchmarks, including sub-ps demagnetization, ps remagnetization and ns precession, and a controlled laser-heated Fe-slab test shows that the depth resolution of the electron temperature, not lattice motion, controls the sub-15~ps demagnetization. On the GdFeCo all-optical-switching benchmark at literature parameters, on a frozen lattice and from a 300~K equilibrium state, it gives zero-field thermal switching reaching $P=1.00$ (2 of 60 pulse-free control runs reverse); Fe reversing before Gd, through a nearly demagnetized state; a critical cooling duration that decreases monotonically with peak electron temperature when switching is judged 20~ps after the pulse start (judged at $t_\mathrm{end}=0.8d$~ps, before Gd has recovered, it appears to rise); switching at every composition scanned ($x=0.18$--0.32); and no resolved dependence on system size, anisotropy, damping, or fields of $\pm0.5$ and $\pm10$~T at one condition near the switching boundary. A model moving lattice, started from $T=0$, lowers the switching probability judged at $t_\mathrm{end}$ by up to 0.12, and no change is resolved 20~ps after the pulse start, where changes of up to about 0.2 are not excluded. Together with a prescription for re-deriving the radial exchange function on non-bcc lattices, these results make LAMMPS, alongside SPILADY\cite{Ma2016} and UppASD\cite{Hellsvik2019}, a validated, openly available platform for three-temperature studies of laser-induced magnetism with general interatomic potentials and lattice strain.
```

Notes: Condensed. Dropped "the two ingredients required for quantitative three-temperature simulations of ultrafast magnetism", "Validated first on a hierarchy of", "in one continuous trajectory", "ringdown", "supplemented by a qualitative live-lattice strain-pulse demonstration", "canonical", "across a literature-damping phase diagram", "(with a pronounced interval of equal sublattice sign only from an ordered $T=0$ start)" (Sec. 3.2, Discussion), "(weak damping delays the reversal beyond $t_\mathrm{end}$ but does not prevent it)" (Sec. 3.5), "switched on at the pulse start", "(10 T along the initial Fe direction does not prevent the reversal there)" (Sec. 3.6), "general", "existing SLD codes such as", "with LAMMPS's general interatomic-potential and lattice-strain capabilities now available within a 3TM framework" (condensed), "The GdFeCo validation itself used a frozen lattice;" (frozen lattice now stated in the GdFeCo sentence), "(near the switching boundary)", "including at cells near the switching boundary", "(Sec. 4, Limitations)". Kept: changes of up to about 0.2 not excluded.
