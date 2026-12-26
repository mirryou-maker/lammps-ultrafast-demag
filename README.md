# LAMMPS Ultrafast Demagnetization Toolkit

LAMMPS SPIN-package extensions for **three-temperature (electron–lattice–spin) atomistic spin–lattice
dynamics** of femtosecond-laser-induced demagnetization and all-optical switching (AOS). This repository
also contains the drivers, analysis scripts, run ledgers and plan files behind the accompanying manuscript.

> C.-Y. You, J. Kim, D.-H. Kim, *Three-temperature atomistic spin–lattice dynamics in LAMMPS: a
> moment-consistent, fluctuation–dissipation-correct extension and its validation on ultrafast
> demagnetization and all-optical switching of GdFeCo* (revised version under review at J. Magn. Magn. Mater.).

## What's included

### New LAMMPS fixes (`src/`)

| Fix style | Files | Purpose |
|---|---|---|
| `fix langevin/spin/ttm` | `fix_langevin_spin_ttm.cpp/h` | Spin Langevin bath that reads the **local, time-dependent electron temperature** of a `fix ttm`, `ttm/grid` or `ttm/mod` grid (instead of one global constant T). Optional `mu_fdt <mu_ref>` scales the stochastic field by sqrt(mu_i/mu_ref). Combined with `fix moment/scale/spin`, the noise amplitude then scales as 1/sqrt(mu_i), as the fluctuation–dissipation theorem requires (lammps/lammps issue #5097). Optional `te_table <file>` replays a prescribed T_e(z,t) without a ttm fix. |
| `fix moment/scale/spin` | `fix_moment_scale_spin.cpp/h` | Applies the per-atom **1/mu_i prefactor** of the atomistic LLG (Evans et al. 2014; Ostler et al. 2011) to the precession torque. Stock LAMMPS SPIN lacks it, so species with different moments would precess at the wrong relative rates. |

Syntax as used in the manuscript (production values: mu_ref = mu_Fe = 1.92 muB, alpha_t = 0.01):

```
fix 3  all ttm <seed> <2TM parameters...>
fix 4a fe  langevin/spin/ttm <alpha_t> <seed> 3 mu_fdt <mu_ref>
fix 4b gd  langevin/spin/ttm <alpha_t> <seed> 3 mu_fdt <mu_ref>
fix 5  all moment/scale/spin <mu_ref>
```

Use **both** `mu_fdt` and `moment/scale/spin`, with the same mu_ref. Without `mu_fdt`, the heavy (Gd)
sublattice equilibrates at only about 0.3 of the bath temperature (manuscript Sec. 2.3, Supplementary S15).

### Patched upstream files (`src/*.patched`)

Base: LAMMPS `develop`, commit `91d4111` ("30 Mar 2026").

- `fix_langevin_spin.{cpp,h}.patched`: makes `compute_single_langevin` and `add_temperature`
  `virtual`, so that `fix langevin/spin/ttm` can override them.
- `fix_nve_spin.{cpp,h}.patched`: calls `single_scale_spin()` inside `ComputeInteractionsSpin()`, so
  that `fix moment/scale/spin` takes effect.
- `fix_ttm.{cpp,h}.patched`, `fix_ttm_mod.{cpp,h}.patched`: expose the electron-temperature grid
  lookup that `fix langevin/spin/ttm` needs.

### Scripts and data (`paper/`, `examples/`)

- `examples/gdfeco_headline/run_headline.py`: **start here.** Runs one GdFeCo realization at the
  manuscript's headline condition with the production settings and compares it with the manuscript's
  run ledger (see Quick start).
- `paper/revision/`: drivers, analysis scripts, pre-stated plans (`*_PLAN_*.md`), result summaries and
  run ledgers (`results/*.csv`) for the revised manuscript. Examples: `longtail/lt_eq.py` (300 K-start
  phase diagram and scans), `longtail/lt_ctrl.py` and `fdt_test.py` (pulse-free background and FDT
  test), `longtail/lt_field2.py` (field study), `e1/` (Fe-slab ingredient test), `e2/` (moving lattice).
- `paper/*.py`: the common model builder (`gdfeco_switching.py`), the production parameter sets
  (`phase2_campaign.py`, `apply_set("R")`), the single-species validation and the figure scripts.
  **Note:** `gdfeco_switching.py` run on its own uses old exploratory defaults (alpha = 0.1,
  J_FeFe = 0.028 eV, FDT correction off). It prints a warning; it does not reproduce the manuscript.
- `paper/v1_data/`: results of the first (pre-revision) version.

## Installation

### Quick install

```bash
git clone -b develop https://github.com/lammps/lammps.git
(cd lammps && git checkout 91d4111a943e94524bd68707c46069f9db6f01c5)   # exact base
git clone https://github.com/mirryou-maker/lammps-ultrafast-demag.git
cd lammps-ultrafast-demag

./install.sh ../lammps          # Linux/macOS
.\install.ps1 ..\lammps         # Windows (PowerShell)
```

The script copies the two new fixes into `<lammps>/src/` and replaces the eight patched upstream files.
It keeps each original as `*.orig`.

### Build

CMake with **SPIN**, **EXTRA-FIX** (`fix ttm`, `ttm/mod`) and **MANYBODY** (`eam/alloy`):

```bash
cd ../lammps && mkdir -p build && cd build
cmake ../cmake -D PKG_SPIN=on -D PKG_EXTRA-FIX=on -D PKG_MANYBODY=on -D CMAKE_BUILD_TYPE=Release
cmake --build . -j
./lmp -h | grep -E "langevin/spin/ttm|moment/scale/spin|ttm/mod"   # all three must be listed
```

Windows/MSVC: `cmake ..\cmake -D PKG_SPIN=on -D PKG_EXTRA-FIX=on -D PKG_MANYBODY=on`, then
`cmake --build . --config Release`.

### Python

Python 3 with `numpy` and `matplotlib` (`ovito` only for the rendering scripts). The drivers locate
LAMMPS through the **`LMP_EXE`** environment variable, falling back to `lmp` on `PATH`:

```bash
export LMP_EXE=/abs/path/to/lammps/build/lmp
```

## Quick start

```bash
cd examples/gdfeco_headline
python run_headline.py --quick    # smoke test of the build (d = 1, 1.6 ps), about 2-3 min
python run_headline.py            # full run (7 ps preparation + 20 ps), about 40 min on one core
```

The full run is the manuscript's realization rep 0 at T_e0 = 1100 K, d = 6:

- N = 8788 atoms, set R parameters, frozen lattice, 300 K start;
- the ledger records it as switched by the sign criterion, with m_z,Fe = −0.66 and m_z,Gd = +0.48;
- runs on other machines or builds are not bit-identical, so compare ensembles, not single runs;
- at this condition 17 of 20 realizations switch.

`--rep 0..19` selects the other manuscript seeds. `--dry-run` writes only the LAMMPS input
(`out/<label>/in.lt`), which you can run directly with `$LMP_EXE -in in.lt`.

For whole campaigns, see the usage notes at the top of each driver. For example, in
`paper/revision/longtail`: `LMP_EXE=... python lt_eq.py test`, then
`python lt_eq.py run --worker k --nworkers n`. Each driver resumes from its ledger.

### Notes for users

- **Zeeman field scale.** In this setup, the `precession/spin zeeman` input value acts as twice the
  physical field: the Larmor frequency is 53.75 GHz/T against the physical 27.99 GHz/T
  (`paper/revision/longtail/field_larmor.py`). The field study therefore sets the nominal value to half
  the target field (manuscript Sec. 3.6, Supplementary S17).
- `fix nve/spin lattice frozen` is used for all GdFeCo production runs. The moving-lattice runs use a
  reduced exchange cutoff of 3.0 Å (Supplementary S12).

## Key results (manuscript)

- The 1/sqrt(mu_i) noise rescaling (`mu_fdt`) is required. In a two-species equilibrium test, both
  sublattices reach the bath temperature only with it.
- In a laser-heated Fe slab, the depth profile of the electron temperature controls the
  demagnetization depth; lattice motion and strain-modulated exchange do not.
- GdFeCo, literature parameters, frozen lattice, 300 K start:
  - a single heat pulse switches with probability up to P = 1.00, against a pulse-free background
    of 2/60;
  - Fe reverses before Gd, through a nearly demagnetized state;
  - read out 20 ps after the pulse, the critical cooling-duration multiplier d_c decreases with
    peak T_e (4.88 at 800 K, ≤1 from 2000 K).

## License

GPL-2.0, consistent with LAMMPS itself. See `LICENSE`.

## References

- E. Beaurepaire et al., *Phys. Rev. Lett.* **76**, 4250 (1996).
- T. A. Ostler et al., *Phys. Rev. B* **84**, 024407 (2011); *Nat. Commun.* **3**, 666 (2012).
- I. Radu et al., *Nature* **472**, 205 (2011).
- R. F. L. Evans et al., *J. Phys.: Condens. Matter* **26**, 103202 (2014) (VAMPIRE formalism).
- J. Tranchida et al., *J. Comp. Phys.* **372**, 406 (2018) (LAMMPS SPIN package).
