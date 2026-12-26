# Install the ultrafast-demagnetization fixes into a LAMMPS source tree.
# Usage: .\install.ps1 C:\path\to\lammps
param(
    [Parameter(Mandatory = $true)]
    [string]$LammpsRoot
)
$ErrorActionPreference = "Stop"

if (-not (Test-Path (Join-Path $LammpsRoot "src"))) {
    Write-Error "Usage: .\install.ps1 <lammps-root>  (directory containing src\ and cmake\)"
}
$LammpsRoot = (Resolve-Path $LammpsRoot).Path   # absolute, so the printed hints work from any directory
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "Copying new fixes into $LammpsRoot\src\ ..."
Copy-Item "$Here\src\fix_langevin_spin_ttm.*" "$LammpsRoot\src\"
Copy-Item "$Here\src\fix_moment_scale_spin.*" "$LammpsRoot\src\"

Write-Host "Replacing patched upstream files (originals backed up as *.orig) ..."
$map = @{
    "fix_langevin_spin.cpp.patched" = "src\SPIN\fix_langevin_spin.cpp"
    "fix_langevin_spin.h.patched"   = "src\SPIN\fix_langevin_spin.h"
    "fix_nve_spin.cpp.patched"      = "src\SPIN\fix_nve_spin.cpp"
    "fix_nve_spin.h.patched"        = "src\SPIN\fix_nve_spin.h"
    "fix_ttm.cpp.patched"           = "src\EXTRA-FIX\fix_ttm.cpp"
    "fix_ttm.h.patched"             = "src\EXTRA-FIX\fix_ttm.h"
    "fix_ttm_mod.cpp.patched"       = "src\EXTRA-FIX\fix_ttm_mod.cpp"
    "fix_ttm_mod.h.patched"         = "src\EXTRA-FIX\fix_ttm_mod.h"
}
foreach ($k in $map.Keys) {
    $dst = Join-Path $LammpsRoot $map[$k]
    if ((Test-Path $dst) -and -not (Test-Path "$dst.orig")) { Copy-Item $dst "$dst.orig" }
    Copy-Item (Join-Path "$Here\src" $k) $dst
    Write-Host "  $dst"
}

Write-Host @"

Done. Now build LAMMPS with the required packages, e.g.:

  cd $LammpsRoot
  mkdir build; cd build
  cmake ..\cmake -D PKG_SPIN=on -D PKG_EXTRA-FIX=on -D PKG_MANYBODY=on
  cmake --build . --config Release

Then point the analysis scripts at the binary:

  `$env:LMP_EXE = "$LammpsRoot\build\Release\lmp.exe"
"@
