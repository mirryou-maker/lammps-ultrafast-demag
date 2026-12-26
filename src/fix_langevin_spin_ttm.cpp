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
#include "fix_ttm_mod.h"
#include "force.h"
#include "math_const.h"
#include "modify.h"
#include "random_mars.h"
#include "update.h"

#include <algorithm>
#include <cmath>
#include <cstring>
#include <fstream>
#include <sstream>
#include <string>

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
    FixLangevinSpin(lmp, 6, make_base_args(arg)), ttm_id(nullptr), fix_ttm(nullptr),
    fix_ttm_mod(nullptr), mu_fdt_flag(0), mu_fdt_ref(1.0), te_table_file(nullptr), te_nbins(0),
    te_zlo(0.0), te_zhi(0.0), te_axis(2), te_cached_step(-1)
{
  if (narg < 6)
    error->all(FLERR,
               "Illegal fix {} command: fix ID group-ID {} alpha_t seed ttm-fix-ID|NONE "
               "[mu_fdt mu_ref] [te_table file]",
               style, style);
  ttm_id = utils::strdup(arg[5]);
  temp_flag = 1;    // local-temperature term is always active for this fix

  // optional keywords:
  //  mu_fdt <mu_ref>
  //   Pre-scales the stochastic field of atom i by sqrt(mu_i/mu_ref) so that,
  //   AFTER `fix moment/scale/spin mu_ref` rescales the full accumulated
  //   torque by mu_ref/mu_i, the noise carries the fluctuation-dissipation-
  //   consistent net factor sqrt(mu_ref/mu_i) (i.e. amplitude ~ 1/sqrt(mu_i)),
  //   while the deterministic precession keeps the full 1/mu_i.
  //   (Ref: FDT for atomistic LLG, e.g. Evans et al., JPCM 26, 103202 (2014);
  //    raised by G. dos Santos in lammps/lammps issue #5097.)
  //  te_table <file>
  //   prescribed T_e(z,t) replay (see header)
  int iarg = 6;
  while (iarg < narg) {
    if (strcmp(arg[iarg], "mu_fdt") == 0) {
      if (iarg + 2 > narg) error->all(FLERR, "fix {}: missing mu_fdt value", style);
      mu_fdt_ref = utils::numeric(FLERR, arg[iarg + 1], false, lmp);
      if (mu_fdt_ref <= 0.0) error->all(FLERR, "fix {}: mu_fdt mu_ref must be > 0", style);
      mu_fdt_flag = 1;
      iarg += 2;
    } else if (strcmp(arg[iarg], "te_table") == 0) {
      if (iarg + 2 > narg) error->all(FLERR, "fix {}: missing te_table file", style);
      delete[] te_table_file;
      te_table_file = utils::strdup(arg[iarg + 1]);
      iarg += 2;
    } else if (strcmp(arg[iarg], "te_axis") == 0) {
      if (iarg + 2 > narg) error->all(FLERR, "fix {}: missing te_axis value", style);
      if (strcmp(arg[iarg + 1], "x") == 0) te_axis = 0;
      else if (strcmp(arg[iarg + 1], "y") == 0) te_axis = 1;
      else if (strcmp(arg[iarg + 1], "z") == 0) te_axis = 2;
      else error->all(FLERR, "fix {}: te_axis must be x, y or z", style);
      iarg += 2;
    } else {
      error->all(FLERR, "Illegal fix {} keyword {}", style, arg[iarg]);
    }
  }

  const bool no_ttm = (strcmp(ttm_id, "NONE") == 0);
  if (no_ttm && !te_table_file)
    error->all(FLERR, "fix {}: ttm-fix-ID NONE requires the te_table keyword", style);
  if (!no_ttm && te_table_file)
    error->all(FLERR, "fix {}: use either a ttm fix ID or te_table, not both", style);
  if (te_table_file) read_te_table(te_table_file);
}

/* ---------------------------------------------------------------------- */

FixLangevinSpinTTM::~FixLangevinSpinTTM()
{
  if (copymode) return;
  delete[] ttm_id;
  delete[] te_table_file;
}

/* ---------------------------------------------------------------------- */

