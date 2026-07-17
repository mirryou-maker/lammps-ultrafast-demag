# LAMMPS Ultrafast Demagnetization Toolkit

LAMMPS SPIN-package extensions implementing a **three-temperature
(electron–lattice–spin) model** for femtosecond-laser-induced ultrafast
demagnetization and all-optical magnetization switching in GdFeCo, plus the
Python driver/analysis scripts used in the accompanying study.

## What's included

### New LAMMPS fixes (`src/`)

| Fix style | Files | Purpose |
|---|---|---|
| `fix langevin/spin/ttm` | `fix_langevin_spin_ttm.cpp/h` | Couples the SPIN package's Langevin spin bath to the **local, time-varying electron temperature grid of `fix ttm`** (instead of one global constant T). This adds the missing third leg of the three-temperature model used in the ultrafast-demagnetization literature (Beaurepaire 1996; Ostler et al., Nat. Commun. **3**, 666 (2012)) — a laser pulse modeled as a `fix ttm` heat source drives spin disorder at the correct local rate. Unlike VAMPIRE, LAMMPS integrates spins *and* lattice together, so strain/stress response to the pulse is captured simultaneously. |
| `fix moment/scale/spin` | `fix_moment_scale_spin.cpp/h` | Correction for a gap in LAMMPS SPIN: the per-atom moment-dependent **(1/μᵢ) prefactor** required by the atomistic LLG formalism (Evans et al. / VAMPIRE; Ostler et al. 2011, Eq. 2) is applied neither by `pair spin/exchange` precession nor by the Langevin noise. For heterogeneous-moment systems like GdFeCo this matters enormously — with the correction, simulated switching probability rises from ~5% to ~80–90%, and τ_Gd/τ_Fe recovers the literature ratio. |

Usage:

```
fix 3 all ttm 1234 <ttm args...>
fix 4 all langevin/spin/ttm <alpha_t> <seed> <ttm-fix-ID>   # e.g. ... 0.01 48279 3
fix 5 all moment/scale/spin <mu_ref>                        # reference moment in μB, e.g. 2.2
```

### Patched upstream files (`src/*.patched`)

Three upstream LAMMPS files need small modifications (base: LAMMPS `develop`
branch, commit `91d4111`, version "30 Mar 2026"):

- `fix_langevin_spin.{cpp,h}.patched` — makes `compute_single_langevin` /
  `add_temperature` `virtual` so `fix langevin/spin/ttm` can override them
  through the base-class pointer used by `fix_nve_spin`.
- `fix_nve_spin.{cpp,h}.patched` — calls `single_scale_spin()` inside
  `ComputeInteractionsSpin()` (the only hook point that isn't silently
  overwritten every quarter-substep) so `fix moment/scale/spin` takes effect.
- `fix_ttm.{cpp,h}.patched` — exposes the electron-temperature grid lookup
  needed by `fix langevin/spin/ttm`.

### Simulation & analysis scripts (`analysis/`)

Python scripts that generate LAMMPS inputs, run them, and analyze/plot results:

- `ttm_spin_demag.py` — validated bcc-Fe demagnetization demo (control vs.
  laser-pulse case, EAM + spin/exchange hybrid/overlay, lattice moving), using
  the official LAMMPS SPIN iron recipe (`Fe_Mishin2006.eam.alloy`, included).
- `gdfeco_*.py` — GdFeCo ferrimagnet all-optical switching study: switching
  probability phase diagrams (peak Tₑ × cooling time), coupling scans,
  convergence/finite-size studies, time-constant fits, confidence intervals,
  radial pulse-shape studies, OVITO renders, and paper figures. Result CSVs
  and figures (`gdfeco_*.csv/png`) are included for reference.

### Documents

- `SPIN_Package_Research.md` — survey of the LAMMPS SPIN package and
  the VAMPIRE literature that motivated this work.

## Installation

### Quick install (recommended)

Clone LAMMPS and this repository, then let the install script copy the new
fixes and patched files into your LAMMPS tree:

```bash
git clone -b develop https://github.com/lammps/lammps.git
git clone https://github.com/mirryou-maker/lammps-ultrafast-demag.git
cd lammps-ultrafast-demag

# Linux/macOS
./install.sh ../lammps

# Windows (PowerShell)
.\install.ps1 ..\lammps
```

Then build LAMMPS as in step 3 below. The manual steps 1–2 explain what the
script does.

### 1. Get LAMMPS

