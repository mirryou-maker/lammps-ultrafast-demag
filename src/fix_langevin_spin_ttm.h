/* -*- c++ -*- ----------------------------------------------------------
   LAMMPS - Large-scale Atomic/Molecular Massively Parallel Simulator
   https://www.lammps.org/, Sandia National Laboratories
   LAMMPS development team: developers@lammps.org

   Copyright (2003) Sandia Corporation.  Under the terms of Contract
   DE-AC04-94AL85000 with Sandia Corporation, the U.S. Government retains
   certain rights in this software.  This software is distributed under
   the GNU General Public License.

   See the README file in the top-level LAMMPS directory.
------------------------------------------------------------------------- */

/* ----------------------------------------------------------------------
   fix langevin/spin/ttm: couples the spin-bath (Langevin) temperature of
   the SPIN package to the LOCAL, time-varying electron temperature field
   of `fix ttm` (electron-phonon two-temperature model), instead of using
   a single global constant temperature like plain `fix langevin/spin`.

   Physics/motivation (STRATEGY.md section 9.26, SPIN_Package_Research.md):
   this is a from-scratch LAMMPS reproduction of the "three-temperature
   model" (electron / lattice / spin) used throughout the VAMPIRE
   literature on femtosecond-laser-induced ultrafast demagnetization and
   all-optical switching (Beaurepaire 1996; Ostler et al., Nat. Commun. 3,
   666 (2012), DOI 10.1038/ncomms1666). `fix ttm` already provides the
   electron-temperature grid and couples it to the LATTICE (phonons);
   this fix adds the missing third leg -- coupling that same local
   electron temperature to the SPIN subsystem's stochastic torque, so a
   laser pulse (represented as a `fix ttm` heat source) drives spin
   disorder at the correct LOCAL rate, spatially and temporally following
   the electron temperature exactly like the lattice heating already does.

   Unlike VAMPIRE (spin-only, no lattice mechanical degrees of freedom),
   `atom_vec_spin` in LAMMPS integrates spin AND lattice together, so this
   combination can additionally capture real strain/stress response to
   the laser pulse simultaneously with the demagnetization -- something
   VAMPIRE cannot represent (see SPIN_Package_Research.md, "VAMPIRE
   research topics reproducible/extensible with LAMMPS").

   Command: fix ID group-ID langevin/spin/ttm alpha_t seed ttm-fix-ID
     alpha_t: transverse (bath-coupling) damping, same meaning as in
       fix langevin/spin
     seed: RNG seed, same meaning as in fix langevin/spin
     ttm-fix-ID: ID of a previously defined `fix ttm`, `fix ttm/grid`
       or `fix ttm/mod` instance whose electron-temperature grid supplies
       the local spin bath temperature, or NONE together with the
       te_table keyword (below)
   Optional keywords:
     mu_fdt mu_ref   FDT-consistent 1/sqrt(mu_i) noise (see .cpp)
     te_table file   replay a prescribed T_e(z,t) instead of reading a
       live ttm grid (used for rigid-lattice controls that must see the
       exact electron-temperature history recorded in a live-lattice
       run). File format: comment lines start with '#'; first data line
       "nbins zlo zhi"; each following line "t T_1 ... T_nbins" with t =
       timestep*dt (simulation time units, i.e. counted from timestep 0;
       use reset_timestep 0 before the replayed stage), strictly increasing. T_e is
       piecewise constant in z (bins between zlo and zhi, clamped at the
       ends) and linear in t (held constant outside the table range).
     te_axis x|y|z   axis along which te_table bins are laid out
       (default z; use x to replay fix ttm/mod, whose laser source and
       surfaces are defined along x)

   Design note: this class inherits FixLangevinSpin so that
   fix_nve_spin.cpp's `dynamic_cast<FixLangevinSpin*>` lookup (which
   matches fixes by the *prefix* "langevin/spin", see
   fix_nve_spin.cpp:261) picks it up transparently -- no change needed
   there. `compute_single_langevin`/`add_temperature` had to be made
   `virtual` in fix_langevin_spin.h for this override to actually be
   reached through that base-class pointer.
------------------------------------------------------------------------- */

#ifdef FIX_CLASS
// clang-format off
FixStyle(langevin/spin/ttm,FixLangevinSpinTTM);
// clang-format on
#else

#ifndef LMP_FIX_LANGEVIN_SPIN_TTM_H
#define LMP_FIX_LANGEVIN_SPIN_TTM_H

#include "fix_langevin_spin.h"

#include <vector>

namespace LAMMPS_NS {

class FixLangevinSpinTTM : public FixLangevinSpin {
 public:
  FixLangevinSpinTTM(class LAMMPS *, int, char **);
  ~FixLangevinSpinTTM() override;

  void init() override;
  void compute_single_langevin(int, double *, double *) override;

 protected:
  char *ttm_id;
  class FixTTM *fix_ttm;
  class FixTTMMod *fix_ttm_mod;

  // optional prescribed T_e(z,t) table (keyword te_table)
  char *te_table_file;
  int te_nbins;
  double te_zlo, te_zhi;    // bin range along te_axis
  int te_axis;              // 0/1/2 = x/y/z (keyword te_axis, default z)
  std::vector<double> te_times;
  std::vector<std::vector<double>> te_vals;
  std::vector<double> te_now;    // interpolated row for the current step
  bigint te_cached_step;
  void read_te_table(const char *);
  double table_T_electron(double *);
  double local_T_electron(double *);

  // optional FDT-consistent per-atom moment scaling of the noise
  // (keyword `mu_fdt mu_ref`): pre-scale sigma_i by sqrt(mu_i/mu_ref) so
  // that after fix moment/scale/spin's global mu_ref/mu_i the stochastic
  // amplitude nets 1/sqrt(mu_i) while deterministic terms keep 1/mu_i
  int mu_fdt_flag;
  double mu_fdt_ref;

  void add_temperature_local(int, double[3]);
};

}    // namespace LAMMPS_NS

#endif
#endif
