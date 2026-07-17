# List of Key Research Papers Based on the LAMMPS SPIN Package

> Survey date: 2026-07-09. Supplementary literature material for STRATEGY.md §9.22
> (Research topics using the SPIN package). Results confirmed via web search, marked
> to distinguish between "definitively confirmed" and "requires re-verification
> against the original text".

---

## Definitively Confirmed (LAMMPS SPIN usage explicitly confirmed)

| Paper | Authors/Year | Content | DOI / Link |
|---|---|---|---|
| **Massively parallel symplectic algorithm for coupled magnetic spin dynamics and molecular dynamics** | Tranchida, Plimpton, Thibaudeau, Thompson, *J. Comput. Phys.* **372**, 406–425 (2018) | The **foundational methodology paper** of the SPIN package — symplectic spin-lattice coupled integrator based on Suzuki-Trotter decomposition | DOI: [10.1016/j.jcp.2018.06.042](https://doi.org/10.1016/j.jcp.2018.06.042) · [arXiv:1801.10233](https://arxiv.org/abs/1801.10233) |
| **Size and temperature dependent magnetization of iron nanoclusters** | Tranchida et al., *Phys. Rev. B* **102**, 184426 (2020) | Finite-size effects in bcc iron nanoclusters (2–8 nm), magnetization behavior near the Curie temperature | [arXiv:2007.02230](https://arxiv.org/abs/2007.02230) |
| **Data-driven magneto-elastic predictions with scalable classical spin-lattice dynamics** | *npj Computational Materials* **7**, 106 (2021) | Large-scale spin-lattice dynamics coupled with machine-learning potentials, magnetoelastic predictions | DOI: [10.1038/s41524-021-00617-2](https://doi.org/10.1038/s41524-021-00617-2) |
| **A machine-learned spin-lattice potential for dynamic simulations of defective magnetic iron** | *Scientific Reports* **12**, 22128 (2022) | ML potential for spin-lattice dynamics of iron containing defects (grain boundaries, dislocations, etc.) | DOI: [10.1038/s41598-022-25682-5](https://doi.org/10.1038/s41598-022-25682-5) |
| **Spin-lattice-dynamics analysis of magnetic properties of iron under compression** | *Scientific Reports* **13**, 41499 (2023) | Magnetic changes in iron under compression — relevant to Earth's interior / high-pressure conditions | DOI: [10.1038/s41598-023-41499-2](https://doi.org/10.1038/s41598-023-41499-2) |
| **Atomistic simulations of spin-lattice coupling effects on magnetomechanics in skyrmion materials** | *Phys. Rev. B* **100**, 144310 (2019) | Effect of spin-lattice coupling on magnetomechanics in skyrmion materials such as MnSi | DOI: [10.1103/PhysRevB.100.144310](https://doi.org/10.1103/PhysRevB.100.144310) |

## Highly Plausible but LAMMPS Usage Requires Re-verification Against the Original Text

| Paper | Authors/Year | Notes | Link |
|---|---|---|---|
| **Probing iron in Earth's core with molecular-spin dynamics** | *PNAS* **121**, e2408897121 (2024) | Style matches Tranchida-type spin-lattice methodology, but LAMMPS could not be explicitly confirmed from search snippets alone | DOI: [10.1073/pnas.2408897121](https://doi.org/10.1073/pnas.2408897121) |
| **Extreme-Scale Atomistic Simulation of Real-Temperature Magnetic Skyrmion Dynamics by Coupled Spin-Lattice Modeling** | Chen et al., arXiv:2606.14073 (2024/25, preprint) | Ultra-large-scale coupled spin-lattice simulation at 1.34 trillion atoms / 12.4 million cores — the phrase "coupled spin-lattice" matches the Tranchida algorithm, but it may be an in-house code | [arXiv:2606.14073](https://arxiv.org/abs/2606.14073) |

## Excluded During the Survey

- **Atomistic spin dynamics with quantum colored noise**, *Phys. Rev. B* **113** (2026) —
  Excluded because search results explicitly confirmed it is based on the **VAMPIRE
  code** (competing software, not LAMMPS).

## Observations

The most well-established application cluster is **spin-lattice coupling in iron (Fe)**
(Curie temperature, magnetostriction, defects, high pressure) — the primary research
lineage of the SPIN package's original development team (Tranchida, Sandia National
Laboratories / CEA) and the package's "flagship" application area. Skyrmion applications
(magnetic topological structures, chiral interactions) are the next most active field.

---

## VAMPIRE Research Topics Reproducible and Extendable with LAMMPS (Survey date: 2026-07-09)

We surveyed the official application areas and representative research of VAMPIRE
(University of York, Evans/Chantrell group), and evaluated whether they can be
reproduced with LAMMPS (SPIN package + existing MD infrastructure), and furthermore
whether they can be advanced to include things VAMPIRE fundamentally cannot do.

**Key finding**: In addition to the SPIN package, LAMMPS also has **`fix ttm`
(electron-lattice two-temperature model, `EXTRA-FIX` package, source already
obtained)**. Combining these two provides components already in place to reproduce
VAMPIRE's representative research, "ultrafast laser-induced demagnetization
(three-temperature model: electron-lattice-spin)".

### VAMPIRE's Official Application Areas

Ferromagnets/ferrimagnets/antiferromagnets, **core-shell nanoparticles**, **ultrafast
spin dynamics**, **magnetic recording media/HAMR**, **exchange bias**, multilayer thin
films, complete device simulations.

### Topic-by-Topic Evaluation

| Representative VAMPIRE Research | Feasibility of Reproduction in LAMMPS | Concrete Path |
|---|---|---|
| **Ultrafast laser-induced demagnetization (three-temperature model: electron-lattice-spin)** | **Feasible, top recommendation** | The task is to connect `fix ttm` (electron temperature grid, already coupled to the lattice) with the SPIN package (`fix langevin/spin`). However, verification showed that `fix langevin/spin` currently supports **only a global scalar temperature** (not spatially or temporally variable) — new bridging code is needed to feed `fix ttm`'s per-cell electron temperature into the spin heat bath in real time (medium difficulty; a "connect two existing pieces" task similar in nature to `fix bfield/tip4p`) |
| **HAMR / FePt granular media** | **All components already exist** | Combining `pair_spin_neel` (interfacial anisotropy) + `pair_spin_exchange` + `fix_precession_spin` (Zeeman/STT) + laser heating (`fix ttm`) allows nearly direct construction — can start with combination alone, no new implementation |
| **Exchange bias / core-shell nanoparticles** | **Feasible, with large potential to leverage LAMMPS strengths** | VAMPIRE typically models with idealized core/shell spin arrangements, but LAMMPS can include **actual atomic doping, interface roughness, and defects** at the atomic level — after reproducing VAMPIRE results, this can be extended to "the effect of real interface defects on exchange bias" |
| **Billion-atom-scale ultrafast domain wall dynamics** | **Partial limitation (stated honestly)** | VAMPIRE is spin-only (no lattice degrees of freedom), so such ultra-large calculations are lighter and faster. LAMMPS SPIN always integrates spin+lattice simultaneously, making it heavier at the same atom count — VAMPIRE has the advantage for pure spin-only ultra-large simulations per se. However, the moment lattice response (strain/stress) is needed, only LAMMPS can do it |
| **Quantum-corrected spin heat bath (colored noise)** | **Not in LAMMPS — porting would be a new contribution** | This latest technique is implemented exclusively in VAMPIRE and is absent from LAMMPS SPIN (see the §Excluded During the Survey item) — porting it would add a new capability to the LAMMPS ecosystem |

### Overall Recommendations (Priority Order)

1. **[Top priority] Reproduce + extend the three-temperature model**: Write `fix ttm`+SPIN
   coupling code. While reproducing VAMPIRE's representative research, this could be
   the first case to observe **real lattice strain/stress response simultaneously with
   laser heating**, which VAMPIRE fundamentally cannot see — most precisely matching
   the goal of "advancing while reproducing".
2. **Reproduce exchange bias interfaces with real atomic defects/doping** — the point
   where LAMMPS's atomic-level strength has an advantage over VAMPIRE's idealized model.
3. **HAMR FePt media**: All components already exist, making this a "low-risk" starting
   point that can be launched quickly through combination alone.

**Honest limitation**: For pure spin-only ultra-large (1 billion+ atoms) computational
performance, VAMPIRE is structurally advantaged (lighter due to no lattice degrees of
freedom) — we make clear that replacing everything with LAMMPS is not always advantageous.

---

## Summary of Ultrafast Laser-Induced Demagnetization (Ultrafast Demagnetization) Research (Survey date: 2026-07-09)

Background literature survey for STRATEGY.md §9.26 (implementation of `fix ttm`+SPIN
coupling code). Experimental results and VAMPIRE-based theory/simulation studies are
organized separately.

### Key Experimental Results

| Study | Publication | Key Result |
|---|---|---|
| **Beaurepaire et al.** | *Phys. Rev. Lett.* **76**, 4250 (1996) | **First observation** — shooting a femtosecond laser pulse at a Ni thin film causes the magnetization to collapse abruptly **within ~300fs** and recover on a few-ps scale. First demonstration of magnetic order collapse far faster than any heat conduction pathway. The original paper proposing the phenomenological **three-temperature model (electron-lattice-spin)** |
| **Malinowski et al.** | *Nature Physics* **4**, 855 (2008) | Showed that ultrafast demagnetization can also be explained by superdiffusive **spin current transport** — nonlocal spin transfer is involved, not only purely local spin-lattice scattering |
| **Stanciu et al.** | *Phys. Rev. Lett.* **99**, 047601 (2007) | First observation of **helicity-dependent** all-optical magnetization switching (AOS) in GdFeCo alloy — magnetization direction reversal by laser pulse alone, without a magnetic field |
| **Radu et al.** | *Nature* **472**, 205 (2011) | Directly observed via element-resolved XMCD that the Fe/Gd sublattices **demagnetize at different rates** — established that a transient ferromagnetic-like state is the microscopic mechanism of helicity-independent switching |
| **Mathias et al.** | *PNAS* **109**, 4792 (2012) | Observed that the element-resolved demagnetization time constants of Fe and Ni differ in permalloy (Fe-Ni alloy) — direct demonstration of element-specific spin-lattice coupling strength differences within an alloy |

### VAMPIRE-Based Theory/Simulation Studies

| Paper | Publication | Content | Link |
|---|---|---|---|
| **Ostler et al., "Ultrafast heating as a sufficient stimulus for magnetization reversal in a ferrimagnet"** | *Nat. Commun.* **3**, 666 (2012) | **VAMPIRE's representative research** — reproduced with atomistic spin dynamics that pure heating alone (without magnetic field or helicity) can reverse the magnetization of the GdFeCo ferrimagnet. First explanation of the experimental mechanism (Radu 2011) with an atomistic model | DOI: [10.1038/ncomms1666](https://doi.org/10.1038/ncomms1666) |
| **"The role of electron and phonon temperatures in the helicity-independent all-optical switching of GdFeCo"** | arXiv:1605.09764 (Phys. Rev. B family) | Separated, via atomistic simulation, the respective contributions of electron temperature and lattice temperature to switching within the three-temperature model | [arXiv:1605.09764](https://arxiv.org/abs/1605.09764) |
| **"Bridging atomistic spin dynamics methods and phenomenological models of single pulse ultrafast switching in ferrimagnets"** | arXiv:2206.13593 | Quantitative comparison of atomistic spin dynamics (VAMPIRE-type) with the phenomenological microscopic three-temperature model (M3TM) — confirmed that the two approaches agree qualitatively | [arXiv:2206.13593](https://arxiv.org/abs/2206.13593) |

### Observations

The experimental literature has directly confirmed the causal chain "rapid electron
temperature rise → disordering of the spin system" via element-resolved time-resolved
spectroscopy (TR-MOKE, XMCD), and VAMPIRE studies have focused on reproducing this with
**atomistic spin dynamics based on the three-temperature model (electron-lattice-spin)**
— Ostler et al. (2012) is the most famous success story of this approach. The
`fix ttm`+`fix langevin/spin/ttm` coupling implemented in STRATEGY.md §9.26 aims to
reproduce exactly this three-temperature model within LAMMPS.

---

*To be consulted together with STRATEGY.md §9.22 (Research topics using the SPIN
package) and §9.26 (fix ttm+SPIN coupling implementation).*