The patches were made against LAMMPS `develop` @ `91d4111` ("30 Mar 2026").
Nearby versions will likely work, but if the `.patched` files conflict with
your tree, diff them against your originals and port the (small) changes.

```bash
git clone -b develop https://github.com/lammps/lammps.git
cd lammps
git checkout 91d4111a943e94524bd68707c46069f9db6f01c5   # optional, exact base
```

### 2. Copy in the extension sources

From this repository:

```bash
# new fixes
cp src/fix_langevin_spin_ttm.* src/fix_moment_scale_spin.*  <lammps>/src/

# patched upstream files: REPLACE the originals (back them up first if desired)
cp src/fix_langevin_spin.cpp.patched  <lammps>/src/SPIN/fix_langevin_spin.cpp
cp src/fix_langevin_spin.h.patched    <lammps>/src/SPIN/fix_langevin_spin.h
cp src/fix_nve_spin.cpp.patched       <lammps>/src/SPIN/fix_nve_spin.cpp
cp src/fix_nve_spin.h.patched         <lammps>/src/SPIN/fix_nve_spin.h
cp src/fix_ttm.cpp.patched            <lammps>/src/EXTRA-FIX/fix_ttm.cpp
cp src/fix_ttm.h.patched              <lammps>/src/EXTRA-FIX/fix_ttm.h
```

The two new fixes can live directly in `<lammps>/src/` (they are
unconditionally compiled) or in `src/SPIN/` if you prefer package grouping.

### 3. Build with the required packages

CMake build with **SPIN**, **EXTRA-FIX** (for `fix ttm`), and **MANYBODY**
(for `eam/alloy`) enabled:

```bash
cd <lammps>
mkdir build && cd build
cmake ../cmake -D PKG_SPIN=on -D PKG_EXTRA-FIX=on -D PKG_MANYBODY=on \
               -D CMAKE_BUILD_TYPE=Release
cmake --build . -j
```

Windows/MSVC (as used in this study):

```powershell
cmake ..\cmake -D PKG_SPIN=on -D PKG_EXTRA-FIX=on -D PKG_MANYBODY=on
cmake --build . --config Release
```

### 4. Python environment for the scripts

```bash
pip install numpy matplotlib
# optional, only for the rendering scripts (gdfeco_ovito_render*.py):
pip install ovito
```

The driver scripts locate the LAMMPS binary via the **`LMP_EXE` environment
variable**, falling back to `lmp` on your `PATH`:

```bash
# Linux/macOS
export LMP_EXE=/path/to/lammps/build/lmp

# Windows (PowerShell)
$env:LMP_EXE = "C:\path\to\lammps\build\Release\lmp.exe"
```

If neither is set, the scripts exit with a clear error message.

## Quick start

Run the validated bcc-Fe demagnetization demo (a few minutes on a laptop):

```bash
cd analysis
python ttm_spin_demag.py
```

It runs a "no pulse" control (Tₑ = 4.2 K) and a "pulse" case (Tₑ = 1500 K
electron grid at t=0, following the Ostler-et-al. initial-condition
convention), then plots magnetization vs. time — the pulse case shows
sub-picosecond demagnetization while the control stays ordered.

For the GdFeCo switching phase diagram (long — many replicas):

```bash
python gdfeco_phasediagram_8x8_corrected.py
```

## Key results (from the included study)

- Three-temperature coupling (`fix langevin/spin/ttm`) reproduces
  laser-induced sub-ps demagnetization in bcc-Fe with full lattice mechanics
  and perfect energy conservation (EAM + spin/exchange overlay).
- The missing (1/μᵢ) prefactor in LAMMPS SPIN was diagnosed by source
  tracing and corrected with `fix moment/scale/spin`; on GdFeCo all-optical
  switching this raised the maximum switching probability from 0.30
  (sporadic) to **0.90** over a broad, stable region of the
  (peak Tₑ × cooling time) phase diagram, without changing the qualitative
  switching boundary.

## License

GPL-2.0, consistent with LAMMPS itself. See `LICENSE`.

## References

- E. Beaurepaire et al., *Phys. Rev. Lett.* **76**, 4250 (1996).
- T. A. Ostler et al., *Nat. Commun.* **3**, 666 (2012). doi:10.1038/ncomms1666
- R. F. L. Evans et al., *J. Phys.: Condens. Matter* **26**, 103202 (2014) (VAMPIRE formalism).
- J. Tranchida et al., *J. Comp. Phys.* **372**, 406 (2018) (LAMMPS SPIN package).