void FixLangevinSpinTTM::init()
{
  FixLangevinSpin::init();

  fix_ttm = nullptr;
  fix_ttm_mod = nullptr;
  te_cached_step = -1;
  if (te_table_file) return;

  Fix *f = modify->get_fix_by_id(ttm_id);
  if (!f) error->all(FLERR, "Fix {} could not find a fix with ID {}", style, ttm_id);
  fix_ttm = dynamic_cast<FixTTM *>(f);    // fix ttm and fix ttm/grid
  if (!fix_ttm) fix_ttm_mod = dynamic_cast<FixTTMMod *>(f);
  if (!fix_ttm && !fix_ttm_mod)
    error->all(FLERR, "Fix {}: fix {} is not a fix ttm, ttm/grid or ttm/mod", style, ttm_id);
}

/* ----------------------------------------------------------------------
   read prescribed T_e(z,t) table (every rank reads; file is small)
------------------------------------------------------------------------- */

void FixLangevinSpinTTM::read_te_table(const char *file)
{
  std::ifstream in(file);
  if (!in) error->all(FLERR, "fix {}: cannot open te_table file {}", style, file);
  std::string line;
  bool header = false;
  te_times.clear();
  te_vals.clear();
  while (std::getline(in, line)) {
    auto p = line.find_first_not_of(" \t\r");
    if (p == std::string::npos || line[p] == '#') continue;
    std::istringstream ss(line);
    if (!header) {
      if (!(ss >> te_nbins >> te_zlo >> te_zhi) || te_nbins < 1 || te_zhi <= te_zlo)
        error->all(FLERR, "fix {}: bad te_table header (need: nbins zlo zhi)", style);
      header = true;
      continue;
    }
    double t;
    if (!(ss >> t)) error->all(FLERR, "fix {}: bad te_table line: {}", style, line);
    std::vector<double> row(te_nbins);
    for (int k = 0; k < te_nbins; k++)
      if (!(ss >> row[k]))
        error->all(FLERR, "fix {}: te_table row at t={} has fewer than {} values", style, t,
                   te_nbins);
    if (!te_times.empty() && t <= te_times.back())
      error->all(FLERR, "fix {}: te_table times must increase strictly", style);
    te_times.push_back(t);
    te_vals.push_back(row);
  }
  if (te_times.empty()) error->all(FLERR, "fix {}: te_table has no data rows", style);
  te_now.assign(te_nbins, 0.0);
}

/* ---------------------------------------------------------------------- */

double FixLangevinSpinTTM::table_T_electron(double *xi)
{
  if (te_cached_step != update->ntimestep) {
    // table clock = timestep * dt (use reset_timestep 0 at the start of the
    // replayed stage so it matches the recording run's clock)
    double t = update->ntimestep * update->dt;
    auto it = std::upper_bound(te_times.begin(), te_times.end(), t);
    if (it == te_times.begin()) {
      te_now = te_vals.front();
    } else if (it == te_times.end()) {
      te_now = te_vals.back();
    } else {
      size_t k1 = it - te_times.begin(), k0 = k1 - 1;
      double w = (t - te_times[k0]) / (te_times[k1] - te_times[k0]);
      for (int b = 0; b < te_nbins; b++)
        te_now[b] = (1.0 - w) * te_vals[k0][b] + w * te_vals[k1][b];
    }
    te_cached_step = update->ntimestep;
  }
  int b = static_cast<int>(std::floor((xi[te_axis] - te_zlo) / (te_zhi - te_zlo) * te_nbins));
  b = std::min(std::max(b, 0), te_nbins - 1);
  return te_now[b];
}

/* ---------------------------------------------------------------------- */

double FixLangevinSpinTTM::local_T_electron(double *xi)
{
  if (te_table_file) return table_T_electron(xi);
  if (fix_ttm) return fix_ttm->get_T_electron(xi);
  return fix_ttm_mod->get_T_electron(xi);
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
  double t_local = local_T_electron(x[i]);
  if (t_local < 0.0) t_local = 0.0;

  double hbar = force->hplanck / MY_2PI;
  double kb = force->boltz;

  double D_local = (alpha_t * (1.0 + alpha_t * alpha_t) * kb * t_local) / (hbar * dts);
  double sigma_local = sqrt(2.0 * D_local);

  // FDT-consistent per-atom moment scaling (see constructor comment):
  // pre-scale by sqrt(mu_i/mu_ref); combined with moment/scale/spin's
  // global mu_ref/mu_i this nets noise ~ 1/sqrt(mu_i).
  if (mu_fdt_flag) sigma_local *= sqrt(atom->sp[i][3] / mu_fdt_ref);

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
