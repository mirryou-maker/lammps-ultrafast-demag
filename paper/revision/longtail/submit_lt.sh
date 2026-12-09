#!/bin/sh
# Generate and submit the per-node PBS jobs (run on the iREMB login node from
# /scratch/cyyou68/ultrafast/rev2026/paper/revision/longtail).
# A: 1120 runs over 80 worker slots (4 jobs); B: 1200 runs over 120 slots (6 jobs).
# Re-running this script after a walltime kill resubmits everything; finished
# runs are skipped by the ledger check.
mkdir -p logs results pbs
for spec in A:80 B:120; do
  camp=${spec%%:*}; nw=${spec##*:}
  k0=0
  while [ $k0 -lt $nw ]; do
    f=pbs/lt_${camp}_${k0}.pbs
    sed -e "s/__CAMP__/$camp/g" -e "s/__K0__/$k0/g" -e "s/__NW__/$nw/g" lt_campaign.pbs > $f
    qsub $f
    k0=$((k0 + 20))
  done
done
