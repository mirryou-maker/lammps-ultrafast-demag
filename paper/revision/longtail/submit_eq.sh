#!/bin/sh
# Submit lt_eq.py as NW/20 single-node jobs (iREMB login node, from
# /scratch/cyyou68/ultrafast/rev2026/paper/revision/longtail).
# Usage: sh submit_eq.sh NW WALLTIME [TEST]   e.g. sh submit_eq.sh 100 10:00:00
#        sh submit_eq.sh 20 00:30:00 1        (smoke test only)
# Finished runs are skipped by the ledgers, so re-running resumes.
NW=${1:-100}; WT=${2:-10:00:00}; TEST=${3:-0}
mkdir -p logs results pbs
k0=0
while [ $k0 -lt $NW ]; do
  f=pbs/eq_${k0}.pbs
  sed -e "s/__K0__/$k0/g" -e "s/__NW__/$NW/g" -e "s/__WT__/$WT/g" -e "s/__TEST__/$TEST/g" lt_eq.pbs > $f
  qsub $f
  k0=$((k0 + 20))
done
