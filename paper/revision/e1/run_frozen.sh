#!/bin/bash
# E1 frozen/uniform arms (2026-12-08; ARM=uniform for the depth-averaged T_e arm): rigid lattice, spin bath replays T_e(x,t) from slope_sNN (same seed).
# Inputs made beforehand by: e1_slab.py tetable / make --arm frozen --te-table ../te_table_slope_sNN.txt
# Re-running skips finished runs.
LMP=$1; NPAR=$2; shift 2
cd ~/work/lammps-ultrafast-demag/revision/e1
for s in "$@"; do d=ens/${ARM:-frozen}_s$s
  grep -q "Total wall time" $d/log.lammps 2>/dev/null || echo $d
done | xargs -P $NPAR -I{} bash -c 'cd {} && '"$LMP"' -in in.e1 -log log.lammps > /dev/null 2>&1; echo "$(date +%F_%T) done {}"'
echo ALLDONE $(date +%F_%T)
