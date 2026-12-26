#!/bin/bash
# E1 ensemble (2026-12-08): identical to v2 (e1_slab.py defaults), seeds given as args.
# Re-running skips finished runs (log contains "Total wall time").
PY=$1; LMP=$2; NPAR=$3; shift 3
cd ~/work/lammps-ultrafast-demag/revision/e1
for s in "$@"; do for arm in slope flat; do
  d=ens/${arm}_s$s
  grep -q "Total wall time" $d/log.lammps 2>/dev/null && continue
  $PY e1_slab.py make --arm $arm --seed $s --outdir $d > /dev/null && echo $d
done; done | xargs -P $NPAR -I{} bash -c 'cd {} && '"$LMP"' -in in.e1 -log log.lammps > /dev/null 2>&1; echo "$(date +%F_%T) done {}"'
echo ALLDONE $(date +%F_%T)
