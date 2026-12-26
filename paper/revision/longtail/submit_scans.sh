#!/bin/sh
# Submit the lt_scans.py campaign as NW/20 single-node jobs (iREMB login node,
# from /scratch/cyyou68/ultrafast/rev2026/paper/revision/longtail).
# Usage: sh submit_scans.sh NW WALLTIME   e.g. sh submit_scans.sh 240 36:00:00
# The walltime must end before the next scheduled outage. Re-running resubmits
# everything; finished runs are skipped by the ledgers.
NW=${1:-240}; WT=${2:-36:00:00}
mkdir -p logs results pbs
k0=0
while [ $k0 -lt $NW ]; do
  f=pbs/sc_${k0}.pbs
  sed -e "s/__K0__/$k0/g" -e "s/__NW__/$NW/g" -e "s/__WT__/$WT/g" lt_scans.pbs > $f
  qsub $f
  k0=$((k0 + 20))
done
