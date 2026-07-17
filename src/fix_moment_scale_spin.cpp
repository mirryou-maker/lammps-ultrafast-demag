/* ----------------------------------------------------------------------
   LAMMPS - Large-scale Atomic/Molecular Massively Parallel Simulator
   https://www.lammps.org/, Sandia National Laboratories
------------------------------------------------------------------------- */

// STRATEGY.md 9.65 -- see fix_moment_scale_spin.h for the physical
// motivation and why this fix has NO post_force()/setmask() work to do:
// it is invoked directly by a patched fix_nve_spin.cpp
// (FixNVESpin::ComputeInteractionsSpin) via single_scale_spin(), not
// through the normal LAMMPS fix-hook dispatch. Usage:
// `fix ID group-ID moment/scale/spin mu_ref` -- the group-ID/mask is
// currently unused (single_scale_spin is called for every atom
// unconditionally by fix_nve_spin, matching how fix_setforce_spin's
// single_setforce_spin is also called unconditionally); kept for
// interface symmetry with other spin fixes and potential future scoping.

#include "fix_moment_scale_spin.h"

#include "atom.h"
#include "error.h"

using namespace LAMMPS_NS;
using namespace FixConst;

/* ---------------------------------------------------------------------- */

FixMomentScaleSpin::FixMomentScaleSpin(LAMMPS *lmp, int narg, char **arg) :
    Fix(lmp, narg, arg)
{
  if (narg < 4) error->all(FLERR, "Illegal fix moment/scale/spin command");
  mu_ref = utils::numeric(FLERR, arg[3], false, lmp);
  if (mu_ref <= 0.0) error->all(FLERR, "fix moment/scale/spin: mu_ref must be > 0");
}

/* ---------------------------------------------------------------------- */

int FixMomentScaleSpin::setmask()
{
  return 0;   // no standard LAMMPS hook needed -- see fix_nve_spin.cpp patch
}

/* ---------------------------------------------------------------------- */

void FixMomentScaleSpin::init()
{
  if (!atom->sp_flag)
    error->all(FLERR, "fix moment/scale/spin requires atom_style spin");
}

/* ---------------------------------------------------------------------- */

void FixMomentScaleSpin::single_scale_spin(int i, double *fmi)
{
  double **sp = atom->sp;
  const double mu_i = sp[i][3];
  if (mu_i <= 0.0) return;
  const double scale = mu_ref / mu_i;
  fmi[0] *= scale;
  fmi[1] *= scale;
  fmi[2] *= scale;
}
