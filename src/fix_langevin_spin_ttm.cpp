/* ----------------------------------------------------------------------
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
   See fix_langevin_spin_ttm.h and STRATEGY.md section 9.26 for the
   physics/motivation. Structure mirrors fix_langevin_spin.cpp's
   add_temperature()/compute_single_langevin(), but recomputes the noise
   intensity (D, sigma) PER ATOM PER STEP from the local fix-ttm electron
   temperature instead of once at init() from a single global constant.
------------------------------------------------------------------------- */

#include "fix_langevin_spin_ttm.h"

#include "atom.h"
#include "error.h"
#include "fix_ttm.h"
#include "force.h"
#include "math_const.h"
#include "modify.h"
#include "random_mars.h"
#include "update.h"

#include <cmath>
#include <cstring>

using namespace LAMMPS_NS;
using namespace FixConst;
using namespace MathConst;

/* ----------------------------------------------------------------------
   FixLangevinSpin's own constructor requires exactly 6 args (id, group,
   style, temp, alpha_t, seed) and parses arg[3..5] itself. This class's
   command syntax is instead (id, group, style, alpha_t, seed, ttm-id) --
   local temperature comes from the coupled fix ttm, not a fixed value.
   To satisfy the base constructor we hand it a synthetic 6-arg array
   with a harmless placeholder temperature (1.0, never actually used --
   add_temperature_local() below recomputes D/sigma from the local
   electron temperature every call and ignores the base class's
   precomputed sigma), remapping our real alpha_t/seed into the slots the
   base constructor expects.
------------------------------------------------------------------------- */

static char **make_base_args(char **arg)
{
  static char dummy_temp[] = "1.0";
  static char *newarg[6];
  newarg[0] = arg[0];
  newarg[1] = arg[1];
  newarg[2] = arg[2];
  newarg[3] = dummy_temp;    // placeholder temp, unused (see above)
  newarg[4] = arg[3];        // real alpha_t
  newarg[5] = arg[4];        // real seed
  return newarg;
}

/* ---------------------------------------------------------------------- */

FixLangevinSpinTTM::FixLangevinSpinTTM(LAMMPS *lmp, int narg, char **arg) :
    FixLangevinSpin(lmp, 6, make_base_args(arg)), ttm_id(nullptr), fix_ttm(nullptr)
{
  if (narg != 6)
    error->all(FLERR, "Illegal fix {} command: fix ID group-ID {} alpha_t seed ttm-fix-ID",
               style, style);
  ttm_id = utils::strdup(arg[5]);
  temp_flag = 1;    // local-temperature term is always active for this fix
}

/* ---------------------------------------------------------------------- */

FixLangevinSpinTTM::~FixLangevinSpinTTM()
{
  if (copymode) return;
  delete[] ttm_id;
}

/* ---------------------------------------------------------------------- */

void FixLangevinSpinTTM::init()
{
  FixLangevinSpin::init();

  fix_ttm = dynamic_cast<FixTTM *>(modify->get_fix_by_id(ttm_id));
  if (!fix_ttm)
    error->all(FLERR, "Fix {} could not find a fix ttm with ID {}", style, ttm_id);
}

/* ---------------------------------------------------------------------- */

void FixLangevinSpinTTM::compute_single_langevin(int i, double spi[3], double fmi[3])
{
  int *mask = atom->mask;
  if (mask[i] & groupbit) {
    if (tdamp_flag) add_tdamping(spi, fmi);
    if (temp_flag) add_temperature_local(i, fmi);
  }
}

/* ----------------------------------------------------------------------
   same functional form as FixLangevinSpin::add_temperature(), but D and
   sigma are recomputed here from the LOCAL electron temperature at
   atom i's position (via fix_ttm->get_T_electron), instead of the single
   global temp baked into the base class's precomputed sigma.
------------------------------------------------------------------------- */

void FixLangevinSpinTTM::add_temperature_local(int i, double fmi[3])
{
  double **x = atom->x;
  double t_local = fix_ttm->get_T_electron(x[i]);
  if (t_local < 0.0) t_local = 0.0;

  double hbar = force->hplanck / MY_2PI;
  double kb = force->boltz;

  double D_local = (alpha_t * (1.0 + alpha_t * alpha_t) * kb * t_local) / (hbar * dts);
  double sigma_local = sqrt(2.0 * D_local);

  double rx = sigma_local * random->gaussian();
  double ry = sigma_local * random->gaussian();
  double rz = sigma_local * random->gaussian();

  fmi[0] += rx;
  fmi[1] += ry;
  fmi[2] += rz;

  fmi[0] *= gil_factor;
  fmi[1] *= gil_factor;
  fmi[2] *= gil_factor;
}
