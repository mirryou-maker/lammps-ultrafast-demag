/* -*- c++ -*- ----------------------------------------------------------
   LAMMPS - Large-scale Atomic/Molecular Massively Parallel Simulator
   https://www.lammps.org/, Sandia National Laboratories
------------------------------------------------------------------------- */

// STRATEGY.md 9.63/9.65 / PAPER_STRATEGY.md sub-topic A -- correction fix
// for a gap found in LAMMPS SPIN: neither the exchange precession
// frequency (pair_spin_exchange.rst: omega_i = (1/hbar) * sum_j J(r_ij)
// e_ij, no mu_i term) nor the Langevin noise/damping (fix_langevin_spin.cpp:
// D depends only on alpha_t and T, not mu_i) apply the per-atom
// moment-dependent (1/mu_i) prefactor that the atomistic-spin-dynamics LLG
// formalism (e.g. Evans et al., the basis of VAMPIRE and of Ostler et al.
// 2011's Eq. 2) requires for a heterogeneous-moment system like GdFeCo.
//
// IMPORTANT (STRATEGY.md 9.65): an EARLIER version of this fix used a
// normal post_force() hook, rescaling the outer atom->fm[i] array after
// the usual pair/fix force-accumulation phase. That version compiled and
// ran but had ZERO effect on the actual dynamics, because
// FixNVESpin::ComputeInteractionsSpin() recomputes fm[i] from scratch at
// EVERY quarter-step sub-advance (calling each registered spin-interaction
// fix's compute_single_* method directly), silently overwriting whatever
// post_force() had written. The correct hook point is the same one
// fix_setforce_spin.h uses (single_setforce_spin), called from inside
// ComputeInteractionsSpin itself, right before fm[i] is finalized for
// that substep -- this requires patching fix_nve_spin.h/.cpp (see
// STRATEGY.md 9.65) to recognize this fix's style and call
// single_scale_spin(i, fmi) at that point.

#ifdef FIX_CLASS
// clang-format off
FixStyle(moment/scale/spin,FixMomentScaleSpin);
// clang-format on
#else

#ifndef LMP_FIX_MOMENT_SCALE_SPIN_H
#define LMP_FIX_MOMENT_SCALE_SPIN_H

#include "fix.h"

namespace LAMMPS_NS {

class FixMomentScaleSpin : public Fix {
 public:
  FixMomentScaleSpin(class LAMMPS *, int, char **);
  ~FixMomentScaleSpin() override = default;
  int setmask() override;
  void init() override;

  // called from FixNVESpin::ComputeInteractionsSpin(i), once per atom per
  // substep, with fmi holding the fully-accumulated pair+precession+
  // langevin torque for atom i -- rescales it in place by mu_ref/mu_i.
  void single_scale_spin(int, double *);

 protected:
  double mu_ref;   // reference moment (muB): atoms with sp_norm==mu_ref are unscaled
};

}    // namespace LAMMPS_NS

#endif
#endif
