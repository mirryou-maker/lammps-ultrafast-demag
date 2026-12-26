#!/usr/bin/env sh
# Install the ultrafast-demagnetization fixes into a LAMMPS source tree.
# Usage: ./install.sh /path/to/lammps
set -eu

LAMMPS_ROOT="${1:-}"
if [ -z "$LAMMPS_ROOT" ] || [ ! -d "$LAMMPS_ROOT/src" ]; then
    echo "Usage: $0 /path/to/lammps   (directory containing src/ and cmake/)" >&2
    exit 1
fi

HERE="$(cd "$(dirname "$0")" && pwd)"
LAMMPS_ROOT="$(cd "$LAMMPS_ROOT" && pwd)"   # absolute, so the printed hints work from any directory

echo "Copying new fixes into $LAMMPS_ROOT/src/ ..."
cp "$HERE/src/fix_langevin_spin_ttm.cpp" "$HERE/src/fix_langevin_spin_ttm.h" \
   "$HERE/src/fix_moment_scale_spin.cpp" "$HERE/src/fix_moment_scale_spin.h" \
   "$LAMMPS_ROOT/src/"

echo "Replacing patched upstream files (originals backed up as *.orig) ..."
replace() {
    src="$1"; dst="$2"
    [ -f "$dst" ] && [ ! -f "$dst.orig" ] && cp "$dst" "$dst.orig"
    cp "$src" "$dst"
    echo "  $dst"
}
replace "$HERE/src/fix_langevin_spin.cpp.patched" "$LAMMPS_ROOT/src/SPIN/fix_langevin_spin.cpp"
replace "$HERE/src/fix_langevin_spin.h.patched"   "$LAMMPS_ROOT/src/SPIN/fix_langevin_spin.h"
replace "$HERE/src/fix_nve_spin.cpp.patched"      "$LAMMPS_ROOT/src/SPIN/fix_nve_spin.cpp"
replace "$HERE/src/fix_nve_spin.h.patched"        "$LAMMPS_ROOT/src/SPIN/fix_nve_spin.h"
replace "$HERE/src/fix_ttm.cpp.patched"           "$LAMMPS_ROOT/src/EXTRA-FIX/fix_ttm.cpp"
replace "$HERE/src/fix_ttm.h.patched"             "$LAMMPS_ROOT/src/EXTRA-FIX/fix_ttm.h"
replace "$HERE/src/fix_ttm_mod.cpp.patched"       "$LAMMPS_ROOT/src/EXTRA-FIX/fix_ttm_mod.cpp"
replace "$HERE/src/fix_ttm_mod.h.patched"         "$LAMMPS_ROOT/src/EXTRA-FIX/fix_ttm_mod.h"

cat <<EOF

Done. Now build LAMMPS with the required packages, e.g.:

  cd "$LAMMPS_ROOT"
  mkdir -p build && cd build
  cmake ../cmake -D PKG_SPIN=on -D PKG_EXTRA-FIX=on -D PKG_MANYBODY=on -D CMAKE_BUILD_TYPE=Release
  cmake --build . -j

Then point the analysis scripts at the binary:

  export LMP_EXE="$LAMMPS_ROOT/build/lmp"
EOF
